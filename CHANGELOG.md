# Changelog

All notable changes to the RuTracker Bot project will be documented in this file.

## [v0.7.90] - 2026-12-04

### Fixed
- A feed outage sends one alert with the reason (for example `HTTP 522` or `TimeoutError()`), not one alert every 30 minutes. A second message comes when the feed is reachable again. The state is in the local file `data/feed_down.txt`, which is not synced to the Gist.
- The feed log shows `repr()` of the error: a timeout has an empty text.

## [v0.7.89] - 2026-11-06

### Changed
- Screenshot fixes from rutracker-games 1.1.0/1.2.0. The originals of imageban, GOG and riotpixels thumbnails and direct picture links come from the URLs, without the host's page. ImgBB and PostImages pages give theirs in og:image. A fastpic /big/ link put in as is goes to its view page. imagebam stubs are skipped.
- fastpic stays on its view page and the signed link: an unsigned /big/ address answers 404 to the bot (live check: 69/69 screenshots from 18 releases).

## [v0.7.88] - 2026-11-06

### Changed
- Every post has one layout: the cover with the caption, the rest of the text, then the screenshots album. The cover is no longer the first item of the screenshots album, and there is no album-with-caption strategy.

## [v0.7.87] - 2026-11-06

### Added
- Landscape cover from SteamGridDB (`STEAMGRIDDB_API_KEY`): a 920x430 grid of the game with the exact release name. It goes first in one album with the screenshots, with the caption on it. Without an exact match the RuTracker cover is used. A portrait cover goes alone, and the screenshots follow as their own album.

### Removed
- The YouTube trailer thumbnail in posts. The "Trailer" link in the title stays.

## [v0.7.86] - 2026-11-06

### Fixed
- No "No Cover" placeholder picture. A release without a cover (or with a cover that fails to download) is posted as text, with its screenshots after it.

## [v0.7.85] - 2026-11-06

### Added
- Screenshot cache: `data/screenshot_file_ids.json` keeps the Telegram file_ids of each topic's own screenshots. A repost of the same topic ([Обновлено], ~46% of posts) sends them by file_id, without the image hosts and without a new upload. TitleDB screenshots are not cached. Within one post, the groups after the first also get the screenshots by file_id.

### Fixed
- One screenshot goes as a photo. A Telegram media group needs 2-10 items, so a release with one screenshot failed to send them.

## [v0.7.84] - 2026-11-06

### Fixed
- The image host page is fetched up to 3 times, 1 s apart, when it fails or has no original. fastpic sometimes answers with an error page (HTTP 502, or "Could not connect to DB server" with HTTP 200); before, one such answer dropped the screenshot. Idea from github.com/sukiboo/fastpic_redirect.

## [v0.7.83] - 2026-11-06

### Changed
- A thumbnail is never posted. A screenshot whose original cannot be found on the image host page is dropped. A bare image in the post is kept unless it is a host's scaled copy (`/thumb/`, `/thumbs/`, `/preview/`).
- When a release has no original screenshots, the bot uses the eShop screenshots from TitleDB again, as before v0.7.81 (still not for homebrew).

## [v0.7.82] - 2026-11-06

### Changed
- Release screenshots are the originals, not thumbnails. The bot opens each thumbnail's link (the fastpic or imageban viewer page with ads) and takes the full image named by the thumbnail's file hash, skipping the scaled `/thumb/` and `/preview/` copies. If the page fails, the thumbnail is used.
- AVIF originals (fastpic) are converted to JPEG before upload, because Telegram does not show AVIF. A downloaded file that is not an image is skipped.

### Security
- RuTracker cookies in the shared HTTP session are host-only for `rutracker.org`. Before, aiohttp sent them to every host the session called (image hosts, GitHub, APIs).

## [v0.7.81] - 2026-11-06

### Changed
- Release screenshots now come from the "Скриншоты" spoiler of the RuTracker post itself (ported from the rutracker-games extension), in full size (fastpic `/thumb/` -> `/big/`), up to 4 per post. TitleDB screenshots are no longer used, and homebrew posts get their own screenshots too. `parse_tracker_entry` returns the screenshot URLs as a 12th value.

## [v0.7.80] - 2026-10-23

### Fixed
- Manual releases go out oldest release date first, so the 5-per-run cap drains a backlog in the order the releases came out. Before, the order was the queue order, and a release could wait a week behind newer rows.
- A SwitchPorts store entry is announced with the tag and link of the latest GitHub release. The store `version_hint` could be older (Tico showed 0.7.8 while 0.8.0 was out).

## [v0.7.79] - 2026-10-15

### Fixed
- The homebrew digest puts Windows, Linux, macOS and PC releases in one `=== PC ===` section. A release for `Windows/Linux/macOS` was printed three times.

## [v0.7.78] - 2026-10-14

### Fixed
- A feed check with no new entries again sends "No new feed entries found." to the admin chat. `v0.7.70` removed this message, so a quiet feed looked like a stopped bot.

## [v0.7.77] - 2026-10-14

### Changed
- Homebrew platform classification first uses direct Anthropic Messages API with `claude-haiku-5-5`, low effort and a JSON schema restricted to the supplied repositories. `ANTHROPIC_API_KEY` enables it; `HOMEBREW_CLASSIFIER_MODEL` can select Sonnet instead.
- Missing credentials, HTTP errors, timeouts, incomplete responses and invalid classifications fall back to the existing OpenRouter chain (GPT-5.6 Luna → DeepSeek V4 Flash → Gemini 3.5 Flash Lite). Validation failures also advance that chain.
- Provider, actual model and token usage are logged. OpenRouter response cost is logged when available; Anthropic token usage is not a confirmation of which credit balance paid for the request.

## [v0.7.76] - 2026-10-14

### Fixed
- RuTracker homebrew source discovery now classifies each verified GitHub/GitLab project through the existing AI client, using its description, README and release files. Switch ports and PC upstreams become separate tracked sources and homebrew digest releases.
- AI output is restricted to the supplied repositories and Switch/PC platforms. SDKs and uncertain sources are excluded. Current release URLs and versions come from the repository API, not the model. Switch entries use the existing Store sync; PC entries stay in the PC digest section.
- Unresolved classifications are retained in local `data/pending_homebrew_sources.json`. Production RuTracker runs retry up to three pending posts before fetching new topics. Repeated successes do not duplicate sources or releases.

## [v0.7.75] - 2026-10-14

### Fixed
- Emu Radar can queue releases through the restricted `radar_queue.py` gateway without reading root credentials. Requests validate platform, URLs, payload size and publication fields. The root launcher serializes inbox writers.
- Adding an existing Switch release retries its Store registration without queuing a duplicate. Vita and PS1 releases are not added to the Switch Store.
- Deployment enables the Radar bridge and installs authenticated `gh`, required by the existing Store synchronization.
- Scheduled runners use the authenticated `gh` account for Store writes instead of the collector's read-only token; token fragments are no longer printed by the runner.

## [v0.7.74] - 2026-10-12

### Added
- **New Homebrew Reach the Emu Radar Store**: each new Switch homebrew digest item (collectors and manual releases) gets its project's GitHub repo added to `manual.json` in `rashevskyv/emuradar-store` (`services/store_sync.py`). A direct GitHub link is used as is; another link is read once and the bot's LLM names the repo, which must appear on that page and exist on GitHub. Repos already in `catalog.json` or `manual.json` (disabled rows included) are not written again. Category: keyword heuristic (emu, tool, else port). At most 20 additions per run. Runs in the homebrew digest sender before the send; `STORE_SYNC=0` turns it off; it runs only when `gh` is installed. Verification: host tests pass (224 passed, WSL pytest; new `test_store_sync.py`); live run not done.

### Changed
- `services/store_manual.py`: one-read, one-write batch writer (`add_manual_rows`) and `read_manual_rows`. `sync_release` (used by `add_release.py`) behaves as before.
- Digest entries appended by `add_entry` carry `store_sync: "pending"`. Legacy entries have no flag and are never synced, so the first run after deploy does not flood the store.

## [v0.7.73] - 2026-10-12

### Added
- **Manual Releases Reach the Store**: `add_release.py` also adds each GitHub repo to `manual.json` in `rashevskyv/emuradar-store` through `gh api` (`services/store_manual.py`). The Emu Radar Store, the Kefir Hub Ports filter and the digest then read one library. Idempotent; a `disabled` row is re-enabled. A missing `gh` or a failed call prints a warning and never fails the queue. Verification: host tests pass (new `test_store_manual.py`, fake `gh`); live `gh` write not done, no release was queued.

### Changed
- **SwitchPorts reads the Emu Radar Store**: Phase 1e fetches `catalog.json` (slugs, titles, versions) and `repo.json` (release dates) from `rashevskyv/emuradar-store` instead of parsing the SwitchPorts README. The README parser stays as the fallback when the store is unreachable or invalid (warning logged). Stored state keeps the GitHub slug keys; store entries carry `source: "store"` and the release date in `updated`. The first run after the change seeds unseen ports silently, so nothing is re-announced. Store path shows real titles for emulator rows (README path still reads the System column). Verification: host tests pass (199 passed, WSL pytest); live run not done. Live digest behaviour: pending the next daily run.

## [v0.7.71] - 2026-10-12

### Fixed
- **Server Runner State Race**: The universal Linux runner and standalone custom collector share `data/.runner.lock` for the entire download → process → upload cycle. Concurrent daily, homebrew, SWUK and RuTracker jobs can no longer replace each other's manual-release flags and sync bases. On October 12 the homebrew run selected five previously published manual releases again, exhausting the limit before reaching Silent Hill 2 and the four October 11 additions. A concurrency test exercises both real launchers with fake Python commands.

## [v0.7.70] - 2026-10-09

### Fixed
- **Atomic State Writes**: All bot state, cache and registry files are written through `utils/atomic_io.atomic_open` (temp file + `os.replace`). A concurrent reader or the Gist uploader can no longer see a half-written file. This is the likely cause of the truncated `list_hb.json` (61440 → 12288 bytes, Sept 2026).
- **Fail Loudly on Unreadable State**: The homebrew collector now stops with an error when the registry or a state file cannot be read, instead of continuing with an empty one. An empty registry had silently stopped GitHub/GitLab tracking since September, and an empty state would be saved over the real one. `main.py` likewise stops (and reports to Telegram) on an unreadable `posted_links.json` instead of reposting the whole feed.
- **Feed Cursor by Update Time**: New entries are selected by feed update time (`data/last_entry_time.txt`, synced via Gist). An updated last-processed topic jumping to the top no longer hides newer entries. Without a saved time the link cursor is used as before.
- **No Repeated Parse Errors**: Entries with content parse errors (not fetch errors) are reported once and skipped, instead of being retried and reported every cycle.
- Removed the "No new feed entries found." admin message sent on every idle run.

### Data
- Restored `list_hb.json` in the Gist (345 entries; the truncated copies were exact prefixes of it) and re-added the 342 registry entries dropped from `hb_state.json`, baselined at each repository's current latest release so the restore does not trigger a burst of old updates.

### Chore
- Removed generated files from git (`failing_part.html`, `log_tg_send.txt`, `test_badge_output.jpg`, `tmp_videos/`).

## [v0.7.69] - 2026-10-09

### Fixed
- **RuTracker Reposting Loop**: An invalid `list_hb.json` (the Gist copy has been truncated since September) made v0.7.68 abort the whole Gist upload and stop the download midway. Every run then restored a stale `last_entry.txt`, re-read the same feed tail and reposted `[Обновлено]` entries. Now only the invalid registry copy is skipped; the rest of the state syncs, and a valid copy (local or Gist) replaces a broken one.
- **Feed Deduplication**: `[Обновлено]` entries are reposted only when the feed update time is later than our last post of that topic. Entries skipped as already posted now advance `last_entry.txt`.

## [v0.7.68] - 2026-10-09

### Added
- **RuTracker Homebrew Discovery**: Production homebrew posts register one explicit, validated GitHub/GitLab source in the Switch homebrew registry after sending. Source links are read before description cleaning. Existing registry/manual sources are skipped; missing or ambiguous sources and lookup failures are logged. Tracking starts at discovery time without a second announcement of the current release; test mode does not register sources.

### Fixed
- **Homebrew Registry Sync**: `list_hb.json` now keeps independent local/remote additions, remote metadata and distinct existing aliases. A saved sync base prevents unchanged deleted entries from returning. Invalid registries abort synchronization instead of overwriting a valid copy.

## [v0.7.67] - 2026-10-09

### Added
- **Custom Releases Collector (`antoxa2584x`)**: Added `antoxa2584x` to the monitored GitHub authors. The existing collector discovers all public repositories, including forks and future repositories, and applies its Nintendo Switch and recency filters. The first pass uses the existing 21-day window.

## [v0.7.66] - 2026-10-07

### Fixed
- **Manual Release Priority**: Digest selection takes pending releases with a non-empty `inbox_id` before automatically collected rows, preserving order within each group and the five-entry limit. `add_release.py --status` displays the same priority order. Stored queue order and publication tracking remain unchanged.

## [v0.7.65] - 2026-10-04

### Fixed
- **Digest Splitting (`_split_digest_message`)**: A digest over 4096 characters is split between whole `=== ... ===` sections, so a section that fits in one message is never torn; the last homebrew entry (Tico Snes9x) and the footer no longer land alone in a second message. A section longer than the limit is split at entry boundaries into the fewest roughly equal chunks, and each continuation repeats the section header.

## [v0.7.64] - 2026-10-03

### Added
- **Manual Release Inbox (`add_release.py`)**: `python add_release.py <GitHub URL>` reads the version, link and date from GitHub, generates the name and Ukrainian description with the LLM (or takes `--name` / `--description`), and adds the row to `manual_inbox.json` in the Gist. Only this script writes the inbox; every server download copies new inbox rows into `manual_releases.json` (`absorb_inbox`, matched by `inbox_id`), and an inbox row stays until the digest has published it, so a row lost to an upload is queued again. `--status` shows what is waiting, queued and published; `--dry-run` previews. Replaces the download → edit → upload routine.

### Fixed
- **Lost Manual Releases (2026-10-03)**: noJMe, NFS Underground 2 and MarathonRecomp were marked `processed` at 07:00Z but never reached `homebrew_digest_data.json` or the post. The server runners share `data/`, and `upload_state` read the local file before fetching the truncated Gist copy, then wrote the merge back over the digest entries another runner had just added. Upload now reads the local file after the network fetch.
- **Manual Releases Marked Before Sending**: `process_manual_releases()` no longer sets `processed`. The homebrew and daily digests mark a manual release processed after a successful send, and only if its URL is in the digest data; otherwise it stays pending for the next digest. The stats message counts the published rows.
- **Re-queueing a Manual Release**: The `manual_releases.json` merge takes `processed` from the side that changed it since the last sync, so un-processing a row in the Gist is no longer reverted by a server's unchanged copy. A stale copy still cannot re-queue a published row; without a sync base a row processed on either side stays processed.

## [v0.7.63] - 2026-10-02

### Fixed
- **Gist Sync (`manual_releases.json`)**: `sync_gist_state.py` merges the registry three-way against the Gist content of this machine's last sync (`data/.gist_base/`). A row queued from another machine during a server cycle is no longer deleted by the server's upload; this dropped noJMe and NFS Underground 2 on 2026-10-02. A stale copy no longer brings back a row the server has re-versioned; this re-queued Wine-NX `test-build-2` on 2026-10-01. An upload whose pre-merge fetch fails is aborted instead of uploading unmerged files.
- **Custom Releases Collector**: A failed repository listing or release lookup no longer marks the author as checked: a new author keeps the 21-day window, and an existing author is retried from their own last complete check. A failed release lookup no longer queues a placeholder `v1.0.0` row, and an unreadable `manual_releases.json` aborts the run instead of rewriting the registry with only the new rows. Null or non-string fields in the LLM reply no longer reach the queue. Repositories are matched by `owner/repo`, so `FPSLocker-Warehouse` is no longer hidden behind `FPSLocker`, and an entry without a URL no longer hides every repository.
- **Collector Gist Sync Scope**: The collector syncs only `manual_releases.json` and `custom_releases_state.json`. Its full sync reset `last_entry.txt` after `main.py` had advanced it and bypassed the runner's eShop exclusion.
- **Test Isolation**: Tests also point `GIST_ID` at a Gist that does not exist, so a `sync_gist_state.py` subprocess started by a test cannot reach the production Gist.

### Changed
- **Collector Launchers**: `run_custom_collector.bat` and `run_custom_collector.sh` no longer print a hand-copied author list.

## [v0.7.62] - 2026-10-02

### Fixed
- **Test Isolation (`conftest.py`)**: The test suite no longer reaches the production Gist or writes into the live `data/` and `config/` directories. Every eShop rotation test used to force-upload the local `data/eshop_*` state files, so each `pytest` run replaced the Live Showcase state in the Gist with a stale local copy. An autouse fixture now blocks `sync_gist_state.upload_state` / `download_state` and redirects the eShop state and region-price cache paths to a temp dir; `test_missing_gist_id_is_fatal` no longer rewrites `config/local_settings.json`.
- **Homebrew Digest Truncation (`limit_to_sentences`)**: A description over the character limit is cut at a sentence end instead of at the last dot, so a version such as `v0.3.5` or a file name no longer ends the post mid-token.
- **Gist State Restore**: Re-added `noJMe (corax89)` and `Need for Speed: Underground 2 (antoxa2584x)` to `manual_releases.json` after a server upload dropped them, with the NFS Underground 2 description shortened to 211 characters. Restored the three eShop state files from the last revision before the test runs (30 showcase cards, 134 history entries). Written as one Gist revision and verified by re-reading every file.

## [v0.7.61] - 2026-10-02

### Changed
- **Custom Releases Collector (`SKIP_REPOS`)**: The collector no longer queues the build-infrastructure repositories of `aks796` (`android32`, `libnx32`, `mesa-switch32`, `mesa32`, `ffmpeg32`), so only end-user releases reach `data/manual_releases.json`. Covered by `test_custom_releases_collector.py`.

### Fixed
- **Documentation & Scripts**: Added `aks796` to the tracked-author lists in `README.md`, `GEMINI.md`, `run_custom_collector.bat`, and `run_custom_collector.sh`.

## [v0.7.60] - 2026-10-02

### Added
- **Manual Release (`Need for Speed: Underground 2`)**: Added `antoxa2584x/nfsu2-sw` v0.3.5 for Switch with a Ukrainian description and `processed: false`. Downloaded before editing, uploaded, and verified the entry directly in Gist (280 entries, noJMe preserved).

## [v0.7.59] - 2026-10-02

### Added
- **Manual Entry (`noJMe`)**: Added `noJMe (corax89)` for Switch as `dev (6da353a)`, with a Ukrainian description and `processed: false`. No tagged releases are published. Downloaded manual releases before editing, uploaded the merged list, and verified the new entry directly in Gist (279 total entries).

## [v0.7.58] - 2026-10-02

### Added
- **Custom Releases Collector (`aks796`)**: Added `aks796` to the monitored GitHub authors. The existing collector discovers their repositories automatically and applies its Nintendo Switch and recency filters.

## [v0.7.57] - 2026-10-01

### Added
- **Manual Release Addition (`Far Cry / NearChuckle`)**: Added Nintendo Switch port `Far Cry (NearChuckle NX) (artslay)` v`1.0.1` (`https://github.com/artslay/NearChuckle_nx/releases/tag/1.0.1`) with Ukrainian description, `Switch` platform grouping, and `processed: false` status to `data/manual_releases.json`.
- **Gist State Synchronization**: Pulled authoritative manual releases state from GitHub Gist, added `Far Cry (NearChuckle NX) (artslay)` bringing the total registry count to 278 entries, and pushed the updated state back to Gist.

## [v0.7.56] - 2026-09-28

### Added
- **Nintendo First-Party Priority Deals Showcase (`send_eshop_deals.py`)**:
  - Published discounted titles from `NINTENDO_FIRST_PARTY_GAMES` out-of-order, beyond the standard 30-card capacity limit and popularity displacement checks in the active deals showcase topic (`561344`).
  - Active Nintendo first-party cards do not consume standard showcase slots; capacity limits (default 30) and popularity displacement apply strictly to standard cards.
  - Strict exact title matching against `NINTENDO_FIRST_PARTY_GAMES`: normalized exact comparison prevents DLC, Expansion Passes, or non-base packages (such as *Super Mario Odyssey DLC* or *The Legend of Zelda: Breath of the Wild Expansion Pass*) from being classified as Nintendo first-party base games.
  - Distinguished discount expiration from price updates: if the live API confirms a discount is still active but price or percentage changed, the card message is updated in-place via Telegram API without deleting the card; on Telegram error, state is preserved for subsequent retry.
  - Expired cards are safely deleted via `safe_delete_showcase_message()` only when the sale has confirmed ended; after successful deletion, the showcase update notification is sent/refreshed so it immediately drops links to deleted cards.
  - Nintendo first-party candidates bypass cooldown checks while strictly confirming live discounts via the Nintendo Price API and deduplicating against active showcase cards.
  - Automatically recognizes existing untagged Nintendo first-party cards at cycle start and promotes them to the priority category without sending duplicate messages.
  - Updated showcase notification formatting and CLI `--list` summary to explicitly display regular vs. Nintendo card breakdowns (`«30 regular + N Nintendo»`).
  - Added focused regression tests in `test_eshop_us_deals.py` covering exact title classification, active discount in-place price edits, full 30-card showcase retention with Nintendo deals, safe deletion on sale expiration, and state preservation on deletion failure.

## [v0.7.55] - 2026-09-28

### Added
- **Manual Release Addition (`Need for Speed: Most Wanted`)**: Added native Nintendo Switch port `Need for Speed: Most Wanted (StevensND)` v`v1.0.0` (Xbox 360 edition port, `https://github.com/StevensND/nfsmw-nx/releases/tag/v1.0.0`) with Ukrainian description, `Switch` platform grouping, and `processed: false` status to `data/manual_releases.json`.
- **Gist State Synchronization**: Pulled authoritative manual releases state from GitHub Gist, added `Need for Speed: Most Wanted (StevensND)` bringing the total registry count to 273 entries, and pushed the updated state back to Gist.

## [v0.7.54] - 2026-09-26

### Fixed
- **US-only Nintendo eShop deals**: Discover curated first-party games through Nintendo's US catalog, confirm discounts with the live US Price API, and retain USD cards while the US sale remains active.
- **Deal cards**: Show US prices with the correct region label and direct US store link. Added focused regression tests for US price validation and showcase rotation.

## [v0.7.53] - 2026-09-20

### Added
- **Manual Release Addition (`Autorun`)**: Added Nintendo Switch Windows PC game and app runner `Autorun (danfromtico)` v`test-build-3` (formerly Wine-NX, `https://github.com/danfromtico/autorun/releases/tag/test-build-3`) with Ukrainian description, `Switch` platform grouping, and `processed: false` status to `data/manual_releases.json`.
- **Gist State Synchronization**: Downloaded authoritative state from GitHub Gist, merged recent automated collector discoveries (`Total Party Kill`, `Duke Dashington Remastered`, `Heart Star`, `Wine (NaGaa95)`), appended `Autorun (danfromtico)`, and uploaded the updated 259-entry registry back to Gist.
- **Homebrew State Sync**: Added UDB, ForTheUsers, VitaDB, and SwitchPorts state files to Gist synchronization and merged their entries using update dates.
- **UDB Release Classification**: Used the persisted digest time and exact repository identity to distinguish new apps from updates, with regression coverage.

## [v0.7.52] - 2026-09-18

### Fixed
- **Cloudflare Challenge Diagnostic & FlareSolverr Fail-Fast**:
  - `parsers/tracker_parser.py`: Fixed silent FlareSolverr failures during Cloudflare challenges (HTTP 403) where previous versions repeated 15 identical failed attempts and threw an uninformative `HTTP error 403 after 15 attempts` error.
  - Implemented **Fail-Fast** error handling: if FlareSolverr is unreachable (connection refused on port 8191, e.g. Docker container stopped on Ubuntu Server), `fetch_page_content()` terminates immediately and raises an actionable `ValueError` providing the exact Docker run command to start FlareSolverr.
  - Tracked and surfaced the exact FlareSolverr error (`last_flaresolverr_error`) in the final exception so Telegram error notifications provide full diagnostic clarity.
  - Added direct fallback to mirror `rutracker.net` with `curl_cffi` before triggering FlareSolverr when `rutracker.org` is challenged.
  - Synchronized `User-Agent` returned by FlareSolverr (`FLARESOLVERR_USER_AGENT`) into subsequent HTTP request headers to ensure Cloudflare `cf_clearance` tokens remain valid.
- **Settings Loader Cookie Safety**:
  - `core/settings_loader.py`: Initialized `RUTRACKER_COOKIES` as an empty dictionary if unset (`settings.get('RUTRACKER_COOKIES') or {}`) so dynamically obtained cookies from FlareSolverr are reliably retained across the application session.

### Added
- **Ubuntu Server Deployment Documentation**:
  - `GEMINI.md`: Documented production host environment as **Ubuntu Server**, detailing Docker requirements for FlareSolverr and anti-bot challenge architecture.
  - `README.md`: Added dedicated Ubuntu Server section with commands to run, monitor (`docker ps`, `docker logs`), and test (`curl http://localhost:8191/v1`) the FlareSolverr container.
- **Unit Tests**:
  - `test_tracker_flaresolverr.py`: Added automated test suite covering unconfigured FlareSolverr, connection refusal, successful cookie/User-Agent extraction, fail-fast on unreachable service, and direct mirror bypass.

## [v0.7.51] - 2026-09-17

### Added
- **Manual Releases Addition**: Added 4 new Nintendo Switch homebrew and port releases to `data/manual_releases.json` with detailed Ukrainian descriptions, `Switch` platform grouping, and `processed: false` status for upcoming digest announcements:
  - `Jazz² Resurrection (deathkiller)` v3.8.0 (`https://github.com/deathkiller/jazz2/releases/tag/3.8.0`) — Open-source reimplementation of Jazz Jackrabbit 2 for Nintendo Switch with RAM and tilemap optimizations, split-screen local multiplayer, and performance improvements.
  - `OpenJazzNX (KranKRival)` v1.2.1 (`https://github.com/KranKRival/OpenJazzNX/releases/tag/1.2.1`) — Port of OpenJazz (reimplementation of classic platformer Jazz Jackrabbit 1) for Nintendo Switch with SDL2 support and native controls.
  - `D.Smile (1timewire1)` v1.0.1 (`https://github.com/1timewire1/D.Smile_nx/releases/tag/1.0.1`) — Full-featured VTech V.Smile educational console emulator for Nintendo Switch featuring ZIP game loading, 11 new shaders, and updated UI.
  - `Wine-NX (danfromtico)` test-build-2 (`https://github.com/danfromtico/wine-nx/releases/tag/test-build-2`) — Wine compatibility layer for Nintendo Switch to run Windows x86 (via Box64) and ARM64 applications natively in Horizon OS, featuring DXVK (Vulkan) support for DirectX titles and a new launcher.
- **Gist State Synchronization**: Downloaded current state from GitHub Gist (`python sync_gist_state.py download manual_releases.json`), merged with local state, appended the 4 new releases (expanding database to 251 entries), and uploaded the updated state to Gist (`python sync_gist_state.py upload manual_releases.json`).

## [v0.7.50] - 2026-09-15

### Fixed
- **Tracker Parser & HTML Sanitizer DOM Tree Safety**:
  - `utils/html_utils.py`: Fixed `ValueError: Cannot replace one element with another when the element to be replaced is not part of a tree` when parsing RuTracker topics with nested quotes (`q-wrap`), nested spoilers (`sp-wrap`), or elements inside decomposed blocks (such as "Скриншоты" spoilers).
  - Added defensive `element.parent is not None` guards across `clean_description_html` and `sanitize_html_for_telegram` prior to calling `replace_with()`, `unwrap()`, or `decompose()`.
  - Improved quote header parsing to handle English "wrote:" headers alongside Russian "писал(а):" without duplicating colons.
  - `parsers/tracker_parser.py`: Isolated post body cloning using `BeautifulSoup(str(post_body_div), 'html.parser')` and protected quote/line break replacements against detached DOM elements.

### Added
- **Unit Tests for Nested DOM Elements**:
  - `test_html_cleaner.py`: Added comprehensive test coverage for nested quotes, inner spoilers inside decomposed blocks, code blocks, lists, and deep nested spans.

## [v0.7.49] - 2026-09-07

### Added
- **Manual Release**: Added native source port `Star Fox Enhanced (kandowontu)` v0.0.4 for Nintendo Switch and PS Vita (`https://github.com/kandowontu/starfox-enhanced/releases/tag/v0.0.4`) with full Ukrainian description, `Switch/PSVita` platform grouping, and `processed: false` status to `data/manual_releases.json`.
- **Gist State Synchronization**: Downloaded authoritative state from GitHub Gist, merged with local state, appended `Star Fox Enhanced (kandowontu)`, and uploaded the updated 238 releases state back to Gist.

## [v0.7.48] - 2026-09-07

### Added
- **Manual Release**: Added modern source port `GZDoom NX Modern (Thorhax)` v4.14.2 (Update 1) for Nintendo Switch (`https://github.com/Thorhax/GZDoom-NX-Modern/releases/tag/Update-1`) with full Ukrainian description and `processed: false` status to `data/manual_releases.json`.
- **Gist State Synchronization**: Downloaded authoritative state from GitHub Gist, merged recent additions from remote CI collectors (235 items) and local pending drafts (Mega Man X Regenesis), added GZDoom NX Modern, and uploaded the updated 237 releases state back to Gist.

## [v0.7.47] - 2026-09-03

### Fixed
- **Gist Download Merge Safety for Manual Releases**:
  - `sync_gist_state.py`: Fixed `download_state()` merge behavior for `manual_releases.json` by adding `is_download=True` flag to `merge_json_files()`.
  - Previously, `download_state()` relied on upload merge logic that only traversed `local_data`, causing remote Gist additions (e.g. from CI collectors) to be ignored if local state was older.
  - Now, `download` guarantees all remote Gist entries are preserved and merged, while retaining local un-synced additions (`processed: false`) and honoring local deletions during `upload`.

### Added
- **Manual Release**: Added `Mega Man X Regenesis (StevensND)` v1.0.0 for Nintendo Switch (`https://github.com/StevensND/mmxregenesis_nx`) with Ukrainian description and `processed: false` status to `data/manual_releases.json` and synced to Gist.
- **Unit Tests**: Added `test_merge_manual_releases_download_and_upload()` to `test_gist_config.py` verifying both download preservation of remote additions and upload preservation of local edits/deletions.

## [v0.7.46] - 2026-09-02

### Fixed
- **Homebrew Digest Changelog & Description Compression**:
  - Fixed an issue where giant unsummarized multi-paragraph READMEs/install manuals with raw markdown (`**IMPORTANT...**`, `### Features`, `* **Live Telemetry:**`) leaked into `#homebrew_digest:` Telegram posts.
  - `digest/homebrew.py`: Implemented `sanitize_digest_description()` guardrail that strips raw Markdown (`**`, `###`, bullets, links), normalizes multi-paragraph text, limits main descriptions to 1-2 concise sentences (max ~220 chars), and limits italicized changelogs (`<i>...</i>`) to 1-2 concise sentences (max ~180 chars).
  - `collect_homebrew_updates.py`: Fixed source field preference across all repo collectors (Universal-DB, ForTheUsers, VitaDB) to prefer clean short `description` before falling back to `long_description` / `details`.
  - `collect_homebrew_updates.py`: Fixed `_get_description_cached()` to validate translated text (must contain Ukrainian Cyrillic and differ from raw input) before caching, falling back to a clean single-sentence `Додаток {fallback_name}.` instead of saving raw multi-line English markdown.
  - `collect_homebrew_updates.py`: Pre-cleaned HTML/URLs and post-cleaned markdown/bullet formatting in `summarize_and_translate_notes()` to guarantee 1-2 sentence plain-text Ukrainian summaries.
  - `services/translation.py`: Hardened `translate_short_description()` so LLM failures return `""` (empty string) instead of passing through raw multi-paragraph input text, and validated cache hits against markdown poisoning.
  - Cleaned corrupted raw markdown entries from `data/homebrew_digest_data.json` (SysMon) and purged invalid entries from `data/hb_descriptions.json`.

### Added
- **Homebrew Digest Formatting Unit Tests**:
  - `test_homebrew_digest_formatting.py`: Added comprehensive unit tests covering markdown stripping, sentence limiting, changelog preservation, fallback behavior on translation failure, and full Telegram digest message sanitization.

## [v0.7.45] - 2026-08-30

### Fixed
- **eShop Live Showcase no longer revived from stale Gist**:
  - Root cause: `send_eshop_deals.py` wrote a fresh 30-card showcase locally, but never uploaded it; the next `run_checker.sh digest/rt/hb` did a blind Gist download and restored an old 20-card file, so the next `--force` posted another batch on top of Telegram.
  - `sync_gist_state.py download`: JSON files are **merged** with local state (same rules as upload). Newer local showcase / higher `message_id` wins — stale Gist cannot clobber a good local file.
  - `run_checker.sh` (example): digest/rt/hb/swuk sync uses `--exclude-eshop-state`, so Live Showcase files are not downloaded or uploaded by non-eShop jobs.
  - `send_eshop_deals.py`: after every showcase change (`--force`/`--reset`/`--remove`/`--delete-messages`), force-uploads `eshop_active_showcase.json`, `eshop_posted_deals.json`, and `last_eshop_deals_run.json` to Gist.
  - Stale destination keys (old chats/topics) are pruned from the showcase file after each cycle.
  - New `run_checker.sh eshop` command: download eShop state → `send_eshop_deals.py --force` → safety-net force-upload.

## [v0.7.44] - 2026-08-29

### Fixed
- **Restored Expiration-Based Live eShop Showcase Rotation**:
  - `send_eshop_deals.py`: Replaced the problematic Top-30 Snapshot Diff mechanism with live sale expiration and price verification via the official Nintendo Price API (`get_game_by_fs_id` with title search fallback).
  - Cards in `data/eshop_active_showcase.json` are preserved across runs as long as their discounts remain active, eliminating unwanted churn and duplicate re-posts caused by minor popularity fluctuations.
  - When tracked sales expire or prices materially change, their Telegram messages are deleted via `safe_delete_showcase_message()`, and only the vacated slots are refilled with fresh candidate deals.
  - Guarantees 0 new card posts on daily/forced runs when the showcase is full and all tracked discounts remain active.
- **No Silent Orphans After Failed Deletes**:
  - `safe_delete_showcase_message`: `message can't be deleted` is treated as **failure** (message still exists), not success.
  - Expiration loop keeps the card in showcase tracking when deletion fails, so the slot is not freed and cron cannot stack duplicate batches.
  - Hard post cap: never publish beyond `max_active_showcase`.
- **Atomic Showcase Persistence**:
  - State files are written via temp file + `os.replace` under absolute `PROJECT_ROOT/data` paths (no relative `makedirs("data")` cwd trap).
  - Live prices on kept cards are refreshed in the showcase file to reduce false “price changed” churn.
- **Robust State Persistence & Gist Sync Merge Safety**:
  - `sync_gist_state.py`: Implemented specialized merge rules for `eshop_active_showcase.json`, `eshop_posted_deals.json`, and `last_eshop_deals_run.json`. Local active showcases with newer timestamps and higher Telegram message IDs are preserved, preventing stale/shorter Gist states from overwriting newly published cards.
  - `sync_gist_state.py` & `send_eshop_deals.py`: Standardized all data paths (`SHOWCASE_FILE`, `STATE_FILE`, `LAST_RUN_FILE`) to absolute paths anchored at `PROJECT_ROOT`, eliminating working directory divergence between `/root` and `/root/rutracker_bot`.
  - `send_eshop_deals.py`: Added diagnostic logging (`log_showcase_diagnostics`) at the start of every run detailing file path, mtime, tracked item count, and first/last `message_id`.
- **Windows Console Unicode Safety**:
  - `send_eshop_deals.py`: Configured `sys.stdout` and `sys.stderr` UTF-8 reconfigure with replacement fallback to prevent `UnicodeEncodeError` crashes on Windows `cp1251` terminals.

### Added
- **Telegram Orphan Message Cleanup Tooling**:
  - `send_eshop_deals.py`: Added `--delete-messages` / `--cleanup-orphans` CLI flags to safely parse and delete comma-separated message IDs and ID ranges (e.g. `python send_eshop_deals.py --delete-messages 564561-564590,564947-564979`) strictly within the authorized eShop topic (`561344`).
  - Orphan deletion also clears matching cooldown keys from `eshop_posted_deals.json`.

## [v0.7.43] - 2026-08-28

### Added
- **Automated Scheduling for Custom Switch Releases Collector**:
  - `.github/workflows/bot_runner.yml`: Added automated execution of `collect_custom_releases.py` at 07:00 Kyiv time (04:00 UTC), exactly 1 hour prior to the main homebrew collector (08:00 Kyiv / 05:00 UTC).
  - `.github/workflows/bot_runner.yml`: Added `run_collect_custom` option to manual `workflow_dispatch` trigger dropdown.

## [v0.7.42] - 2026-08-27

### Removed
- **Local Web2API / Port 8081 Deprecation**:
  - `collect_custom_releases.py`: Completely removed all local `web2api` probe logic, socket checks on port 8081, and local proxy fallback attempts.
  - Standardized all AI repo analysis, validation, and description generation to run exclusively through **OpenRouter** (`openai/gpt-5.6-luna` / `OPENROUTER_MODEL`), aligning with remote server environments and GitHub Actions.

## [v0.7.41] - 2026-08-27

### Fixed
- **Custom Releases Collector AI Client & Timeout Resolution**:
  - `collect_custom_releases.py`: Prioritized configured OpenRouter/OpenAI API settings over probing inactive local Web2API ports, eliminating 5-second `httpx.ReadTimeout` delays.
  - `collect_custom_releases.py`: Added explicit Switch homebrew port recognition in LLM prompt and code heuristics (`-nx`, `_nx`, `-switch`, `_switch`), preventing valid game ports with upstream PC descriptions (e.g. `skate3recomp-nx`) from being falsely rejected.
- **Log Noise Suppression**:
  - `core/logger_setup.py` & `collect_custom_releases.py`: Suppressed verbose low-level debug logs from `httpx`, `httpcore`, `openai`, `urllib3`, `asyncio`, and `telebot`, ensuring clean and readable console/file logs when `LOG: true` is active.

## [v0.7.40] - 2026-08-27

### Added
- **Linux/Server Shell Runner for Custom Switch Releases Collector**:
  - `run_custom_collector.sh`: Created an executable Bash runner script for Linux and server environments with automated virtual environment detection (`venv` / `.venv`), Python interpreter discovery (`python3` / `python`), and exit code handling.
  - `config/run_checker.sh.example`: Added `custom` and `custom-releases` commands to the universal runner script, enabling scheduled execution, Gist state sync (download/upload), and multi-checker chaining.
  - `README.md`: Documented server automation and execution instructions for the Custom Switch Repositories Collector.

## [v0.7.39] - 2026-08-26

### Added
- **Deterministic Top-30 Snapshot Diff Engine**:
  - `send_eshop_deals.py`: Completely redesigned showcase rotation to use a pure state-diff algorithm between yesterday's active 30-deal snapshot and today's newly fetched Top-30 valid deals.
  - Automatically identifies games that dropped from Top 30 (or changed price) and deletes their Telegram messages (`to_delete`).
  - Retains existing unchanged games without re-posting (`to_keep`).
  - Publishes only new candidate games entering the Top 30 (`to_add`), guaranteeing exactly 30 active deals in the group at all times.
  - Added comprehensive automated test `test_snapshot_diff_engine` (29/29 tests passed).

## [v0.7.38] - 2026-08-26

### Fixed
- **Atomic Per-Deal State Persistence (Anti-Duplication Guard)**:
  - `send_eshop_deals.py`: `save_active_showcase` and `save_posted_deals` are now called immediately upon every single published deal card.
  - Prevents untracked message IDs if a run is interrupted or timed out mid-execution, eliminating duplicate postings on subsequent cron runs.

## [v0.7.37] - 2026-08-24

### Fixed
- **Guaranteed Expired Deal Purge & Deletion Authorization Fix**:
  - `send_eshop_deals.py`: In Step A, expired or changed deals are now unconditionally removed from active showcase tracking and cooldown history, guaranteeing that failed or non-existing Telegram message deletions cannot prevent slot freeing or cause stale deals to stick in the showcase.
  - Relaxed strict `topic_id` check in `safe_delete_showcase_message` so that `chat_id` matching `-1001790782971` is properly authorized even when `topic_id` is passed as `None` or `0`.
  - Treated Telegram "message to delete not found" and "can't be deleted" as successful deletions to prevent orphaned message tracking.

## [v0.7.36] - 2026-08-23

### Fixed
- **Direct & Visible Showcase Message Purge on `--reset`**:
  - `send_eshop_deals.py`: Rewrote the reset purging loop to directly iterate through all entries across every key in `showcase_data` without relying on group key matching.
  - Added real-time terminal output displaying every deleted old message and every newly published deal `[N/30]`.

## [v0.7.35] - 2026-08-23

### Fixed
- **Combined Candidate Pool to Guarantee 30 Active Showcase Deals**:
  - `send_eshop_deals.py`: Combined the curated popular catalog with the broad Solr discount feed (`fetch_discounted_games`), expanding the candidate pool to 150+ verified live deals.
  - Resolved the limitation where the showcase capped at 20 deals due to fallback logic only executing when the curated list was completely empty.

## [v0.7.34] - 2026-08-23

### Added
- **Manual Releases: EstebanPdN Nintendo 3DS Native Ports Queue**:
  - `data/manual_releases.json`: Added latest Nintendo 3DS native homebrew port releases from developer [EstebanPdN](https://github.com/EstebanPdN):
    - *The Legend of Zelda: The Minish Cap (EstebanPdN)* (`v1.2-E4`, 3DS) — native dual-screen decompilation port with GBA save support and Old/New 3DS optimization profiles.
    - *Mario Kart 64 (EstebanPdN)* (`v1.2-E7`, 3DS) — native N64 decompilation port based on SpaghettiKart with dual-screen features, fast loading, and stable framerate.
    - *The Legend of Zelda: A Link to the Past (EstebanPdN)* (`v3.0-E3`, 3DS) — native dual-screen Zelda3 port with bottom-screen interactive map, WIDE mode, and custom 3D banner.
    - *Papa's Pizzeria (EstebanPdN)* (`v0.13`, 3DS) — native port of Flipline Studios' cooking management game optimized for dual-screen and stylus touch controls.
  - Successfully synchronized updated state with GitHub Gist (`upload` / `download`).

## [v0.7.33] - 2026-08-22

### Added
- **RuTracker Homebrew Genre Detection & Screenshot Suppression**:
  - `parsers/tracker_parser.py`: Added `is_homebrew_genre(genres, description, title)` helper function to detect Homebrew releases across English (`Homebrew`, `#Homebrew`, `home-brew`, `home brew`), Cyrillic variants (`Хоумбрю`, `Хомбрю`, `хоум-брю`, `хоумбру`, `#хоумбрю`, `#хомбрю`), HTML/plaintext genre lines, and bracketed title tags (`[Homebrew]`, `(Хоумбрю)`).
  - `main.py`: Integrated `is_homebrew_genre` in the post processing loop. For Homebrew releases, TitleDB game lookup and screenshot downloads are now automatically bypassed (`local_screenshot_paths = []`), preventing mismatched commercial game screenshots from being downloaded or attached to Telegram posts.
  - `test_tracker_homebrew.py`: Added comprehensive unit test suite validating Homebrew detection across genre lists, description headers, hashtags, and title tags.

## [v0.7.32] - 2026-08-22

### Fixed
- **Clean Telegram Message Deletion on `--reset`**:
  - `send_eshop_deals.py`: `--reset` (and `--refresh`) now actively iterates over all tracked showcase cards and deletes their messages directly from Telegram via `safe_delete_showcase_message` before clearing the database and broadcasting 30 fresh deals.

## [v0.7.31] - 2026-08-22

### Fixed
- **Real-Time Nintendo Price API Ground Truth Validation**:
  - `services/eshop/eshop_service.py`: Integrated batch real-time discount validation (`validate_live_prices`) against official Nintendo Price API (`https://api.ec.nintendo.com/v1/price`).
  - Completely eliminated ghost/expired discounts caused by stale cached fields in Nintendo's Solr search catalog index (such as expired discounts on *Hogwarts Legacy*).

## [v0.7.30] - 2026-08-22

### Added
- **Interactive Showcase Deals Listing (`/showcase` & `/вітрина`)**:
  - `services/eshop/bot_commands.py`: Added interactive command `/showcase` (aliases: `/вітрина`, `/deals_list`, `/list_deals`, `/список`) to display the complete numbered list of active games currently tracked in the showcase database with discounts and prices.
- **CLI Showcase Listing (`python send_eshop_deals.py --list`)**:
  - `send_eshop_deals.py`: Added `--list` (or `list`, `--showcase`) flag to inspect and print all active games tracked in `data/eshop_active_showcase.json` directly from the server terminal.

## [v0.7.29] - 2026-08-20

### Improved
- **Enhanced Manual Releases Queue Quality & Gist Synchronization**:
  - `data/manual_releases.json`:
    - Updated *Plants vs. Zombies Ultimate* (`ChanseyIsTheBest/pvz_ultimate_nx` v1.0.0) with proper title formatting and general technical description covering NativeAOT Android ARM64 wrapper, GLES2 rendering, audio, and controller/touch input.
    - Updated *Killer Bean Unleashed* (`ChanseyIsTheBest/killerbean_nx` v1.0.1) with proper title formatting and timeless description highlighting Unity IL2CPP port features, physics, and Joy-Con/Pro Controller controls.
    - Updated *Sonic Runners Adventure* (`boraeskicioglu/sonic_runners_adventure_nx` v0.1.46) with proper title and general description detailing Gameloft port on switch-mesa/SDL2, save progression, audio, and handheld/docked resolution support.
  - `sync_gist_state.py`:
    - Synchronized updated state to GitHub Gist.
    - Added support for selective file syncing via CLI and automatic fetching of truncated Gist files via `raw_url`.

## [v0.7.28] - 2026-08-20

### Improved
- **Multi-Tier Anti-Duplication & Anti-Repeat Protection**:
  - `send_eshop_deals.py`:
    - Layer 1 (Active Showcase Filter): Prevents posting any game currently active among the 30 showcase cards by normalized title, `fs_id`, and `nsuid`.
    - Layer 2 (14-Day Cooldown Memory): Blocks games posted within the last 14 days (`data/eshop_posted_deals.json`).
    - Layer 3 (Intra-Batch Deduplication): Guarantees candidate batches never select duplicate title variations within the same broadcast run.

## [v0.7.27] - 2026-08-20

### Improved
- **Strict Price Change & Expiration Detection for Showcase Rotation**:
  - `send_eshop_deals.py`:
    - Added automated price change detection: if a posted game's price or discount percentage changes on Nintendo Store, or if the discount expires, the old message is automatically deleted from the group.
    - Added immediate cooldown release upon deal deletion, allowing updated prices to be cleanly republished.
    - Guaranteed constant 30-deal showcase maintenance by automatically querying and broadcasting the exact number of replacement deals.

## [v0.7.26] - 2026-08-19

### Added
- **Reply-to-Delete Message Removal (`/remove` in Reply)**:
  - `services/eshop/bot_commands.py`: Users can now delete any specific bot card instantly by simply replying to it with `/remove` (or `/видалити`, `/del`). The bot deletes the target message, purges it from the showcase database, and deletes the command message.
  - Enhanced title search in `/remove <title>` with fuzzy token matching across all chat showcase partitions.

## [v0.7.25] - 2026-08-19

### Fixed
- **Fixed `IS_TEST_MODE` Import in Interactive `/remove` Command**:
  - `services/eshop/bot_commands.py`: Fixed unbound `IS_TEST_MODE` reference inside `cmd_remove_deals` by importing required dependencies before authorization checks, resolving runtime `NameError: name 'IS_TEST_MODE' is not defined`.

## [v0.7.24] - 2026-08-19

### Fixed
- **Modernized Latin American Regional eShop Store Links**:
  - `services/eshop/formatters.py` & `eshop-prices/src/bot/formatters.py`: Updated regional store link generation for Argentina (`/es-ar/`), Chile (`/es-cl/`), Brazil (`/pt-br/`), Peru (`/es-pe/`), Colombia (`/es-co/`), and Mexico (`/es-mx/`) to direct live endpoints on `nintendo.com`, replacing legacy 404 subdomains.
- **Enhanced Multi-Word Solr Query Parsing**:
  - `services/eshop/eshop_service.py`: Added explicit `q.op=AND` operator for search queries to prevent Solr matching unrelated games on generic words.

## [v0.7.23] - 2026-08-19

### Added
- **Targeted Title-Based Deal Removal (`/remove <title>` & `--remove "<title>"`)**:
  - `send_eshop_deals.py`: Added support for deleting specific games from active showcase by name substring (e.g. `python send_eshop_deals.py --remove "Hogwarts Legacy"`).
  - `services/eshop/bot_commands.py`: Added title parameter support to `/remove <title>` (e.g. `/remove Hogwarts Legacy` or `/видалити Hogwarts Legacy`), purging its showcase message, release cooldown, and caching.

## [v0.7.22] - 2026-08-19

### Fixed
- **Strict Title Similarity Validation in Americas Region Price Lookup**:
  - `services/eshop/region_price_service.py`:
    - Added `_is_title_match()` token-based similarity verification to Algolia US search results to prevent mismatched games (e.g. matching `Hogwarts Legacy` with unrelated titles like `Unstrong Legacy`).
    - Purged stale cache entries to guarantee 100% accurate regional prices across US, Americas, and European Nintendo stores.

## [v0.7.21] - 2026-08-18

### Fixed
- **Global Popularity Rank Filter Integration (`downloads_rank_i`)**:
  - `services/eshop/eshop_service.py`: Added `min_rank` and `max_rank` parameters filtering Nintendo Store's global `downloads_rank_i:[min TO max]` directly in Solr queries.
  - `services/eshop/deal_filter.py`: Ensured all commands with rank bounds (e.g. `/random 3 1-5000 50-300 грн` or `/deals 4 1-100 100-500 cheap`) strictly match the exact global popularity rank numbers displayed on the cards (`🔥 Популярність: #XXXX`) instead of pagination offsets.

## [v0.7.20] - 2026-08-18

### Fixed
- **Optimized Range Querying and Real-Time Currency Conversion in `/deals` and `/random`**:
  - `services/eshop/currency_service.py`: Added universal `convert(amount, from_curr, to_curr)` method.
  - `services/eshop/eshop_service.py`: Added Solr-native `min_price_eur` and `max_price_eur` query filters (`price_discounted_f:[min TO max]`).
  - `services/eshop/deal_filter.py`:
    - Fixed zero-results issue for custom `/deals` commands (e.g. `/deals 4 1-100 100-500 cheap`) by ensuring Solr queries match popularity rank slices before applying custom Python price sorting.
    - Improved `/random` sampling across large rank ranges (e.g. `/random 3 1-5000 50-300 грн`) by selecting random Solr window offsets and properly clamping to the available discounted catalog.
    - Added fallback to zero minimum discount threshold if chat criteria are too strict for specific price/rank slices.

## [v0.7.19] - 2026-08-18

### Fixed
- **Fixed Missing `Any` Import in `deal_filter.py`**:
  - `services/eshop/deal_filter.py`:
    - Added missing `Any, Dict, Tuple` imports from `typing` to resolve `NameError: name 'Any' is not defined` during module initialization in interactive polling mode.

## [v0.7.18] - 2026-08-18

### Changed
- **Bold UAH Price Highlighting in Deal Cards**:
  - `services/eshop/formatters.py` & `eshop-prices/src/bot/formatters.py`:
    - Converted UAH prices are now formatted in bold `<b>~435 грн</b>` across both the base catalog price and all regional price rows (Top 3 and pinned regions) for improved readability and instant visibility.

## [v0.7.17] - 2026-08-18

### Added
- **Random Deal Roulette (`/random`, `/рандом`) & Advanced Deals Filtering & Sorting (`/deals`)**:
  - `services/eshop/bot_commands.py`:
    - Added `/random` (`/рандом`, `/рулетка`, `/випадкова_гра`) command with support for:
      - `[count]`: number of games (1-15).
      - `[rank_range]`: catalog rank slice (e.g. `1000-2000`, `1-500`).
      - `[price_range]`: price range in UAH (e.g. `100-500`, `50-300 грн`).
    - Enhanced `/deals` (`/знижки`) with flexible argument parsing for:
      - Custom rank ranges (e.g. `/deals 4 1-100`).
      - Custom price ranges (e.g. `/deals 5 100-500 грн`).
      - Sorting modes (`cheap`/`дешеві`, `expensive`/`дорогі`, `discount`/`%`, `rating`/`рейтинг`, `new`/`нові`, `popularity`/`популярні`).
  - `services/eshop/deal_filter.py`: Added `get_flexible_deals()` method supporting rank offsets, UAH price conversions, Solr query optimizations, and random sampling.
  - `services/eshop/eshop_service.py`: Added `start` parameter offset to `fetch_discounted_games()`.

## [v0.7.16] - 2026-08-18

### Added
- **Full Support for Cyrillic Command Aliases in Interactive Polling**:
  - `services/eshop/bot_commands.py`:
    - Added universal message filter handling and Cyrillic aliases for interactive bot commands:
      - `/help`, `/start`, `/допомога`, `/старт`, `/хелп`, `/меню`
      - `/deals`, `/знижки`, `/знижка`
      - `/search`, `/пошук`, `/знайти`, `/гра`
      - `/wishlist`, `/вішліст`, `/бажане`
      - `/subscriptions`, `/підписки`, `/налаштування`
      - `/sub`, `/підписатися`, `/підписка`
      - `/unsub`, `/відписатися`, `/відписка`
      - `/remove`, `/видалити`, `/очистити`

## [v0.7.15] - 2026-08-18

### Changed
- **Increased Live Showcase Capacity to 30 Games**:
  - `config/settings.json`: Updated default `max_active_showcase` and `max_deals_per_run` from `20` to `30`.
  - `send_eshop_deals.py`: Default showcase pool size updated to `30` games per rotation cycle.
  - `README.md`: Updated documentation and command examples for 30-game showcase rotation.

## [v0.7.14] - 2026-08-18

### Improved
- **Automatic Cooldown Release on Showcase Removal (`remove`, `/remove`)**:
  - `send_eshop_deals.py` & `services/eshop/bot_commands.py`:
    - When showcase deal cards are removed (e.g. `remove all`, `remove 20`, or `/remove`), their respective cooldown records are automatically purged from `data/eshop_posted_deals.json`.
    - This allows subsequent runs (`--force` or regular cron) to immediately select and re-broadcast the highest-tier top discounts from the top of the catalog without being held back by a 14-day anti-repeat cooldown.

## [v0.7.13] - 2026-08-18

### Added
- **Full Showcase Reset & Fresh Repopulation CLI Flag (`--reset`, `--refresh`, `reset`)**:
  - `send_eshop_deals.py`:
    - Added `--reset` (and `--refresh` / positional `reset` / `refresh`) to completely reset the local showcase state database (`data/eshop_active_showcase.json`) and posted deals history, forcing a full broadcast of 20 fresh top deals into the designated topic (`561344`).

## [v0.7.12] - 2026-08-18

### Added
- **Guaranteed Pinned Regions in Deal Cards (South Africa, Thailand, Poland, Norway)**:
  - `services/eshop/formatters.py` & `eshop-prices/src/bot/formatters.py`:
    - Pinned target regions are now explicitly configured to guarantee:
      - 🇿🇦 **ПАР (South Africa - ZA)**
      - 🇹🇭 **Тайланд (Thailand - TH)**
      - 🇵🇱 **Польща (Poland - PL)**
      - 🇳🇴 **Норвегія (Norway - NO)**
    - If any of these regions is not in the Top 3 cheapest globally, it is guaranteed to be appended in the pinned regional breakdown with direct clickable regional store links and UAH conversions.
  - `services/eshop/region_price_service.py`:
    - Expanded tracked regions to include Asian eShop regions (`TH`, `HK`, `JP`).

## [v0.7.11] - 2026-08-18

### Fixed
- **Permanent Elimination of Numeric Range Scan in Supergroups**:
  - `send_eshop_deals.py`:
    - Completely removed all numeric `range()` loops and blind message probing across supergroups.
    - In Telegram supergroups, `message_id` is global across all topics. Deleting by numeric range causes Telegram API to delete messages from other topics.
    - All showcase deletion operations now strictly operate **only on exact, recorded message IDs** stored when the bot posted to topic `561344` (`data/eshop_active_showcase.json`).

## [v0.7.10] - 2026-08-18

### Fixed
- **Guaranteed Target Topic `561344` Purge & Probing**:
  - `send_eshop_deals.py`:
    - Fixed topic resolution in `remove_showcase_deals` so `target_topic` is always resolved to `561344` (and `chat_id` `-1001790782971`).
    - Implemented targeted probe and backwards deletion strictly inside topic `561344` (from top of thread down to `561345`) to completely purge all remaining untracked or existing messages physically present in the topic.

## [v0.7.09] - 2026-08-18

### Improved
- **Zero-Message Feedback in Showcase Clean-up (`remove`, `/remove`)**:
  - `send_eshop_deals.py` & `services/eshop/bot_commands.py`:
    - When the eShop showcase topic is empty (0 active messages), calling `remove` or `/remove` instantly confirms that the topic is already completely clean and exits gracefully without making redundant requests or modifying files.

## [v0.7.08] - 2026-08-18

### Security
- **Centralized Security Layer (`safe_delete_showcase_message`)**:
  - `send_eshop_deals.py` & `services/eshop/bot_commands.py`:
    - Introduced `safe_delete_showcase_message()` wrapper enforcing a hardcoded security gate: any deletion request outside `chat_id: -1001790782971` and `topic_id: 561344` (https://t.me/kefir_ukr/561344) is immediately blocked with a security log before any Telegram network request is made.
    - Added automated test `test_strict_deletion_guardrail` in `test_eshop_module.py` verifying that unauthorized chat and topic deletion attempts are rejected.

## [v0.7.07] - 2026-08-18

### Fixed
- **Strict Topic Deletion Security Lock (`https://t.me/kefir_ukr/561344`)**:
  - `send_eshop_deals.py` & `services/eshop/bot_commands.py`:
    - Hardcoded strict guardrails ensuring message deletions can **only ever occur** inside the dedicated eShop Deals topic (`561344` in chat `-1001790782971`).
    - Completely disabled raw message ID range scanning across supergroup to prevent touching any messages in other forum topics (e.g. topic `25501` / RuTracker releases).
    - `remove_showcase_deals` and expiration cleanup delete strictly the tracked showcase cards belonging to topic `561344`.

## [v0.7.06] - 2026-08-18

### Fixed
- **Settings Loader Function Reference in `remove_showcase_deals`**:
  - `send_eshop_deals.py`: Fixed `NameError: name 'load_settings' is not defined` by using `load_config(local_settings_path) or load_config(default_settings_path)` properly during topic destination resolution.

## [v0.7.05] - 2026-08-18

### Fixed
- **Deep Topic Message Probing & Exhaustive Purge (`--remove all`, `/remove all`)**:
  - `send_eshop_deals.py` & `services/eshop/bot_commands.py`:
    - Instead of only deleting tracked JSON records, `remove all` / `remove <N>` now performs an active probe into the target topic/thread, probes the current latest message ID, and sequentially scans backwards deleting all remaining messages in the thread (including untracked posts, older runs, and test messages).
    - Rate-limiting protection: Handles 429 Too Many Requests seamlessly with backoff.

## [v0.7.04] - 2026-08-18

### Added
- **Manual Showcase Purge CLI Option & Interactive Command (`--remove`, `/remove`)**:
  - `send_eshop_deals.py`: Added `--remove <COUNT|all>` (and `-r <COUNT|all>` / `remove <COUNT|all>`) CLI parameter to delete the specified number of active showcase deal messages or all 20 messages from Telegram, updating `data/eshop_active_showcase.json` accordingly.
    - `python send_eshop_deals.py --remove 20`
    - `python send_eshop_deals.py --remove all`
  - `services/eshop/bot_commands.py`: Added interactive `/remove [N|all]` and `/remove_deals [N|all]` commands for Telegram topic administrators to purge active showcase messages directly from the chat.

## [v0.7.03] - 2026-08-18

### Improved
- **Exact `fs_id` Discount Verification & Automatic Cleanup**:
  - `services/eshop/eshop_service.py` & `send_eshop_deals.py`: Added `get_game_by_fs_id()` for fast, deterministic discount checking on active showcase items.
  - On every cron cycle, the bot queries the eShop status for all currently posted showcase games. If an active game's discount expires, the bot deletes its message via `bot.delete_message()` and refills the vacated slot with a fresh deal.

## [v0.7.02] - 2026-08-18

### Added
- **Clickable Regional Prices Directing to Official eShop Stores**:
  - `services/eshop/formatters.py` & `eshop-prices/src/bot/formatters.py`: Every regional price (Base Europe, Top 3 Cheapest, Poland, USA, etc.) is now an active hyperlink. Tapping directly on any regional price takes the user straight to that game's official Nintendo eShop page in that specific regional storefront (`nintendo.com/us`, `store.nintendo.com.ar`, `nintendo.com/en-gb`, `nintendo.co.za`, `store.nintendo.cl`, etc.).

## [v0.7.01] - 2026-08-18

### Fixed
- **Dedicated eShop Deals Topic Routing**:
  - `send_eshop_deals.py`: Routed eShop deals broadcasts strictly to the designated target group and topic (`561344`) or user subscribers, preventing the accidental duplication of 20-deal showcases across multiple RuTracker tracker channels (`Kefir_new_games`, etc.).

## [v0.7.00] - 2026-08-18

### Optimized
- **Zero-Redundancy Lazy Deals Enrichment & Showcase-First Workflow**:
  - `send_eshop_deals.py`:
    - **Showcase-First Check**: The cron script now immediately checks the active showcase (`data/eshop_active_showcase.json`). If the showcase is already full (e.g. 20/20 active deals), it terminates instantly without fetching candidates, querying translations, or hitting AI models.
    - **Lazy Enrichment**: When slots become available (e.g. $N$ expired sales deleted), the bot filters candidate deals by title and cooldown history *before* enrichment. AI translations and regional price calculations are executed **only once and only for the exact $N$ games to be posted**.
    - **Eliminated Double-Translations**: Removed redundant pre-enrichment loop that previously translated 40+ games before destination routing.

## [v0.6.99] - 2026-08-18

### Fixed
- **Permanent Regional Prices Reliability & Anti-Throttling Cache**:
  - `services/eshop/region_price_service.py`:
    - **12-Hour Persistent Cache (`data/eshop_region_prices_cache.json`)**: Cached multi-regional price lookups across runs to eliminate unnecessary API traffic and prevent Akamai rate-limiting.
    - **Concurrency Semaphore & Pacing**: Limited concurrent requests (`Semaphore(4)`) with micro-delays to eliminate 403 Forbidden errors when fetching multi-regional prices for batch showcases.
    - **Algolia US Pricing Fallback**: If regional Price API endpoints are unreachable or missing US NSUID, the bot automatically queries Algolia's US store index directly to guarantee that American USD prices and discounts are always resolved.
    - `sync_gist_state.py`: Added `eshop_region_prices_cache.json` to state synchronization.

## [v0.6.98] - 2026-08-18

### Improved
- **Crystal-Clear HD Cover Assets & Redesigned Modern Platform Badge**:
  - `services/eshop/banner_service.py` & `services/eshop/eshop_service.py`:
    - **High-Res CDN Fetching**: Automatically upgrades Nintendo CDN URLs from low-res email banners (500w / 460w / 640w) to crystal-clear 1600w / 1200w master assets, eliminating low-resolution compression artifacts.
    - **2x Supersampling Vector Badge**: Redesigned the platform badge to be sleek, elegant, and modern with anti-aliased rounded pill contours, crisp white Joy-Con controller emblems, and refined typography.
    - **Lossless Color Encoding**: Output JPEG images are now saved at `quality=96`, `subsampling=0` (4:4:4 chroma preservation) with Lanczos upscaling, ensuring completely artifact-free cards on Telegram mobile & desktop.

## [v0.6.97] - 2026-08-18

### Added
- **Live Deals Showcase Rotation (Up to 20 Active Games with Auto-Deletion of Expired Deals)**:
  - `send_eshop_deals.py`: Implemented Showcase Rotation Manager (`data/eshop_active_showcase.json`). The bot maintains an active pool of up to 20 top deals in the target topic (`561344`).
  - On each cron run, it checks all active showcase games: if a sale has ended, the bot automatically deletes that deal card via `bot.delete_message()` and refills the vacant slot with a fresh top-tier discounted game.
  - `config/settings.json`: Added `"max_active_showcase": 20` and `"max_deals_per_run": 20`.
  - `sync_gist_state.py`: Added `eshop_active_showcase.json` to state synchronization.
- **Direct eShop-Prices.com Links on All Deal Cards**:
  - `services/eshop/formatters.py` & `eshop-prices/src/bot/formatters.py`: Every game deal card now includes a direct link to `🌐 eShop-Prices.com` alongside the official `🛒 Nintendo eShop` store link.

## [v0.6.96] - 2026-08-18

### Fixed
- **Clean Async Session Closure in `send_eshop_deals.py`**:
  - Added `await close_clients()` to `finally:` block in `send_eshop_deals.py` to cleanly shut down `aiohttp` client sessions and Telegram bot connectors upon task completion, eliminating asyncio `Unclosed client session` warnings.

## [v0.6.95] - 2026-08-18

### Fixed
- **Missing `GameDeal` Import in `send_eshop_deals.py`**:
  - Fixed `NameError: name 'GameDeal' is not defined` on top-level execution of `send_eshop_deals.py`.

## [v0.6.94] - 2026-08-18

### Added
- **Intelligent Multi-Key Deals Deduplication for Scheduled Cron**:
  - `send_eshop_deals.py`: Implemented robust multi-key deduplication (`fs_id`, `nsuid`, `normalized_title`) to remember previously broadcasted games in `data/eshop_posted_deals.json`.
  - Subsequent scheduled cron runs automatically skip already posted games across their discount duration (configurable `cooldown_days`, default 14 days) and only post fresh, newly discounted titles to prevent duplicate messages in the forum topic.

## [v0.6.93] - 2026-08-18

### Fixed
- **Clean Regular Price Formatting (No False 0% Strikethroughs)**:
  - `services/eshop/formatters.py` & `eshop-prices/src/bot/formatters.py`: Games without an active discount (e.g. from `/search` queries like *Cadence of Hyrule*) now neatly render their regular price (e.g. `💰 🇪🇺 Європа: 22.49 EUR (~1165 грн / $26.06)`) without false strikethroughs (`<s>...</s> ➡️`) or confusing `(-0%)` badges.

## [v0.6.92] - 2026-08-18

### Fixed
- **Robust Telegram Reply & Message Delivery (`allow_sending_without_reply`)**:
  - `services/eshop/bot_commands.py`: Added `safe_reply()` and `safe_send_card()` with `allow_sending_without_reply=True` and multi-tier exception retry handling. Eliminates Telegram `400 Bad Request: message to be replied not found` error when original user commands or messages are deleted/ephemeral during polling.

## [v0.6.91] - 2026-08-18

### Added
- **Granular User & DM Notification Subscriptions**:
  - `services/subscription_service.py`: Implemented `SubscriptionService` for user-level toggleable subscriptions (`deals`, `rutracker`, `digests`) stored in `data/user_subscriptions.json` (synced with Gist).
  - All automated broadcasts are **disabled by default in DMs/private chats** — bot only replies when explicitly requested with commands unless subscriptions are enabled.
  - `services/eshop/bot_commands.py`: Added interactive commands:
    - `/subscriptions`, `/settings`, `/notify` — View current notification status.
    - `/sub <deals | rutracker | digests | all>` — Opt-in to specific automated broadcast categories.
    - `/unsub <deals | rutracker | digests | all>` — Opt-out of automated broadcast categories.
  - `services/telegram_sender.py`: `send_to_telegram()` now automatically broadcasts new RuTracker releases to users subscribed to `rutracker`.
  - `digest/runner.py`: `collect_target_groups()` now automatically delivers daily digests to users subscribed to `digests`.
  - `send_eshop_deals.py`: Automated deals broadcasts now deliver to users subscribed to `deals`.

## [v0.6.90] - 2026-08-18

### Added
- **Interactive Wishlist & Automated Discount Alerts**:
  - `services/eshop/wishlist_service.py`: Implemented full wishlist tracking engine (`WishlistService`) with persistent JSON storage in `data/eshop_wishlist.json` (synced via Gist).
  - `services/eshop/bot_commands.py`: Added interactive commands:
    - `/wishlist` / `/wishlist list` — View tracked games with live discount percentage and currency conversions.
    - `/wishlist add <title>` — Search and add games to personal/chat wishlist.
    - `/wishlist remove <title>` — Remove games from wishlist.
    - `/wishlist clear` — Clear all items.
    - Added `/help`, `/start`, and `/eshop_help` descriptions.
  - `send_eshop_deals.py`: Automated cron check scans all wishlists and sends direct alert notifications whenever a wishlisted game gets discounted.
  - `README.md`: Documented all interactive commands and wishlist features.

## [v0.6.89] - 2026-08-18

### Changed
- **Dedicated eShop Deals Topic Routing (Topic 561344)**:
  - `config/settings.json`: Configured `topic_id: "561344"` in `ESHOP_DEALS` settings.
  - `send_eshop_deals.py`: Automated cron broadcasts for Nintendo eShop deals now strictly target forum thread/topic ID `561344`.

## [v0.6.88] - 2026-08-18

### Changed
- **Direct Reply & Topic/Thread Context Routing**:
  - `services/eshop/bot_commands.py`: All interactive deals responses (`/deals`, `/search`, `/deals_settings`, etc.) now automatically attach as direct replies (`reply_to_message_id`) and route to the specific forum thread/topic (`message_thread_id`) where the command was invoked.
  - Subscriptions now also store and respect topic IDs for automated thread delivery.

## [v0.6.87] - 2026-08-18

### Changed
- **Unified Multi-Key Translation Caching**:
  - `services/translation.py`: Added `translate_eshop_synopsis()` with multi-key persistent disk caching (by normalized title, fs_id, and SHA-256 content hash).
  - Added explicit log output `⚡ [CACHE HIT]` / `🌐 [CACHE MISS]` for every translation request to make caching transparent and verifiable.
  - `services/eshop/deal_filter.py`: Routed eShop description translations through the unified translation cache in `data/translations_cache.json`.

## [v0.6.86] - 2026-08-18

### Changed
- **Explicit Base Region Labeling**:
  - `services/eshop/formatters.py`: Explicitly labeled the top base price line as **🇪🇺 Європа / Europe** (e.g. `💰 🇪🇺 Європа: 19.49 EUR ➡️ 4.87 EUR (-75%) (~252 грн / $5.64)`) to make the base catalog region clear alongside the country comparisons.

## [v0.6.85] - 2026-08-18

### Changed
- **Real-Time Sequential Streaming of Deals**:
  - `services/eshop/deal_filter.py`: Added `get_candidate_deals()` for fast preliminary ranking of top popular discounted games.
  - `services/eshop/bot_commands.py`: Replaced batch-waiting with real-time sequential delivery. As soon as a single deal is fetched, translated, badged, and ready (~1.5s), it is sent to the chat immediately, followed by the next games one-by-one.

## [v0.6.84] - 2026-08-18

### Changed
- **Popular Hits & AAA Deals Algorithm (Zero Shovelware)**:
  - `services/eshop/popular_catalog.py`: Added curated catalog of 200+ top popular AAA franchises and critically acclaimed indie masterpieces on Nintendo Switch (Persona, Wolfenstein, Witcher, DOOM, Dark Souls, Monster Hunter, Resident Evil, Batman, Hogwarts Legacy, Mortal Kombat, Sonic, Celeste, Dead Cells, Disco Elysium, etc.) plus major reputable publishers (SEGA, Capcom, Ubisoft, WB Games, Bethesda, Square Enix, Devolver, etc.).
  - `services/eshop/eshop_service.py`: Added `fetch_popular_discounted_games()` to query discounts directly against genuine popular games, eliminating 100% of $0.99 shovelware and unrated clutter.
  - `services/eshop/deal_filter.py`: Routed `/deals` and scheduled deal broadcasts through the popular catalog engine.

## [v0.6.83] - 2026-08-18

### Added
- **Automated Platform Badges on Game Covers**:
  - `services/eshop/banner_service.py`: Automated dynamic overlay of platform badges on game cover images using Pillow. Renders sleek pill badges with dual Joy-Con icons and responsive typography:
    - **Nintendo Switch (1)**: Classic Nintendo Red badge (`Nintendo Switch`).
    - **Nintendo Switch 2 Exclusive**: Crimson & Gold border badge (`Nintendo Switch 2 • EXCLUSIVE`).
    - **Nintendo Switch 1 & 2**: Red & White dual badge (`Nintendo Switch 1 & 2`).
  - `send_eshop_deals.py` & `services/eshop/bot_commands.py`: Integrated badged image generation into automatic broadcasts and interactive `/deals` & `/search` commands.
  - `requirements.txt`: Added `Pillow>=10.0`.

## [v0.6.82] - 2026-08-18

### Changed
- **Untranslated Genre Hashtags**:
  - `services/eshop/formatters.py`: Kept game genres untranslated in clean English hashtag format (e.g. `🏷 #Lifestyle #Other #Puzzle`, `🏷 #Action #Adventure #RPG`).

## [v0.6.81] - 2026-08-18

### Added
- **Global Persistent Translation Caching**:
  - `services/translation.py`: Implemented SHA-256 text-hash caching (`data/translations_cache.json`) for all tracker post translations and short descriptions. Avoids re-translating unchanged posts across bot restarts and cron runs.
  - `services/eshop/deal_filter.py`: Ensured eShop descriptions are cached by game ID in `data/eshop_descriptions.json`.
  - `sync_gist_state.py`: Added `translations_cache.json` and `hb_descriptions.json` to state synchronization.

## [v0.6.80] - 2026-08-18

### Fixed
- **Cross-Region Price Retrieval (USA & Americas)**:
  - `services/eshop/region_price_service.py`: Integrated automated Nintendo of America Algolia search resolution by game title. This resolves American NSUIDs so that **USA 🇺🇸**, **Canada 🇨🇦**, **Mexico 🇲🇽**, and **Brazil 🇧🇷** prices are reliably fetched alongside European/PAL regional prices.
  - `services/eshop/deal_filter.py`: Passed game titles to regional price resolver to enable dual-region indexing.

## [v0.6.79] - 2026-08-18

### Added
- **Permanent Key Regions Display (Poland, USA, Thailand, Turkey)**:
  - `services/eshop/formatters.py`: Guaranteed display of **Poland 🇵🇱**, **USA 🇺🇸**, **Thailand 🇹🇭**, and **Turkey 🇹🇷** alongside the **Top 3 Cheapest Regions (🥇🥈🥉)** worldwide for every game.
  - `services/eshop/region_price_service.py`: Added Thailand (`TH`) and Turkey (`TR`) to active tracked query regions.
  - `services/eshop/currency_service.py`: Added fallback rates for Thai Baht (`THB`) and Turkish Lira (`TRY`).
  - `services/eshop/models.py`: Added 🇹🇭 and 🇹🇷 flag mappings.

## [v0.6.78] - 2026-08-18

### Added
- **Switch 1 & Switch 2 Platform Detection**:
  - `services/eshop/models.py`: Added `system_names`, `platform_label`, and `is_switch_2_exclusive` property to detect Nintendo Switch 1 vs Switch 2 vs Switch 1 & 2 games.
  - `services/eshop/eshop_service.py`: Extracted `system_names_txt` from Nintendo Solr catalog responses.
  - `services/eshop/formatters.py`: Added explicit platform badge line (e.g. `🕹 Платформа: Nintendo Switch` or `🕹 Платформа: 🌟 Nintendo Switch 2 (Ексклюзив)`).
- **Configurable Cron & Interval Broadcaster**:
  - `send_eshop_deals.py`: Added support for configurable `interval_hours` (e.g. 2 hours), `--force` CLI parameter, and execution state tracking in `data/last_eshop_deals_run.json`.

## [v0.6.77] - 2026-08-18

### Added
- **Full Ukrainian Localization for eShop Deals**:
  - `services/eshop/deal_filter.py`: Automated translation of game descriptions / synopses into Ukrainian using OpenRouter (`openai/gpt-5.6-luna` / `deepseek/deepseek-v4-flash-0731`) with persistent local caching in `data/eshop_descriptions.json`.
  - `services/eshop/formatters.py`: Localized genre names (e.g. `Lifestyle` $\rightarrow$ `Лайфстайл`, `Puzzle` $\rightarrow$ `Головоломка`, `Action` $\rightarrow$ `Екшен`).
  - `services/eshop/formatters.py`: Localized regional country names in comparison lines (e.g. `New Zealand` $\rightarrow$ `Нова Зеландія`, `Norway` $\rightarrow$ `Норвегія`, `Poland` $\rightarrow$ `Польща`, `USA` $\rightarrow$ `США`).
  - `sync_gist_state.py`: Added `eshop_descriptions.json` and `eshop_subscriptions.json` to state synchronization.

## [v0.6.76] - 2026-08-18

### Fixed
- **eShop Formatter Import**: Restored missing `GameDeal` import in `services/eshop/formatters.py` to fix `NameError: name 'GameDeal' is not defined` during bot startup.

## [v0.6.75] - 2026-08-18

### Added
- **OpenRouter & Multi-LLM Routing**:
  - `core/settings_loader.py`: Added first-class support for `OPENROUTER_API_KEY` and OpenRouter endpoint (`https://openrouter.ai/api/v1`) with custom headers.
  - `services/gpt.py`: Configured primary translation and AI engine to use **`openai/gpt-5.6-luna`** ($0.10/M) with automatic fallback to **`deepseek/deepseek-v4-flash-0731`** ($0.14/M) and `google/gemini-3.5-flash-lite`.
  - `services/translation.py`: Routed tracker post translation and short description summarization through OpenRouter.
  - `services/ai_validator.py`: Routed YouTube trailer relevance checking and description compression through OpenRouter.
  - `collect_homebrew_updates.py` & `collect_custom_releases.py`: Integrated with OpenRouter client and Luna/DeepSeek model hierarchy.
  - `.github/workflows/bot_runner.yml`: Added `OPENROUTER_API_KEY` secret support.

## [v0.6.74] - 2026-08-18

### Added
- **Base Price Line UAH Conversion**:
  - `services/eshop/formatters.py`: Updated the top base price line (e.g. `💰 6.99 EUR ➡️ 1.39 EUR (-80%)`) to also display the UAH and USD equivalents: `💰 6.99 EUR ➡️ 1.39 EUR (-80%) (~62 грн / $1.51)`.
  - `services/eshop/formatters.py`: Filtered out unranked popularity placeholder values (`#999999`) to show clean unrated status instead.
  - `services/eshop/bot_commands.py` & `send_eshop_deals.py`: Connected `currency_service` instance directly to deal formatting.

## [v0.6.73] - 2026-08-18

### Added
- **UAH (Hryvnia) Conversion**:
  - `services/eshop/currency_service.py`: Added automatic conversion to Ukrainian Hryvnia (`convert_to_uah`) based on live exchange rates from `open.er-api.com`.
  - `services/eshop/models.py`: Added `converted_uah` attribute to `RegionalPrice`.
  - `services/eshop/formatters.py`: Updated deal card formatting to display local prices with both UAH (e.g. `~80 грн`) and USD (e.g. `$1.94`) approximations (e.g. `🥇 🇳🇿 New Zealand: 3.29 NZD (-85%) (~80 грн / $1.94)`).
  - `test_eshop_module.py`: Added tests for UAH conversion and message formatting.

## [v0.6.72] - 2026-08-17

### Added
- **Nintendo eShop Deals Module (`services/eshop`)**:
  - `services/eshop/eshop_service.py`: Direct client for official Nintendo Store Catalog Search API without Cloudflare barriers.
  - `services/eshop/currency_service.py`: Real-time FX exchange rates with fallback cache (`open.er-api.com`).
  - `services/eshop/region_price_service.py`: Multi-regional price query engine across 12+ countries.
  - `services/eshop/rating_service.py`: RAWG & Metacritic score enrichment engine.
  - `services/eshop/deal_filter.py`: Quality evaluation algorithm (`deal_score`, discount %, Metacritic >= 70).
  - `services/eshop/formatters.py`: Telegram message formatter with 🥇🥈🥉 Top 3 cheapest regions, Poland 🇵🇱 (PLN), and USA 🇺🇸 (USD).
- **eShop Deals Sender Script (`send_eshop_deals.py`)**: Standalone and scheduled broadcaster that sends top discounted Switch games to configured channels/groups (`DIGEST_CHANNEL` / `GROUPS` / `TEST_GROUPS`).
- **Gist State Sync**: Added `eshop_posted_deals.json` and `last_eshop_deals_run.json` to `sync_gist_state.py`.
- **Configuration**: Added `ESHOP_DEALS` settings block in `config/settings.json`.
- **Tests**: Added `test_eshop_module.py` and `pytest.ini` with 10 passing parallel tests.

## [v0.6.71] - 2026-08-17

### Added
- **Manual Releases Addition**: Added 5 new homebrew and decompilation releases to `data/manual_releases.json` with detailed, game-specific Ukrainian descriptions:
  - `Lighthouse (Banjo-Kazooie) (HarbourMasters)` (`1.1.0`, PC) from [HarbourMasters/Lighthouse](https://github.com/HarbourMasters/Lighthouse)
  - `Silent Hill (DerilDX)` (`1.1.0`, Switch) from [DerilDX/silent-hill-decomp-nx](https://github.com/DerilDX/silent-hill-decomp-nx)
  - `GTA: Liberty City Stories (StevensND)` (`v1.0.3`, Switch) from [StevensND/gtalcs_nx](https://github.com/StevensND/gtalcs_nx)
  - `Subway Surfers (StevensND)` (`1.0.2`, Switch) from [StevensND/subwaysurfers_nx](https://github.com/StevensND/subwaysurfers_nx)
  - `Zombotron Re-Boot (StevensND)` (`v1.0.2`, Switch) from [StevensND/zombotron_nx](https://github.com/StevensND/zombotron_nx)
- **State Synchronization**: Downloaded current state from Gist and uploaded the updated `manual_releases.json` to GitHub Gist.

## [v0.6.70] - 2026-08-16

### Changed
- **Manual Releases Descriptions Translation**: Reviewed and translated all English descriptions for queued Switch homebrew releases in `data/manual_releases.json` into Ukrainian (`G-Diffuser`, `lsfg`, `porpoise`, `dekopon`, `uam`, `dynarmic`).
- **State Synchronization**: Uploaded updated `manual_releases.json` and state files to GitHub Gist.

## [v0.6.69] - 2026-08-16

### Added
- **Custom Releases Collector (`PalindromicBreadLoaf`)**: Added Nintendo Switch homebrew developer `PalindromicBreadLoaf` to `TARGET_USERS` in `collect_custom_releases.py`.
- **New Switch Homebrew Releases**: Automatically discovered and queued 9 new Nintendo Switch homebrew releases from `PalindromicBreadLoaf` (including `G-Diffuser`, `lsfg`, `porpoise`, `dekopon`, `fzerox`, `uam`, `libultraship`, `nxvk`, `dynarmic`) and 1 new release from `ChanseyIsTheBest` (`baldi_nx`) to `data/manual_releases.json` with `"processed": false`.
- **State Synchronization**: Updated `data/custom_releases_state.json` and synchronized state with GitHub Gist.
- **Documentation & Scripts**: Updated `README.md`, `GEMINI.md`, and `run_custom_collector.bat` to include `PalindromicBreadLoaf`.

## [v0.6.68] - 2026-08-14

### Added
- **Manual Release Addition (`The Legend of Zelda: The Minish Cap`)**: Added Nintendo 3DS native port release `The Legend of Zelda: The Minish Cap (EstebanPdN)` (`1.1`, 3DS) from [EstebanPdN/zelda-tmc-3ds](https://github.com/EstebanPdN/zelda-tmc-3ds) to `data/manual_releases.json` with `"processed": false` for upcoming homebrew digest publication.
- **State Synchronization**: Downloaded the latest state and uploaded the updated state to GitHub Gist.

## [v0.6.67] - 2026-08-13

### Added
- **Manual Release Addition (`Docklight`)**: Added Nintendo Switch native Banjo-Kazooie decompilation port release `Docklight (Banjo-Kazooie) (PalindromicBreadLoaf)` (`1.0.3`, Switch) from [PalindromicBreadLoaf/Docklight](https://github.com/PalindromicBreadLoaf/Docklight) to `data/manual_releases.json` with `"processed": false` for upcoming homebrew digest publication.
- **State Synchronization**: Downloaded the latest state and uploaded the updated state to GitHub Gist.

## [v0.6.66] - 2026-08-13

### Added
- **VitaForge & VitaDBtoo Integration (Phase 1d)**: Migrated PS Vita and PSP homebrew update tracking from the defunct Vita Homebrew Browser / VitaDB backend (`rinnegatamante.eu`) to the community-maintained **VitaDBtoo** catalog and **VitaForge** database endpoints (`DrDecki/VitaDBtoo-db`).
- **PSP Homebrew Support**: Added `psp_apps.json` endpoint to Phase 1d, expanding homebrew update monitoring to PSP applications in addition to PS Vita homebrews, plugins, and PC tools.
- **GET Request Protocol & Seamless State Compatibility**: Updated `collect_vitadb_updates()` to fetch static catalog JSONs using HTTP `GET` requests while maintaining 100% ID backwards compatibility with existing entries in `data/vitadb_state.json`.
- **Documentation**: Updated `README.md` and `GEMINI.md` to reflect the new VitaForge / VitaDBtoo data source architecture.

## [v0.6.65] - 2026-08-13

### Added
- **Custom Releases Collector (`boraeskicioglu`)**: Integrated Nintendo Switch port developer `boraeskicioglu` into `TARGET_USERS` in `collect_custom_releases.py`.
- **New Manual Releases**: Automatically collected and queued 3 new Nintendo Switch port releases (`Golden Balloon (boraeskicioglu)` v1.2.1-nx, `Sonic the Hedgehog 4: Episode II (boraeskicioglu)` v0.2, and `How Many Dudes? (boraeskicioglu)` v1.0.0) to `data/manual_releases.json` with `"processed": false`.
- **State Synchronization**: Updated `data/custom_releases_state.json` and synchronized state with GitHub Gist.
- **Documentation & Scripts**: Updated `README.md`, `GEMINI.md`, and `run_custom_collector.bat` to include `boraeskicioglu`.

## [v0.6.64] - 2026-08-11

### Added
- **Manual Release Addition (`Gen1Recomp`)**: Added Nintendo Switch native recreation release `Gen1Recomp (Pokémon Red/Blue/Yellow) (bryanthaboi)` (`0.1.77`, Switch) from [bryanthaboi/gen1recomp](https://github.com/bryanthaboi/gen1recomp) to `data/manual_releases.json` with `"processed": false` for upcoming homebrew digest publication.
- **State Synchronization**: Synchronized and uploaded updated bot state including manual releases to GitHub Gist.

## [v0.6.63] - 2026-08-08

### Fixed
- **GitHub API 401 Unauthorized Fallback**: Implemented automatic unauthenticated retries across `collect_custom_releases.py` (`fetch_user_repos`, `fetch_latest_release`), `collect_homebrew_updates.py` (`github_request`), and `sync_gist_state.py` (`upload_state` pre-merge Gist fetch). Public GitHub endpoints now seamlessly fallback to unauthenticated requests if an invalid or expired token is provided in `local_settings.json`.
- **Subprocess Encoding Safety (`UnicodeDecodeError`)**: Updated `run_gist_sync` in `collect_custom_releases.py` to set `PYTHONIOENCODING="utf-8"` and `errors="replace"` on `subprocess.run`, preventing crashes when reading non-UTF-8 console characters on Windows.

## [v0.6.62] - 2026-08-05

### Added
- **Manual Release Addition**: Downloaded current Gist state and added Ukrainian GBA localization release `Golden Sun: The Lost Age (Black Dragon Studio)` (v1.0, GBA) by author `turbodiesel` to `data/manual_releases.json` with `"processed": false` for digest announcement.

### Fixed
- **Gist Download 401 Fallback**: Updated `sync_gist_state.py` with `User-Agent` headers and automatic unauthenticated download fallback when receiving HTTP 401 Bad Credentials for public Gists. Added `GIST_ID` to `config/local_settings.json`.

## [v0.6.61] - 2026-07-28

### Fixed
- **FlareSolverr Cookie Payload & Mirror Fallback**: Fixed FlareSolverr 500 error caused by sending outdated/invalid `bb_session` cookies in FlareSolverr payload. Added fallback to alternative mirror `rutracker.net` if `rutracker.org` FlareSolverr request times out.

## [v0.6.60] - 2026-07-28

### Added
- **Cloudflare Challenge Bypass & FlareSolverr Fallback**: Added automatic Cloudflare JavaScript Challenge bypass integration in `parsers/tracker_parser.py`. When `curl_cffi` receives HTTP 403 or encounters Cloudflare's *"Just a moment..."* challenge page, requests automatically fall back to a local FlareSolverr instance (`FLARESOLVERR_URL`, default `"http://localhost:8191/v1"`).
- **Cookie Caching**: FlareSolverr response cookies (including `cf_clearance`) are dynamically cached in `RUTRACKER_COOKIES` in memory to speed up subsequent topic page fetches.
- **Config & Documentation**: Configured `FLARESOLVERR_URL` in `config/settings.json` and `core/settings_loader.py`, and updated `README.md` with Docker installation and configuration instructions.

## [v0.6.59] - 2026-07-26

### Added
- **Custom Releases Collector Enhancement & State Tracking**: Added author `delsonazevedo` to `TARGET_USERS` in `collect_custom_releases.py`. Implemented state persistence via `data/custom_releases_state.json` (tracked in `sync_gist_state.py`) to record `last_run` timestamp and per-author tracking history.
- **Dynamic Cutoff & Switch Homebrew AI Verification**: New authors are evaluated for releases over the last 3 weeks (21 days), while existing authors check all releases published since `last_run`. Added LLM verification to filter and verify that collected repositories are homebrew games, ports, or applications for Nintendo Switch. Updated `run_custom_collector.bat`.

## [v0.6.58] - 2026-07-26

### Added
- **Manual Release Additions**: Downloaded latest state from Gist and added 4 new manual homebrew releases (`NX-torrent-player` v0.1.1 by `shodowlo`, `PipenSX` v1.1.1 by `i3sey`, `TorrentShopNX` v2.1 by `Langegen`, and fan game port `Zelda Oni Link Begins` v1.1 by `worthis`) to `manual_releases.json` with `"processed": false` for upcoming digest announcements. Force-uploaded updated state to GitHub Gist (`python sync_gist_state.py upload -f`).

## [v0.6.57] - 2026-07-25

### Added
- **SwitchPorts Collector Integration (Phase 1e)**: Added multi-source homebrew collector phase for parsing Nintendo Switch port tables from [ChanseyIsTheBest/SwitchPorts](https://github.com/ChanseyIsTheBest/SwitchPorts) (`README.md`).
- **Collision Resolution Engine**: Implemented cross-checks against pending (`processed: false`) and processed (`processed: true`) entries in `manual_releases.json`, as well as GitHub Phase 2 `list_hb.json` slugs, preventing duplicate announcements or premature update notifications.
- **State Management & Caching**: Added `data/switchports_state.json` to persist version/update states, along with automated Ukrainian description generation via repo READMEs and GPT translation.

## [v0.6.56] - 2026-07-25

### Added
- **Manual Release Addition**: Added homebrew release `ys1x_nx` v0.1 (Port of Ys Chronicles 1 / Ys I: Ancient Ys Vanished for Nintendo Switch by `DI4VOLO-dev`) to `manual_releases.json` with `"processed": false` and force-uploaded updated state to GitHub Gist.

## [v0.6.55] - 2026-07-23

### Added
- **Manual Release Addition**: Added homebrew release `green-nx` v1.0.5 (Xbox Cloud Gaming client for Nintendo Switch by `rmrf404`) to `manual_releases.json` and force-uploaded updated state to GitHub Gist.

## [v0.6.54] - 2026-07-23

### Fixed
- **Gist State Upload Local Edits & Deletions Preservation**: Fixed merge logic in `sync_gist_state.py` for `manual_releases.json`. Previously, `merge_json_files` iterated over server Gist content and re-added items deleted locally. Updated merge logic to base merged list on `local_data` to preserve local deletions and edits. Added `--force` (`-f`) flag to `sync_gist_state.py upload` to allow direct forced overwrite of Gist state with local files.

## [v0.6.53] - 2026-07-23

### Fixed
- **Conditional Gist Upload Optimization**: Restored conditional `run_gist_sync("upload")` inside `if total_added_count > 0:` in `collect_custom_releases.py`. Since the script starts with `run_gist_sync("download")`, performing an upload when no new releases were generated is unnecessary and avoids superfluous Gist API calls.

## [v0.6.52] - 2026-07-23

### Fixed
- **Unconditional Gist Upload in Custom Collector**: Modified `collect_custom_releases.py` to always run `sync_gist_state.py upload` at the end of execution regardless of whether new releases were found. Ensures any manual user modifications to `manual_releases.json` or other state files are consistently synced to Gist.

## [v0.6.51] - 2026-07-23

### Changed
- **All Releases Starting From Yesterday**: Simplified `collect_custom_releases.py` to collect any new release published by target authors (`NaGaa95`, `ChanseyIsTheBest`) starting from yesterday (last 48 hours). Removed complex AI category filtering to guarantee every new release from the target authors is captured, using Gemini 3.5 Flash thinking to generate clean titles and Ukrainian descriptions.

## [v0.6.50] - 2026-07-23

### Fixed
- **Strict Game & Recency Filtering in Custom Collector**: Updated `collect_custom_releases.py` to filter out non-game repositories (kernels, DTBs, firmwares, drivers, hekate/atmosphere patches, sysmodules, tools). Added release age limit (`MAX_RELEASE_AGE_DAYS = 3`) to ensure only fresh releases published within the last 3 days are collected. Cleaned up non-game test entries from `manual_releases.json` and synchronized state with Gist.

## [v0.6.49] - 2026-07-23

### Changed
- **Gemini Web2API Model Integration**: Updated `collect_custom_releases.py` to prioritize `http://localhost:8081/v1` with `gemini-3.5-flash-thinking` model for repo analysis and translation. Fallbacks gracefully to OpenAI API and keyword extraction if local proxy is offline.

## [v0.6.48] - 2026-07-23

### Fixed
- **Custom Collector API Fallback**: Refactored OpenAI/Gemini client initialization in `collect_custom_releases.py`. Added proper loading of settings from `core.settings_loader` (supporting `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and custom models). Configured `max_retries=0` and timeouts to ensure that if local/remote LLM endpoint is unreachable, the collector immediately falls back to keyword-based extraction without hanging or crashing with connection retries.

## [v0.6.47] - 2026-07-22

### Fixed
- **Homebrew Collector Update Tracking for Manual Releases**: Updated `load_homebrew_list` in `collect_homebrew_updates.py` to automatically include all processed homebrew entries from `manual_releases.json` (`processed: true`) into the update checking pipeline. Previously, processed manual releases were never checked for subsequent GitHub/GitLab updates. Now, when an existing manual release app receives a new release/tag on GitHub, the collector detects the update, sets `is_new: false` (marking it as an update, not a new release), posts the update note, and updates both `hb_state.json` and `manual_releases.json`.

## [v0.6.46] - 2026-07-22

### Added
- **Multi-Author Repository Collector**: Refactored `collect_nagaa_releases.py` into `collect_custom_releases.py` and renamed batch script to `run_custom_collector.bat`. Added support for tracking multiple GitHub authors (`NaGaa95`, `ChanseyIsTheBest`).
- **Manual Releases**: Automatically collected 5 new Switch ports by `ChanseyIsTheBest` (`Colorsheep`, `Angry Birds Classic`, `Burger Shop`, `Burger Shop 2`, `Bloons TD 5`) into `manual_releases.json` and synchronized state with Gist.

## [v0.6.45] - 2026-07-22

### Added
- **Manual Releases**: Added 3 new homebrew ports by `ChanseyIsTheBest` to the manual releases registry:
  - `Zookeeper DX NX` (release2) — ZOOKEEPER DX port for Nintendo Switch.
  - `Bad Piggies NX` (release2) — Bad Piggies port for Nintendo Switch.
  - `PvZ Fusion EN NX` (1.0.0) — English Plants vs Zombies Fusion 3.61 port for Nintendo Switch.
- **Gist State Synchronization**: Synchronized latest database state from Gist and uploaded updated `manual_releases.json`.

## [v0.6.44] - 2026-07-18

### Added
- **Manual Release**: Added native Nintendo Switch homebrew port of `th06-switch` (Touhou 6: Embodiment of Scarlet Devil) by Swiizyu to the manual releases list.

## [v0.6.43] - 2026-07-17

### Fixed
- **Manual Releases processed field**: Fixed an issue where new manual releases generated by `collect_nagaa_releases.py` were missing the `"processed"` key. Added `"processed": false` to the dictionary of newly generated releases.
- **Database patch**: Ran a script to add `"processed": false` to all existing entries in `manual_releases.json` that lacked this field, and successfully synchronized this corrected state to Gist.

## [v0.6.42] - 2026-07-15

### Fixed
- **Gist Sync for Non-JSON Files**: Fixed a bug in `sync_gist_state.py` upload logic where non-JSON files (specifically `last_entry.txt`) were being overwritten by the Gist (server) version instead of using the updated local version. This caused `last_entry.txt` to get stuck on an outdated link, leading the bot to process the entire feed as new and re-post previously sent game updates.

## [v0.6.41] - 2026-07-15

### Added
- **NaGaa95 Repository Collector**: Added `collect_nagaa_releases.py` and `run_nagaa_collector.bat`. This script automatically monitors user `NaGaa95`'s repositories, checks if they are Nintendo Switch-related using your local Gemini API (`http://localhost:8081/v1`), translates and generates descriptions in Ukrainian, and adds them to `manual_releases.json` with safe Gist synchronization.

## [v0.6.40] - 2026-07-15

### Fixed
- **Documentation**: Finalized and checked off checklist tasks for manual release split implementation.

## [v0.6.39] - 2026-07-15

### Fixed
- **Manual Releases Separation**: Modified `process_manual_releases` to support filtering by type (`game` or `homebrew`). Updated `send_daily_digest.py` and `send_homebrew_digest.py` to only process manual releases of their respective types. This prevents the two digests from blocking each other and ensures that up to 5 releases of each type are correctly processed per run.

## [v0.6.38] - 2026-07-15

### Fixed
- **Documentation**: Finalized and marked off development tasks in `task.md`.

## [v0.6.37] - 2026-07-15

### Added
- **Safe Gist Sync Merging**: Updated `sync_gist_state.py` upload logic. Before updating the Gist, it now downloads the current Gist data and performs a field-level and entry-level merge of JSON state files (like `manual_releases.json`, `posted_links.json`, `daily_digest_data.json`, `hb_state.json`) rather than blindly overwriting. This prevents local upload commands from erasing changes made on the production server or by direct Gist edits.

## [v0.6.36] - 2026-07-15

### Fixed
- **HTML Description Truncation**: Replaced the character-slice HTML cleaning logic in `main.py` with a robust regex pattern (`r'<[^>]*$'`) that cleans any partial/incomplete HTML tags (e.g. `<a`, `</`, or `<`) at the very end of truncated update descriptions. It also correctly closes any open `<a>` tags by appending `</a>` if they remain unclosed after truncation. This prevents raw `<` characters from breaking the Telegram HTML parser and resolves the daily digest `Unsupported start tag ""` API errors.

## [v0.6.35] - 2026-07-14

### Added
- **Manual Releases Pending Count**: Updated the stats block format in both Daily and Homebrew digests to display the number of pending (unprocessed) manual releases in the queue (e.g., `Ручні релізи: додано 0 (в черзі: 12)`). This helps to easily monitor the state of the queue directly from Telegram.
- **Automated Gist Sync in run_checker**: Added automatic Gist state download (`python sync_gist_state.py download`) before running commands and state upload (`python sync_gist_state.py upload`) after commands inside `config/run_checker.sh.example`. This ensures that the local state on production servers is always in sync with GitHub Gist, preventing state mismatch and resolving the issue where manual releases were not processed on the remote server.

## [v0.6.34] - 2026-07-13

### Added
- **Manual Releases**: Added 7 new Switch ports by `delsonazevedo` to the manual releases queue (`Zelda: Link's Awakening DX HD`, `Celeste 64`, `BattleShip`, `Starship`, `Castlevania: ReVamped - Open Source Edition`, `Crazy Taxi NX`, and `OpenBOR`).
- **Author Tagging**: Updated names of existing Zelda and Castlevania manual releases in the registry to include their author names (e.g., `ZeldaMC`, `Black Dragon Studio`, `NaGaa95`, `HayatoG`, `delsonazevedo`) for better identification of duplicate/different versions.

## [v0.6.33] - 2026-07-09

### Added
- **Manual Release**: Added `Laytonbmr NX (Layton Brothers: Mystery Room)` and `Vln NX (Very Little Nightmares)` to the manual releases queue.

### Fixed
- **Dummy GitHub Token Filtering**: Improved token loading logic in `scratch/fetch_new_releases.py` to filter out invalid environment-level dummy tokens (e.g., `github_pat_antigravitydummytoken`) and local placeholder tokens, enabling successful fallback to public unauthenticated GitHub API requests.

## [v0.6.32] - 2026-07-08

### Fixed
- **HTML Sanitization for Telegram**: Updated `fix_html_for_telegram` in `utils/telegram_utils.py` to escape any HTML tags that are not allowed by Telegram (such as `<input>`, `<textarea>`, `<canvas>`), rather than passing them through as-is. Also added conversion of `<br>` tags to actual newlines `\n`.
- **Digest HTML Safety**: Integrated `fix_html_for_telegram` into `BaseDigest.send_digest` in `digest/base.py` to sanitize all digest messages and split parts before sending them, preventing Telegram API from rejecting messages with `Bad Request: can't parse entities` error due to raw tags in release names or update notes.

## [v0.6.31] - 2026-07-08

### Fixed
- **Homebrew Collector UnboundLocalError**: Removed redundant local `import os` inside the `main()` function of `collect_homebrew_updates.py` to prevent shadowing the global `os` module, which was causing an `UnboundLocalError` on startup and preventing the homebrew update checker from running.

## [v0.6.30] - 2026-07-05

### Added
- **Automatic Gist Auto-Detection**: Configured `sync_gist_state.py` to automatically detect Gist ID (`46128fc489e0fd60e226ff26dc638e97`) and local `GITHUB_TOKEN` from settings, allowing seamless one-command local state uploading (`python sync_gist_state.py upload`).

## [v0.6.29] - 2026-07-05

### Added
- **Manual Releases Stats Reporting**: Added processed manual release counts (`Ручних релізів: X`) to the daily and homebrew digest stats reports sent to test/admin Telegram channels.

## [v0.6.28] - 2026-07-05

### Fixed
- **Gist Sync Integration for Homebrew Registry**: Removed `data/list_hb.json` from git tracking and added it to `.gitignore`. Homebrew registry state is now fully synchronized via Gist alongside `manual_releases.json`, eliminating runtime git conflicts and auto-commit overheads in GitHub Actions.

## [v0.6.27] - 2026-07-05

### Added
- **Gist Config Fallback**: Updated `sync_gist_state.py` to load `GIST_ID` and `GIST_TOKEN` from `local_settings.json` or `settings.json` if they are not defined in the environment variables, simplifying local synchronization.

## [v0.6.26] - 2026-07-05

### Fixed
- **Gist Sync Integration for Manual Releases**: Removed `data/manual_releases.json` from git tracking and added it to `.gitignore` to avoid git pull conflicts on the production server. The file is now fully managed and synchronized via GitHub Gist.
- **Git line endings normalization**: Created `.gitattributes` to enforce Unix-style line endings (`LF`) for all JSON, Python, YAML, and Shell files, preventing false modifications caused by CRLF/LF line-ending mismatches.

## [v0.6.25] - 2026-07-05

### Added
- **Manual Release**: Added Marathon Recomp NX (Marathon Recomp port for Nintendo Switch) to the manual releases queue and processed the pending queue (including Ffd NX, LainNX, and Marathon Recomp NX), successfully posting them to Telegram.

## [v0.6.24] - 2026-07-03

### Added
- **Manual Release**: Added LainNX (WebGL implementation of Serial Experiments Lain PSX game for Nintendo Switch) to the manual releases queue.

## [v0.6.23] - 2026-07-03

### Added
- **Manual Release**: Added Ffd NX (Final Fantasy Dimensions port for Nintendo Switch) to the manual releases queue.

## [v0.6.22] - 2026-07-03

### Fixed
- **Description Verbosity**: Cleaned up the manual releases registry file (`data/manual_releases.json`) by removing redundant, wordy phrases like "який дає змогу грати...", "який дозволяє...", and "щоб ви могли грати...".
- **GPT Description Translation Rules**: Added strict prompt instructions to the short description translation service in `services/translation.py` to prevent the AI from generating verbose or obvious explanations in future automated updates, keeping game/app descriptions concise and direct (e.g. "Порт гри X для Nintendo Switch.").

## [v0.6.21] - 2026-07-03

### Fixed
- **Manual Releases Inclusion**: Fixed a bug where manual releases with older release dates (historical timestamps) were added to the state but excluded from the Telegram digest because their timestamp fell outside the digest's sliding window (since last run). Now, manual releases are processed with `timestamp=None` (defaulting to the current run time) so they are captured by the upcoming digest window, while their historical date is preserved in the `release_date` field for correct display in the homebrew channel.
- **Digest Scheduler Reliability**: Fixed daily digest skipping issues on GitHub Actions caused by strict timing checks in the YAML workflow (such as checks for minute < 15). GitHub Actions cron runs are frequently delayed by 10-30 minutes, which caused digest runs to be entirely skipped. 
  - Strict minutes constraints were removed from the workflow.
  - Python scripts (`send_daily_digest.py`, `send_homebrew_digest.py`, `send_swuk_digest.py`, `collect_homebrew_updates.py`, `collect_swuk_updates.py`) now implement an internal 20-hour cooldown check using new state files (`data/last_hb_collect_run.json`, `data/last_swuk_collect_run.json`).
  - This ensures that each collector and digest script runs exactly once per day, even if GitHub Actions execution is delayed or rescheduled.

### Added
- **Swuk updates workflow automation**: Added missing steps for running the Ukrainian Switch localizations RSS collector (`collect_swuk_updates.py`) and Swuk digest sender (`send_swuk_digest.py`) directly to the scheduled GitHub Actions workflow (`bot_runner.yml`).
- **Comprehensive Project Documentation**: Created a structured `README.md` at the project root documenting the core architecture, collectors, manual release formatting, scheduling, and configuration settings.
