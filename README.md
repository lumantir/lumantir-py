<p align="center">
  <img src="https://raw.githubusercontent.com/lumantir/claude-plugin/main/lumantir/.claude-plugin/icon.png" width="88" alt="Lumantir">
</p>

<h1 align="center">L U M A N T I R</h1>
<p align="center"><b>The whole world, live, from your terminal.</b><br><sub>We compute the future.</sub></p>

<p align="center">
  <a href="https://lumantir.com/en/agente/"><img alt="Get your key" src="https://img.shields.io/badge/get%20your%20key-lumantir.com-F0A019?style=flat-square&labelColor=0F0E0D"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-FAFAF9?style=flat-square&labelColor=0F0E0D">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-85827C?style=flat-square&labelColor=0F0E0D">
</p>

<p align="center"><img src="docs/now.svg" width="760" alt="lumantir now"></p>

<details>
<summary><b>More screens</b>: <code>lumantir watch hormuz</code> and <code>lumantir briefing</code></summary>
<p align="center"><img src="docs/watch.svg" width="760" alt="lumantir watch hormuz"></p>
<p align="center"><img src="docs/briefing.svg" width="760" alt="lumantir briefing"></p>
</details>

<sub>Example screens rendered from sample data. Your numbers are live.</sub>

## Install

```bash
pip install lumantir
lumantir login lum_your_key
```

Your key (`lum_...`) is at **[lumantir.com/en/agente](https://lumantir.com/en/agente/)**. You can also set it as `LUMANTIR_API_KEY`.

## Commands

| Command | What you get |
|---|---|
| `lumantir now` | The world right now: risk from 1 to 5, the day's headline, what to watch and the Oracle's next calls. |
| `lumantir watch <region>` | A region in one screen: tension, conflict, sky, sea and the last 24 hours. Try `hormuz`, `black sea`, `taiwan`, `red sea`, `baltic`, `europe`. |
| `lumantir worry <topic>` | Should you worry? The Oracle's dated forecasts, market arrows and the conflict outlook for a topic. |
| `lumantir whatif "<shock>"` | What if a strait, a port or a canal closes? Who feels it and how much. |
| `lumantir briefing` | Today in 5 short answers: risk, hottest conflicts, markets, what to watch, the track record. |

Add `--json` for machine-readable output and `--lang pt` for Portuguese.

Some sections (sky, sea, tension) come with the Agents plan. On other plans they show a 🔒 line and the rest of the answer still works.

## Library

```python
from lumantir import Lumantir

lm = Lumantir()                     # reads LUMANTIR_API_KEY

world = lm.now()
print(world.risk_level, world.risk_name)   # 3 elevated
print(world.answer)

report = lm.watch("black sea")
for s in report.sections:
    print(s.title, "-", s.text, s.points)

lm.worry("oil")
lm.whatif("Hormuz closes for 14 days")
lm.briefing()

lm.call("guerras", pais="Taiwan")   # any Lumantir tool, raw answer
```

Errors are plain exceptions: `AuthError`, `PlanError`, `RateLimitError` (with `retry_after`), `LumantirError`.

## How it works

Every call goes to `https://lumantir.com/mcp` over HTTPS with your key. Nothing else is collected. Usage counts against your plan's daily requests.

## Development

```bash
pip install -e ".[test]"
pytest
python scripts/screenshots.py   # re-render docs/*.svg
```

The tests run against a local fake server; no key needed.

## License

MIT for this code. The answers belong to Lumantir and follow the [terms of use](https://lumantir.com/en/agente/#termos): personal or internal use, no resale, no model training.

---

<p align="center">
<a href="https://lumantir.com">lumantir.com</a> · <a href="https://x.com/Lumantir">X</a> · <a href="https://www.instagram.com/lumantirtech">Instagram</a> · <a href="https://www.youtube.com/@lumantir">YouTube</a>
</p>
