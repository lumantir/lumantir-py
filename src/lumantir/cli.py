"""`lumantir` on the command line: now, watch, worry, whatif, briefing and login."""
from __future__ import annotations

import argparse
import json
import sys

from rich import box
from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from . import __version__
from .client import KEY_URL, Lumantir, LumantirError, RateLimitError, Report, World, config_path

# the Lumantir dark theme (the site's colors and the logo's orange)
ORANGE = "#F0A019"
LIVE = "#3DD68C"
RED = "#D8343A"
INK = "#FAFAF9"
INK2 = "#D6D4CF"
INK3 = "#A6A39C"
DIM = "#85827C"
BG = "#0F0E0D"
RISK_COLORS = {1: "#3DD68C", 2: "#A3D977", 3: "#F0A019", 4: "#F0761A", 5: "#D8343A"}
WORDMARK = "L U M A N T I R"


def _bar(level: int | None, of: int = 5) -> Text:
    n = int(level or 0)
    color = RISK_COLORS.get(n, ORANGE)
    t = Text()
    for i in range(1, of + 1):
        t.append("━━━" if i <= n else "───", style=color if i <= n else "#3a3833")
        t.append(" ")
    return t


def _title(label: str, subject: str = "") -> Text:
    t = Text.assemble((f" {WORDMARK} ", f"bold {ORANGE}"), ("  ", ""), (label, INK3))
    if subject:
        t.append(f"  {subject} ", style=f"bold {INK}")
    else:
        t.append(" ")
    return t


def _foot(updated: str | None) -> Text:
    t = Text.assemble((" ● ", LIVE), ("live", INK3))
    if updated:
        t.append(f" · {updated}", style=DIM)
    t.append(" · lumantir.com ", style=DIM)
    return t


def _heading(label: str, locked: bool = False) -> Text:
    return Text(label.upper(), style=f"bold {DIM if locked else ORANGE}")


def _panel(body: list, title: Text, foot: Text) -> Panel:
    return Panel(Group(*body), title=title, title_align="left", subtitle=foot, subtitle_align="right",
                 border_style=ORANGE, box=box.ROUNDED, padding=(1, 3), style=f"{INK} on {BG}")


def render_world(w: World, console: Console) -> None:
    color = RISK_COLORS.get(int(w.risk_level or 0), ORANGE)
    risk = Text.assemble(("RISK  ", f"bold {INK3}"), (f"{w.risk_level}", f"bold {color}"), (f"/{w.risk_of}  ", DIM), _bar(w.risk_level, w.risk_of),
                         (f" {w.risk_name}", f"bold {color}"))
    body: list = [risk, Text(""), Text(w.answer, style=f"bold {INK}")]
    if w.levels:
        t = Table(show_header=False, box=None, padding=(0, 2, 0, 0), style=f"on {BG}")
        t.add_column(style=f"bold {INK}")
        t.add_column(style=INK3)
        t.add_column(justify="right")
        t.add_column(style=INK2)
        for x in sorted([x for x in w.levels if x.level is not None and x.name], key=lambda x: -(x.level or 0))[:5]:
            lv = float(x.level or 0)
            c = RISK_COLORS[5] if lv >= 8 else RISK_COLORS[4] if lv >= 6.5 else ORANGE if lv >= 5 else LIVE
            t.add_row(x.name, x.where, Text.assemble((f"{lv:g}", f"bold {c}"), ("/10", DIM)), x.label)
        body += [Text(""), _heading("Levels of life"), t]
    if w.watch:
        body += [Text(""), _heading("What to watch")] + [Text.assemble(("▸ ", ORANGE), (p, INK2)) for p in w.watch]
    if w.forecasts:
        body += [Text(""), _heading("The Oracle says")]
        for f in w.forecasts[:3]:
            line = Text.assemble(("▸ ", ORANGE), (f.question, INK2))
            if f.chance_pct is not None:
                side = f"{f.chance_pct:g}% yes" if f.chance_pct >= 50 else f"{100 - f.chance_pct:g}% no"
                line.append(f"  {side}", style=f"bold {INK}")
            if f.due:
                line.append(f"  by {f.due}", style=DIM)
            body.append(line)
    console.print(_panel(body, _title("the world now"), _foot(w.updated_at)))


TITLES = {"watch": "watching", "worry": "should I worry about", "whatif": "what if", "briefing": "briefing"}


def render_report(r: Report, console: Console) -> None:
    body: list = [Text(r.headline, style=f"bold {INK}")]
    for s in r.sections:
        body += [Text(""), _heading(s.title, s.locked)]
        if s.locked:
            body.append(Text.assemble(("🔒 ", DIM), (s.text, DIM)))
            continue
        if s.text and s.text != r.headline:
            body.append(Text(s.text, style=INK2))
        for p in s.points:
            body.append(Text.assemble(("▸ ", ORANGE), (p, INK2)))
    console.print(_panel(body, _title(TITLES.get(r.kind, r.kind), r.subject), _foot(r.updated_at)))


def _login(key: str | None, console: Console) -> int:
    if not key:
        console.print(f"Get your key at [bold]{KEY_URL}[/], then run: [bold]lumantir login lum_...[/]")
        return 1
    if not key.startswith("lum_"):
        console.print("[red]A Lumantir key starts with lum_[/]")
        return 1
    p = config_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"api_key": key}), encoding="utf-8")
    try:
        p.chmod(0o600)
    except OSError:
        pass
    console.print(f"[{ORANGE}]Key saved[/] in {p}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="lumantir", description=f"The world, live, from your terminal. Key: {KEY_URL}")
    ap.add_argument("--version", action="version", version=f"lumantir {__version__}")
    ap.add_argument("--json", action="store_true", help="print JSON instead of the pretty view")
    ap.add_argument("--key", help="your lum_... key (default: LUMANTIR_API_KEY or `lumantir login`)")
    ap.add_argument("--lang", choices=["en", "pt"], default="en", help="language of the answers")
    sub = ap.add_subparsers(dest="cmd", metavar="command")
    sub.add_parser("now", help="the state of the world right now")
    w = sub.add_parser("watch", help="what to watch in a region (hormuz, black sea, taiwan, europe...)")
    w.add_argument("region", nargs="+")
    y = sub.add_parser("worry", help="should I worry about this topic?")
    y.add_argument("topic", nargs="+")
    s = sub.add_parser("whatif", help='what if... e.g. "Hormuz closes for 14 days"')
    s.add_argument("shock", nargs="+")
    s.add_argument("--days", type=int)
    sub.add_parser("briefing", help="today's briefing in 5 short answers")
    lg = sub.add_parser("login", help="save your lum_... key on this computer")
    lg.add_argument("key", nargs="?")
    return ap


def main(argv: list[str] | None = None, *, client: Lumantir | None = None, console: Console | None = None) -> int:
    args = build_parser().parse_args(argv)
    if console is None:
        for stream in (sys.stdout, sys.stderr):
            try:  # old Windows code pages cannot print every symbol: replace instead of crashing
                stream.reconfigure(errors="replace")
            except (AttributeError, ValueError):
                pass
    console = console or Console()
    if args.cmd == "login":
        return _login(args.key, console)
    if not args.cmd:
        args.cmd = "now"
    lm = client or Lumantir(args.key, language=args.lang)
    try:
        with console.status(f"[{ORANGE}]{WORDMARK}[/]  reading the world…", spinner="dots", spinner_style=ORANGE) if not args.json else _Null():
            if args.cmd == "now":
                out = lm.now()
            elif args.cmd == "watch":
                out = lm.watch(" ".join(args.region))
            elif args.cmd == "worry":
                out = lm.worry(" ".join(args.topic))
            elif args.cmd == "whatif":
                out = lm.whatif(" ".join(args.shock), days=args.days)
            else:
                out = lm.briefing()
    except RateLimitError as e:
        console.print(f"[yellow]{e}[/]")
        return 3
    except LumantirError as e:
        console.print(f"[red]{e}[/]")
        return 2
    if args.json:
        sys.stdout.write(json.dumps(out.to_dict(), ensure_ascii=False, indent=2) + "\n")
    elif isinstance(out, World):
        render_world(out, console)
    else:
        render_report(out, console)
    return 0


class _Null:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False
