"""Render the README screenshots (docs/*.svg) from the fake test server: `python scripts/screenshots.py`."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

from fake_server import KEY, FakeServer  # noqa: E402
from rich.console import Console  # noqa: E402
from rich.terminal_theme import TerminalTheme  # noqa: E402

from lumantir.cli import main  # noqa: E402

THEME = TerminalTheme((15, 14, 13), (250, 250, 249), [
    (15, 14, 13), (216, 52, 58), (61, 214, 140), (240, 160, 25), (91, 155, 255), (190, 120, 255), (99, 230, 190), (214, 212, 207),
], [
    (133, 130, 124), (240, 118, 26), (163, 217, 119), (255, 210, 122), (102, 217, 255), (210, 150, 255), (150, 240, 210), (250, 250, 249),
])

server = FakeServer(plan="agents")
os.environ.update(LUMANTIR_API_KEY=KEY, LUMANTIR_URL=server.url)
for name, argv in (("now", ["now"]), ("watch", ["watch", "hormuz"]), ("briefing", ["briefing"])):
    con = Console(record=True, width=84, force_terminal=True, color_system="truecolor", legacy_windows=False, file=open(os.devnull, "w", encoding="utf-8"))
    main(argv, console=con)
    (ROOT / "docs" / f"{name}.svg").write_text(con.export_svg(title=f"lumantir {' '.join(argv)}", theme=THEME), encoding="utf-8", newline="\n")
server.close()
print("ok")
