"""
General helper functions for comix downloader.
"""

import re
import sys
import math

# Force UTF-8 on Windows stdout if possible
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    from tqdm import tqdm
except ImportError:
    class tqdm:
        """Lightweight fallback progress bar when tqdm is not installed."""
        def __init__(self, iterable=None, total=None, desc="", unit="", **kwargs):
            self.iterable = iterable
            self.total = total or (len(iterable) if iterable else 0)
            self.desc = desc
            self.n = 0
            if desc:
                print(f"[{desc}] Total: {self.total}")

        def __iter__(self):
            for item in self.iterable:
                yield item
                self.update(1)

        def update(self, n=1):
            self.n += n
            if self.total:
                sys.stdout.write(f"\r{self.desc}: {self.n}/{self.total}")
                sys.stdout.flush()

        def close(self):
            print()

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            self.close()


def sanitize_filename(name: str | None) -> str:
    """Sanitize string for safe filenames across Windows, macOS, Linux."""
    cleaned = re.sub(r'[\\/*?:"<>|]', "", str(name or "")).strip().strip(".").strip()
    return cleaned or "unknown"


class ChapterSelection:
    """Compact chapter-number selection supporting direct membership checks."""

    def __init__(self):
        self.values = set()
        self.ranges = []

    def __contains__(self, chapter) -> bool:
        try:
            number = float(chapter)
        except (TypeError, ValueError):
            return False
        if not math.isfinite(number):
            return False
        return number in self.values or any(
            start <= number and (end is None or number <= end)
            for start, end in self.ranges
        )

    def __bool__(self) -> bool:
        return bool(self.values or self.ranges)


def parse_chapter_spec(spec: str) -> ChapterSelection:
    """Parse chapter numbers and inclusive ranges without expanding range members."""
    selection = ChapterSelection()
    for part in str(spec or "").split(","):
        part = part.strip()
        if not part or part.lower() in ("all", "latest", "last"):
            continue
        range_match = re.fullmatch(r"(-?\d+(?:\.\d+)?)-(-?\d+(?:\.\d+)?)", part)
        plus_match = re.fullmatch(r"(-?\d+(?:\.\d+)?)\+", part)
        if range_match:
            try:
                start, end = map(float, range_match.groups())
                if start <= end:
                    selection.ranges.append((start, end))
            except ValueError:
                pass
        elif plus_match:
            try:
                start = float(plus_match.group(1))
                selection.ranges.append((start, None))
            except ValueError:
                pass
        else:
            try:
                val = float(part)
                if math.isfinite(val):
                    selection.values.add(val)
            except ValueError:
                pass
    return selection


def print_manga_table(items: list, title: str = "🔍 Comix Search Results"):
    """Format and display manga list in a beautiful terminal table."""
    if not items:
        print("[!] No titles found.")
        return

    try:
        from rich.console import Console
        from rich.table import Table
        from rich import box

        console = Console()
        term_width = console.width or 80
        show_slug = term_width >= 105

        table = Table(
            title=title,
            box=box.ROUNDED,
            header_style="bold cyan",
            show_lines=False
        )
        table.add_column("#", style="dim", width=3, justify="right")
        table.add_column("Title", style="bold white", min_width=16, max_width=30, overflow="fold")
        table.add_column("ID", style="cyan", width=7, justify="right")
        table.add_column("Type", style="magenta", width=7, justify="center")
        table.add_column("Status", width=9, justify="center")
        table.add_column("Rating", style="yellow", width=7, justify="center")
        table.add_column("Latest Ch", style="green", width=9, justify="right")
        if show_slug:
            table.add_column("Slug", style="dim", min_width=15, max_width=35, overflow="ellipsis")

        for i, item in enumerate(items, 1):
            title_text = item.get("title") or "Unknown"
            m_id = str(item.get("id") or item.get("hid") or "-")
            m_type = (item.get("type") or "manga").upper()
            status = item.get("status") or "unknown"
            status_styled = f"[green]{status}[/green]" if status in ("finished", "completed") else f"[yellow]{status}[/yellow]"
            rating = str(item.get("ratedAvg") or item.get("ratedScore") or "-")
            rating_str = f"★ {rating}" if rating != "-" else "-"
            latest_val = item.get("latestChapter")
            if latest_val is not None:
                latest_ch = f"Ch {latest_val}" if str(latest_val).replace(".", "", 1).isdigit() else str(latest_val)
            else:
                latest_ch = "-"
            url = item.get("url") or f"/title/{item.get('hid', '')}"

            row = [
                str(i),
                title_text,
                m_id,
                m_type,
                status_styled,
                rating_str,
                latest_ch
            ]
            if show_slug:
                row.append(url)
            table.add_row(*row)
        console.print(table)

    except Exception:
        header = f"{'#':<4} {'Title':<28} {'ID':<8} {'Type':<8} {'Status':<10} {'Rating':<7} {'Latest Ch':<10}"
        print("\n" + "=" * len(header))
        print(header)
        print("-" * len(header))
        for i, item in enumerate(items, 1):
            title_text = (item.get("title") or "Unknown")[:26]
            m_id = str(item.get("id") or item.get("hid") or "-")[:7]
            m_type = (item.get("type") or "manga")[:7]
            status = (item.get("status") or "unknown")[:9]
            rating = str(item.get("ratedAvg") or "-")
            latest_val = item.get("latestChapter")
            latest_ch = f"Ch {latest_val}" if latest_val is not None else "-"
            print(f"{i:<4} {title_text:<28} {m_id:<8} {m_type:<8} {status:<10} {rating:<7} {latest_ch:<10}")
        print("=" * len(header) + "\n")


def print_groups_table(groups: list, manga_title: str = "Manga"):
    """Format and display available scanlation groups in a clean terminal table."""
    if not groups:
        print(f"[*] No specific scanlation group metadata found for '{manga_title}'.")
        return

    try:
        from rich.console import Console
        from rich.table import Table
        from rich import box

        console = Console()
        table = Table(
            title=f"👥 Available Scanlation Groups for '{manga_title}'",
            box=box.ROUNDED,
            header_style="bold cyan",
            show_lines=False
        )
        table.add_column("#", style="dim", width=4, justify="right")
        table.add_column("Scanlation Group", style="bold white", min_width=20, max_width=40)
        table.add_column("Group ID", style="cyan", width=10, justify="right")
        table.add_column("Slug", style="dim", min_width=15, max_width=30)

        for i, g in enumerate(groups, 1):
            name = g.get("name") or g.get("title") or "Unknown"
            gid = str(g.get("id") or "-")
            slug = str(g.get("slug") or "-")
            table.add_row(str(i), name, gid, slug)

        console.print(table)
    except Exception:
        header = f"{'#':<4} {'Scanlation Group':<30} {'Group ID':<10} {'Slug':<25}"
        print(f"\n[*] Available scanlation groups for '{manga_title}':")
        print("=" * len(header))
        print(header)
        print("-" * len(header))
        for i, g in enumerate(groups, 1):
            name = (g.get("name") or g.get("title") or "Unknown")[:28]
            gid = str(g.get("id") or "-")[:9]
            slug = str(g.get("slug") or "-")[:24]
            print(f"{i:<4} {name:<30} {gid:<10} {slug:<25}")
        print("=" * len(header) + "\n")

    first_name = groups[0].get("name") or groups[0].get("title") or ""
    first_id = groups[0].get("id") or ""
    if first_name:
        print(f"💡 Tip: Download with this group using: -g \"{first_name}\" (or -g {first_id})\n")


