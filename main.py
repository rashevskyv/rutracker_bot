# --- START OF FILE main.py ---
import asyncio
import calendar
import time
import traceback
import html
import re
import json
from datetime import datetime
from typing import Optional, List
import os
import logging

from core.settings_loader import (
    LOG, IS_TEST_MODE, FEED_URL, TEST_LAST_ENTRY_LINK, YOUTUBE_API_KEY, STEAMGRIDDB_API_KEY,
    last_entry_file_path, last_entry_time_file_path, current_directory, close_clients
)
from parsers.feed_handler import (
    read_last_entry_link, write_last_entry_link, get_new_feed_entries,
    entry_timestamp, read_last_entry_time, write_last_entry_time
)
from parsers import feed_handler
from parsers.tracker_parser import parse_tracker_entry, resolve_full_image
from services.steamgriddb import find_landscape_cover
from services.homebrew_registry import register_tracker_homebrew, retry_tracker_homebrew
from services.youtube_search import search_trailer_on_youtube
from services.ai_validator import validate_yt_title_with_gpt
from services.titledb_manager import TitleDBManager, DEFAULT_TMP_SCREENSHOT_DIR
from services.telegram_sender import send_to_telegram, send_error_to_telegram, notify_mismatched_trailer, send_message_to_admin, send_document_to_admin
from digest.daily import digest_manager
from utils.atomic_io import atomic_open

logger = logging.getLogger(__name__)

# --- Posted links deduplication ---
POSTED_LINKS_FILE = os.path.join("data", "posted_links.json")

def load_posted_links() -> dict:
    """Load set of already posted URLs with timestamps"""
    if not os.path.exists(POSTED_LINKS_FILE):
        return {}
    try:
        with open(POSTED_LINKS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        # Treating it as empty would repost the whole feed.
        raise RuntimeError(f"Unreadable {POSTED_LINKS_FILE}: {e}") from e

def is_already_posted(entry, posted_links: dict, is_updated: bool) -> bool:
    """New topics are posted once; an [Обновлено] entry only if the topic changed after our last post."""
    posted_at = posted_links.get(entry.get('link'))
    if not posted_at:
        return False
    if not is_updated:
        return True
    updated = entry.get('updated_parsed')
    if not updated:
        return False
    try:
        # posted_at is naive server-local time; the feed time is UTC.
        return datetime.fromisoformat(posted_at).astimezone().timestamp() >= calendar.timegm(updated)
    except (TypeError, ValueError):
        return False

SCREENSHOT_CACHE_FILE = os.path.join("data", "screenshot_file_ids.json")

def load_screenshot_cache() -> dict:
    """Telegram file_ids of each topic's own screenshots, by topic link. Losing it costs one more image host visit."""
    try:
        with open(SCREENSHOT_CACHE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}

def save_screenshot_file_ids(url: str, file_ids: List[str]):
    # ponytail: never pruned, ~300 bytes per release; prune like posted_links if it grows past a few MB
    cache = load_screenshot_cache()
    cache[url] = file_ids
    try:
        with atomic_open(SCREENSHOT_CACHE_FILE) as f:
            json.dump(cache, f)
    except Exception as e:
        logger.error(f"Error saving screenshot cache: {e}")

async def mark_entry_processed(entry):
    """Advance the feed cursor past an entry that needs no retry."""
    await asyncio.to_thread(write_last_entry_link, last_entry_file_path, entry.get('link'))
    timestamp = entry_timestamp(entry)
    if timestamp is not None:
        await asyncio.to_thread(write_last_entry_time, last_entry_time_file_path, timestamp)

def save_posted_link(url: str):
    """Add URL to posted links tracker"""
    links = load_posted_links()
    links[url] = datetime.now().isoformat()
    # Clean entries older than 30 days
    cutoff = datetime.now().timestamp() - 30 * 86400
    links = {u: t for u, t in links.items()
             if datetime.fromisoformat(t).timestamp() > cutoff}
    try:
        with atomic_open(POSTED_LINKS_FILE) as f:
            json.dump(links, f, indent=2)
    except Exception as e:
        logger.error(f"Error saving posted links: {e}")

# Initialize TitleDB Manager
titledb_json_dir_relative = "titledb"
titledb_json_dir_absolute = os.path.join(current_directory, titledb_json_dir_relative)
db_manager: Optional[TitleDBManager] = None
try:
    db_manager = TitleDBManager(titledb_json_path=titledb_json_dir_relative)
except FileNotFoundError as e:
    logger.error(f"Error initializing TitleDBManager: {e}")
    logger.warning("Screenshots from titledb will be unavailable.")

FEED_DOWN_FILE = os.path.join("data", "feed_down.txt")  # local only, not synced to the Gist

async def report_feed_state(error: Optional[str]):
    """Alerts once when the feed goes down and once when it comes back, not on every run."""
    was_down = os.path.exists(FEED_DOWN_FILE)
    if error is None:
        if was_down:
            os.remove(FEED_DOWN_FILE)
            await send_message_to_admin("✅ RuTracker feed is reachable again.")
        return
    if was_down:
        logger.warning(f"Feed still unreachable ({error}); alert already sent.")
        return
    with atomic_open(FEED_DOWN_FILE) as f:
        f.write(error)
    await send_error_to_telegram(f"Failed to fetch or parse feed: {error}\nNo more alerts until it recovers.")

async def main_loop():
    logger.info("-------------------------------------")
    logger.info("Starting RuTracker Feed Checker...")
    logger.info(f"Mode: {'Test' if IS_TEST_MODE else 'Production'}")
    logger.info(f"Log enabled: {LOG}")
    logger.info("-------------------------------------")

    entry_link_in_progress = "N/A"; processed_count = 0

    try:
        if IS_TEST_MODE:
            specific_entry_link_for_test = TEST_LAST_ENTRY_LINK
            if not specific_entry_link_for_test or not specific_entry_link_for_test.startswith('http'):
                logger.error("Test mode enabled, but 'test_last_entry_link' is invalid or not set."); return
            # Use the actual title from the feed if available, otherwise a placeholder
            entries_to_process = [{'link': specific_entry_link_for_test, 'title': 'TEST_MODE_FETCH_TITLE'}]
            logger.info(f"TEST MODE: Processing single link: {specific_entry_link_for_test}")
        else:
            await retry_tracker_homebrew()
            last_processed_link = await asyncio.to_thread(read_last_entry_link, last_entry_file_path)
            last_processed_time = await asyncio.to_thread(read_last_entry_time, last_entry_time_file_path)
            new_entries = await get_new_feed_entries(FEED_URL, last_processed_link, last_processed_time)
            await report_feed_state((feed_handler.last_error or "unknown error") if new_entries is None else None)
            if new_entries is None: return
            if not new_entries: logger.info("No new feed entries found."); await send_message_to_admin("No new feed entries found."); return
            logger.info(f"Processing {len(new_entries)} new entries...")
            entries_to_process = new_entries

        # Create a single per-cycle log file for all entries
        cycle_log_file = os.path.join("log", "log_tg_send.txt")
        with open(cycle_log_file, "w", encoding="utf-8") as f:
            f.write(f"=== BOT RUN CYCLE {datetime.now().isoformat()} ===\n")
            f.write(f"Entries to process: {len(entries_to_process)}\n\n")

        for entry in entries_to_process:
            entry_link = entry.get('link')
            entry_title_feed_or_placeholder = entry.get('title', 'TEST_MODE_FETCH_TITLE')
            if not entry_link: logger.warning("Skipping entry with missing link."); continue
            entry_link_in_progress = entry_link

            logger.info(f"\n--- Processing Entry ---")
            logger.info(f"Link: {entry_link}")

            # Deduplication: skip if already posted; updates only if not posted since the feed update time
            is_updated_entry = "[Обновлено]" in entry_title_feed_or_placeholder or "[Updated]" in entry_title_feed_or_placeholder
            posted_links = load_posted_links()
            if not IS_TEST_MODE and is_already_posted(entry, posted_links, is_updated_entry):
                logger.info(f"SKIP: Already posted {entry_link} on {posted_links[entry_link]}")
                # Advance past it, or every later run re-reads the same feed tail.
                await mark_entry_processed(entry)
                continue

            try:
                parsed_data = await parse_tracker_entry(entry_link, entry_title_feed_or_placeholder)
            except ValueError as parse_err:
                err_msg = str(parse_err)
                logger.warning(f"Parse failed for {entry_link}: {err_msg}")
                await send_error_to_telegram(
                    f"Failed to parse tracker page.\n\n<b>Reason</b>: {html.escape(err_msg)}",
                    entry_url=entry_link
                )
                # Any fetch failure: stop — entry will be retried on next run
                # (continue only for content parse errors, not fetch errors)
                if "fetch page content" in err_msg.lower():
                    logger.warning("Stopping entry processing due to fetch error. Remaining entries will be retried next run.")
                    break
                # A content error repeats on every retry: it is reported once, then skipped.
                if not IS_TEST_MODE:
                    await mark_entry_processed(entry)
                continue
            except Exception as parse_err:
                logger.error(f"Unexpected error parsing {entry_link}: {parse_err}")
                await send_error_to_telegram(
                    f"Unexpected parse error.\n\n<b>Error</b>: {html.escape(type(parse_err).__name__)}: {html.escape(str(parse_err))}",
                    entry_url=entry_link
                )
                continue

            if parsed_data:
                page_display_title, title_text_for_youtube, cover_image_url, magnet_link, cleaned_description, torrent_size, torrent_language, genres, raw_update_text, is_homebrew, homebrew_sources, screenshot_links = parsed_data

                if not page_display_title or page_display_title == "Unknown Title":
                     logger.error(f"Parser failed to extract display title for {entry_link}. Skipping.")
                     await send_error_to_telegram(f"Parser failed to extract display title for link: {entry_link}", entry_url=entry_link)
                     if not IS_TEST_MODE:
                         await mark_entry_processed(entry)
                     continue
                if not title_text_for_youtube:
                     logger.warning(f"Parser failed to extract title block for YT search. Using display title '{page_display_title}' as fallback.")
                     title_text_for_youtube = page_display_title

                logger.info(f"Display Title: '{page_display_title}'")
                logger.info(f"Title for Search/Lookup: '{title_text_for_youtube}'")

                is_updated = is_updated_entry
                update_prefix = "<b>[Обновлено]</b> " if is_updated else ""
                title_link_html = f'<a href="{entry_link}">{html.escape(page_display_title)}</a>'
                final_title_for_telegram = f"{update_prefix}{title_link_html}"

                # A landscape cover goes first in the album with the screenshots; RuTracker covers are portrait
                cover_image_url = await find_landscape_cover(title_text_for_youtube, STEAMGRIDDB_API_KEY) or cover_image_url

                # Search for Trailer (a link in the title)
                current_trailer_url = None # For digest
                try:
                    candidates = await search_trailer_on_youtube(title_text_for_youtube, YOUTUBE_API_KEY)
                    validated_trailer = None

                    for candidate_url, candidate_title in candidates:
                        is_relevant = await validate_yt_title_with_gpt(title_text_for_youtube, candidate_title)
                        if is_relevant:
                            validated_trailer = (candidate_url, candidate_title)
                            break

                    if validated_trailer:
                        trailer_url, found_yt_title = validated_trailer
                        current_trailer_url = trailer_url
                        logger.info(f"Trailer validated: '{found_yt_title}' — {trailer_url}")
                        if 'Trailer</a>' not in final_title_for_telegram:
                            final_title_for_telegram += f' | <a href="{trailer_url}">Trailer</a>'
                    elif candidates:
                        # No candidate passed — report the best (first) one
                        best_url, best_title = candidates[0]
                        logger.warning(f"No candidate passed validation. Best: '{best_title}'")
                        await notify_mismatched_trailer(title_text_for_youtube, best_title, best_url)

                except Exception as yt_err:
                    logger.warning(f"YouTube search/validation failed: {yt_err}")

                # Screenshots come from the release post itself (the "Скриншоты" spoiler).
                # A repost ([Обновлено]) sends the file_ids of the first post: no image host again
                local_screenshot_paths: List[str] = load_screenshot_cache().get(entry_link, [])
                if local_screenshot_paths:
                    logger.info(f"Screenshots: {len(local_screenshot_paths)} cached Telegram file_ids.")
                elif screenshot_links and db_manager:
                    screenshot_urls = [url for thumb, link in screenshot_links if (url := await resolve_full_image(thumb, link))]
                    if screenshot_urls:
                        local_screenshot_paths = await db_manager.download_screenshots(
                            screenshot_urls, game_title=title_text_for_youtube
                        )
                screenshots_from_post = bool(local_screenshot_paths)
                # No originals in the post: eShop screenshots from TitleDB (they guess wrong for homebrew)
                if not local_screenshot_paths and not is_homebrew and db_manager:
                    game_db_data = await asyncio.to_thread(db_manager.find_game_data, title_text_for_youtube)
                    if game_db_data and isinstance(game_db_data.get('screenshots'), list):
                        local_screenshot_paths = await db_manager.download_screenshots(
                            game_db_data['screenshots'], nsuid=game_db_data.get('nsuId'), game_title=title_text_for_youtube
                        )

                # Send to Telegram
                try:
                     sent_file_ids = await send_to_telegram(
                          final_title_for_telegram,
                          cover_image_url,
                          magnet_link,
                          cleaned_description,
                          entry_link,
                          local_screenshot_paths,
                          cycle_log_file=cycle_log_file,
                          torrent_size=torrent_size
                     )
                     processed_count += 1
                     if screenshots_from_post and sent_file_ids:
                         save_screenshot_file_ids(entry_link, sent_file_ids)

                     if is_homebrew and not IS_TEST_MODE:
                         await register_tracker_homebrew(page_display_title, homebrew_sources)

                     # Add to daily digest after successful send
                     try:
                         # Build update_description directly from parser's raw update text
                         update_description = None
                         if is_updated and raw_update_text:
                             # Strip the "<b>Оновлено:</b>" / "<b>Обновлено:</b>" prefix (keeping the <a> link if present)
                             update_text = re.sub(r'^<b>(<a[^>]+>(?:Оновлено|Обновлено)</a>):</b>\s*\n*', r'\1:\n', raw_update_text)
                             update_text = re.sub(r'^<b>(?:Оновлено|Обновлено):</b>\s*\n*', '', update_text)
                             # Remove HTML tags EXCEPT <a> tags (keep links)
                             update_text = re.sub(r'<(?!/?a\b)[^>]+>', '', update_text)

                             # Escape HTML entities but preserve <a> tags
                             parts = re.split(r'(<a\s+[^>]*>.*?</a>)', update_text)
                             escaped_parts = []
                             for part in parts:
                                 if part.startswith('<a '):
                                     escaped_parts.append(part)  # Keep <a> tags as-is
                                 else:
                                     escaped_parts.append(html.escape(part))  # Escape text
                             update_text = ''.join(escaped_parts)

                             update_description = update_text[:200]  # Limit length
                             # Fix broken HTML tags from truncation
                             # Remove any incomplete HTML tag at the very end (like `<a` or `</` or `<`)
                             update_description = re.sub(r'<[^>]*$', '', update_description)
                             # Close any unclosed <a> tag at the end to keep HTML tags balanced
                             open_tags = len(re.findall(r'<a\s', update_description))
                             close_tags = len(re.findall(r'</a>', update_description))
                             if open_tags > close_tags:
                                 update_description += '</a>'
                             update_description = update_description.strip() or None

                         # Add to daily digest (skip in test mode to avoid duplicates)
                         if not IS_TEST_MODE:
                             digest_manager.add_entry(
                                 title=page_display_title,
                                 entry_url=entry_link,
                                 size=torrent_size,
                                 language=torrent_language,
                                 is_updated=is_updated,
                                 update_description=update_description,
                                 genres=genres,
                                 trailer_url=current_trailer_url
                             )
                             logger.info(f"Added to daily digest: {page_display_title}")
                         else:
                             logger.debug(f"TEST MODE: Skipped adding to digest: {page_display_title}")
                     except Exception as digest_err:
                         logger.warning(f"Failed to add entry to digest: {digest_err}")

                     if not IS_TEST_MODE:
                         save_posted_link(entry_link)
                         await mark_entry_processed(entry)
                except TypeError as te:
                     logger.error(f"TypeError calling send_to_telegram: {te}. Check function signature.")
                     logger.error(traceback.format_exc())
                     await send_error_to_telegram(f"TypeError calling send_to_telegram for {entry_link}.", entry_url=entry_link)
                     continue
                except Exception as tg_err:
                     logger.error(f"Error sending entry {entry_link} to Telegram: {tg_err}")
                     # Don't write last entry link if sending failed
                     continue

                # Delay
                if not IS_TEST_MODE and len(entries_to_process) > 1 and entry is not entries_to_process[-1]:
                    logger.info("Waiting 60 seconds before processing next entry...")
                    await asyncio.sleep(60)
            else:
                logger.warning(f"Failed to parse data for entry: {entry_link}. Skipping.")
                send_error = True;
                # Avoid sending error if the feed itself failed (new_entries would be None)
                if not IS_TEST_MODE and 'new_entries' in locals() and new_entries is None: send_error = False
                if send_error: await send_error_to_telegram(f"Parser returned empty data (no exception raised).\n\n<b>Reason</b>: Unknown — check bot.log for details", entry_url=entry_link)
                if not IS_TEST_MODE:
                    await mark_entry_processed(entry)

        # Loop Finished
        if processed_count > 0: logger.info(f"Successfully processed {processed_count} entries.")
        elif IS_TEST_MODE and processed_count == 0: logger.info("Test run finished, but the test entry failed processing.")
        elif not IS_TEST_MODE and 'entries_to_process' in locals() and not entries_to_process: pass # Normal case: no new entries
        elif not IS_TEST_MODE and 'entries_to_process' in locals() and entries_to_process and processed_count == 0:
             logger.info("Finished processing feed, but no entries were successfully parsed and sent.")
             
        # Send log file to admin if any entries were processed to check formatting
        if processed_count > 0 and os.path.exists(cycle_log_file):
             await send_document_to_admin(cycle_log_file, caption=f"Cycle Log: Processed {processed_count} entries")




        entry_link_in_progress = "N/A"

    except Exception as e:
        error_type = type(e).__name__; error_message = str(e); stack_trace = traceback.format_exc()
        error_details = (f"Unhandled error in main loop.\n"
                         f"Last Link Attempted: {entry_link_in_progress}\n\n"
                         f"<b>Error type</b>: {error_type}\n"
                         f"<b>Error message</b>: {html.escape(error_message)}\n\n"
                         f"<b>Stack Trace</b>:\n<pre>{html.escape(stack_trace)}</pre>")
        logger.error(f"FATAL ERROR in main_loop: {stack_trace}")
        await send_error_to_telegram(error_details)
    finally:
        await close_clients()

if __name__ == "__main__":
    asyncio.run(main_loop())
# --- END OF FILE main.py ---
