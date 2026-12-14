# Comix Downloader

[![CI](https://github.com/itznan/comix-downloader/actions/workflows/ci.yml/badge.svg)](https://github.com/itznan/comix-downloader/actions/workflows/ci.yml)
[![CodeQL](https://github.com/itznan/comix-downloader/actions/workflows/codeql.yml/badge.svg)](https://github.com/itznan/comix-downloader/actions/workflows/codeql.yml)
![Python Versions](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

Free, high-performance Python CLI **manga downloader**, **manhwa downloader**, and **comic downloader** for **Comix (`comix.li`, `comix.st`, `comix.ws` — formerly `comix.to`)**. Search, sync reading lists, and download manga, manhwa, comics, webtoons, and manhua directly to **PDF**, **CBZ**, and **EPUB** with automated `ComicInfo.xml` metadata and an embedded FastAPI REST API server.

*Looking for a standalone Docker-ready REST API & CORS image proxy? Check out [comixapi](https://github.com/itznan/comixapi).*

---

## Features

- **Download Manga to PDF, CBZ & EPUB**: Export individual chapters or merged complete volumes as `.pdf` documents, `.cbz` comic book archives, `.epub` e-books, or both PDF and CBZ (`--format both`).
- **Media Server & Reader Ready**: Automatically generates standard `ComicInfo.xml` metadata and saves official high-resolution `cover.jpg` posters in every series folder for **Kavita**, **Komga**, **Mihon**, **Tachiyomi**, and **Calibre**.
- **Full Comix Mirror Support**: Works out of the box with **`comix.li`**, **`comix.st`**, and **`comix.ws`** (auto-detected from URLs, or configurable via `--site` / `COMIX_BASE_URL`, covering users migrating from `comix.to`).
- **Interactive Terminal Search**: Search manga, manhwa, and comics directly from the CLI (`search <query>`) with type, status, genre, demographic, and sort filters plus rich interactive selection.
- **Trending & Top Discovery**: Browse daily, weekly, or monthly trending and most-followed titles (`trending`).
- **Account Follows & Library Sync**: Scan your Comix bookmarks (`sync`, `following`) and download newly released or unread chapters (`--unread-only`).
- **Bookmark & Library Export**: Export reading lists to **MyAnimeList** (MAL XML), **AniList** (JSON), CSV, JSON, or TXT.
- **Curated Collections**: Preview (`--dry-run`) or batch download entire user-curated reading lists (`collection <id>`).
- **Scanlation Group Selection**: Inspect all scanlation teams for a title (`--list-groups`) and filter by preferred group (`-g <group>`). Smart deduplication picks the official or highest-voted release per chapter.
- **Flexible Chapter Ranges & Resume**: Specify `-c 1-10`, `-c 1,3,5`, `-c latest`, `-c 20+`, or provide a chapter URL with `--from-here` to download everything from that chapter onwards.
- **Aria2 High-Speed Downloads**: Auto-detects `aria2c` for accelerated concurrent image fetching with multi-threaded Python fallback.
- **Embedded FastAPI Server & Swagger UI**: Launch a local manga REST API (`server`) with interactive Swagger UI (`/docs`) and ReDoc (`/redoc`).
- **Client Security Emulation**: Embedded Node.js signer VM (`comix_signer.js`) for request signing and `x-enc` response decryption.

---

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/itznan/comix-downloader.git
   cd comix-downloader
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *(Requires **Python 3.10+** and **Node.js 18+** for client security VM computation. Install `aria2c` optionally for faster batch image downloads.)*

---

## Quick Start & Usage Examples

### 1. Interactive Manga & Manhwa Search
Search Comix directly from your terminal and choose a title from the interactive prompt:
```bash
python main.py search "Chainsaw Man"
```
Filter search by comic type, publication status, genre, and sort order:
```bash
python main.py search "Leveling" --type manhwa --status finished --sort views_7d:desc
```

### 2. Download Manga to PDF, CBZ, or EPUB
```bash
# Download chapters 1 to 10 as PDF (default)
python main.py https://comix.li/title/69l57-chainsaw-man -c 1-10

# Download all chapters as CBZ comic book archives (Kavita / Komga / Mihon ready)
python main.py https://comix.li/title/69l57-chainsaw-man --cbz

# Download all chapters as EPUB digital books
python main.py https://comix.li/title/69l57-chainsaw-man --epub

# Download specific chapters and merge into a single volume PDF or CBZ
python main.py https://comix.li/title/69l57-chainsaw-man -c 1-10 --merge

# Use an alternate Comix mirror (comix.st or comix.ws)
python main.py https://comix.ws/title/69l57-chainsaw-man --site comix.ws -c latest
```

### 3. Resume from a Specific Chapter
Provide a chapter URL to automatically download from that chapter onwards:
```bash
python main.py https://comix.li/title/69l57-chainsaw-man/12345-chapter-20 --from-here
```

### 4. Sync Account Library & Bookmarks
Check your reading list and download newly released chapters (pass cookies via `--cookies` or `COMIX_COOKIES` / `COMIX_COOKIES_FILE`):
```bash
python main.py sync
# Or only download unread chapters released after your last read chapter:
python main.py --sync --unread-only
```
List and interactively pick from your followed titles:
```bash
python main.py following
# Filter by reading status folder:
python main.py following --folder reading
```

### 5. Export Bookmarks to MyAnimeList, AniList, or CSV
Export your Comix reading list to your favorite tracker:
```bash
python main.py --export-bookmarks mal      # MyAnimeList XML
python main.py --export-bookmarks anilist  # AniList JSON
python main.py --export-bookmarks csv      # Standard CSV
```

### 6. Browse Trending Titles
```bash
python main.py trending --limit 10
python main.py trending --days 7 --limit 10
python main.py trending --trend-type follows --days 7
```

### 7. Download Curated Collections
```bash
# Preview collection items without downloading
python main.py collection 123 --dry-run

# Batch download entire collection
python main.py collection https://comix.li/collections/123-best-action
```

### 8. List & Filter Scanlation Groups
```bash
python main.py https://comix.li/title/69l57-chainsaw-man --list-groups
# Filter downloads to a specific group:
python main.py https://comix.li/title/69l57-chainsaw-man -g "MangaPlus" -c 1-10
```

### 9. View Reading History
```bash
python main.py history
```

### 10. Start Local REST API & Swagger UI
Start the embedded FastAPI service and open interactive API documentation in your browser:
```bash
python main.py server --port 8000
```
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
- **OpenAPI Schema**: [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)

---

## Command-Line Options Reference

| Option | Short | Description | Default |
|---|---|---|---|
| `target` | | Comic URL/slug, or command: `search`, `trending`, `collection`, `groups`, `sync`, `export`, `following`, `history`, `server` | *None* |
| `search_query` | | Search keyword, collection ID/URL, or export format | `[]` |
| `--format` | | Output document format (`pdf`, `cbz`, `epub`, `both`) | `pdf` |
| `--cbz` | | Shortcut to export chapters as `.cbz` comic archives | `False` |
| `--epub` | | Shortcut to export chapters as `.epub` digital books | `False` |
| `--chapters` | `-c` | Chapters to download (`all`, `1-5`, `1,3,5`, `latest`, `10+`) | `all` |
| `--merge` | `-m` | Merge all downloaded chapters into a single volume file (`pdf`/`cbz`) | `False` |
| `--sync` | | Check reading list and download new/missing chapters | `False` |
| `--unread-only` | | Only download unread chapters when syncing | `False` |
| `--folder` | | Filter reading list by folder (`reading`, `completed`, `paused`, `dropped`, `planning`) | `None` |
| `--history` | | View recently read titles from account history | `False` |
| `--cookies` | | Netscape `cookies.txt` path or `Cookie` header string for account routes (or `COMIX_COOKIES` / `COMIX_COOKIES_FILE`) | `None` |
| `--site`, `--domain` | | Comix mirror domain or URL (`comix.li`, `comix.st`, `comix.ws`, or `COMIX_BASE_URL`) | `comix.li` |
| `--export-bookmarks` | | Export reading list (`mal`, `anilist`, `csv`, `json`, `txt`; bare flag defaults to `mal`) | *None* |
| `--trending` | | Browse top/trending titles | `False` |
| `--days` | | Time window for trending/top titles: `1`, `7`, or `30` | `1` |
| `--trend-type` | | Discovery ranking mode: `trending` or `follows` | `trending` |
| `--auto-download` | | Automatically batch download all discovered trending titles | `False` |
| `--collection` | | Batch download a curated collection by URL or ID | `None` |
| `--dry-run` | | Preview items without downloading (for sync or collections) | `False` |
| `--type` | | Filter search by comic type (`manga`, `manhwa`, `manhua`, `other`) | `None` |
| `--status` | | Filter search by status (`releasing`, `finished`, `on_hiatus`, `discontinued`) | `None` |
| `--genre`, `--genres` | | Filter search by genre (e.g. `action,fantasy`) | `None` |
| `--demographic` | | Filter search by demographic (`shounen`, `seinen`, `shoujo`, `josei`) | `None` |
| `--sort` | | Sort order (e.g. `views_7d:desc`, `chapter_updated_at:desc`, `score:desc`) | `None` |
| `--limit` | | Number of search or trending results to return | `10` |
| `--no-interactive` | | Print search, history, or following results without interactive prompt | `False` |
| `--output` | `-o` | Output directory for downloaded chapters | `./downloads/{Title}` |
| `--lang` | `-l` | Filter chapters by language code | `en` |
| `--group` | `-g` | Filter chapters by scanlation group name or ID | `None` |
| `--list-groups` | | Display all scanlation groups available for the title | `False` |
| `--from-here` | | When a chapter URL is provided, download all chapters from that point onwards | `False` |
| `--threads` | `-t` | Number of concurrent image download threads | `8` |
| `--aria2` | | Force use `aria2c` for accelerated downloading | Auto-detected |
| `--no-aria2` | | Disable `aria2c` and use standard multi-threaded downloader | `False` |
| `--keep-images` | | Keep raw extracted image files after archive/PDF creation | `False` |
| `--cover` | | Download official cover art as `cover.jpg` and embed in PDF/CBZ | `True` |
| `--no-cover` | | Disable downloading and embedding cover art | `False` |
| `--cover-first` | | Insert cover art as the first page of every chapter document | `False` |
| `--no-comicinfo` | | Disable generating `ComicInfo.xml` metadata file | `False` |
| `--port` | | Web server port for Swagger UI | `8000` |
| `--host` | | Web server host interface | `127.0.0.1` |

---

## Testing & Quality

Run the unit test suite with code coverage:
```bash
pytest -v --cov=src
```

Verify the FastAPI REST endpoints and routes:
```bash
python scripts/verify_all_commands.py
```

Lint with Ruff:
```bash
ruff check .
```

---

## Related Projects

- **[comixapi](https://github.com/itznan/comixapi)**: Docker-ready FastAPI REST API & CORS image proxy service for Comix (`comix.li` / `comix.st` / `comix.ws`) with Swagger UI and on-demand PDF/CBZ/EPUB chapter downloads.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
