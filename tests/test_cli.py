import json

from fake_server import KEY
from rich.console import Console

from lumantir import Lumantir
from lumantir.cli import main


def run(server, *argv):
    con = Console(record=True, width=100, force_terminal=False)
    code = main(list(argv), client=Lumantir(KEY, base_url=server.url), console=con)
    return code, con.export_text()


def test_now_pretty(server):
    code, out = run(server, "now")
    assert code == 0 and "L U M A N T I R" in out and "3/5" in out and "elevated" in out and "WHAT TO WATCH" in out and "live" in out
    assert "SHOULD NEVER" not in out


def test_watch_pretty(server):
    code, out = run(server, "watch", "black", "sea")
    assert code == 0 and "watching" in out and "black sea" in out and "Agents plan" in out


def test_briefing_and_worry(server):
    assert "HOTTEST CONFLICTS" in run(server, "briefing")[1]
    assert "THE ORACLE'S FORECASTS" in run(server, "worry", "oil")[1]
    assert "FORECASTS ABOUT" in run(server, "whatif", "Hormuz", "strait", "closes")[1]


def test_json(server, capsys):
    code, _ = run(server, "--json", "now")
    assert code == 0 and json.loads(capsys.readouterr().out)["risk"]["level"] == 3


def test_bad_key_exit_code(server):
    con = Console(record=True, width=100)
    assert main(["now"], client=Lumantir("lum_bad", base_url=server.url), console=con) == 2
    assert "lumantir.com/en/agente" in con.export_text()


def test_login(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    con = Console(record=True)
    assert main(["login", "nope"], console=con) == 1
    assert main(["login", "lum_abc"], console=con) == 0
    assert Lumantir().api_key == "lum_abc"
