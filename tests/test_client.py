import pytest
from fake_server import KEY, FakeServer

from lumantir import AuthError, Lumantir, LumantirError, PlanError, resolve_region


def test_wire_format(lm, server):
    lm.now()
    c = server.calls[0]
    assert c["headers"]["Authorization"] == f"Bearer {KEY}"
    assert "application/json" in c["headers"]["Accept"] and "text/event-stream" in c["headers"]["Accept"]
    assert c["headers"]["MCP-Protocol-Version"]
    body = c["body"]
    assert body["method"] == "tools/call" and body["jsonrpc"] == "2.0"
    assert body["params"] == {"name": "world_state", "arguments": {"language": "en"}}


def test_now(lm):
    w = lm.now()
    assert w.risk_level == 3 and w.risk_of == 5 and w.risk_name == "elevated"
    assert w.answer.startswith("Risk 3")
    assert w.levels[0].level == 7 and w.watch == ["Red Sea crossings", "Oil above its 3-month range"]
    assert w.forecasts[0].chance_pct == 41 and w.war_arrow == "mais"
    assert "SHOULD NEVER" not in str(w.to_dict())


def test_no_key(server, monkeypatch, tmp_path):
    monkeypatch.delenv("LUMANTIR_API_KEY", raising=False)
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    with pytest.raises(AuthError, match="lumantir.com/en/agent"):
        Lumantir(base_url=server.url).now()
    assert server.calls == []


def test_bad_key(server):
    with pytest.raises(AuthError):
        Lumantir("lum_wrong", base_url=server.url).now()


def test_env_key(server, monkeypatch):
    monkeypatch.setenv("LUMANTIR_API_KEY", KEY)
    monkeypatch.setenv("LUMANTIR_URL", server.url)
    assert Lumantir().now().risk_level == 3


def test_plan_error_has_no_plan_name_leak(lm):
    with pytest.raises(PlanError) as e:
        lm.call("vessels", area="ormuz")
    assert "free" not in str(e.value).lower()


def test_watch_entry_plan_locks_paid_sections(lm, server):
    r = lm.watch("hormuz")
    keys = {s.key: s for s in r.sections}
    assert keys["tension"].locked and keys["sky"].locked and keys["sea"].locked
    assert not keys["events"].locked and keys["events"].points[0].startswith("Port closed")
    assert r.headline.startswith("4 events")
    args = {c["body"]["params"]["name"]: c["body"]["params"]["arguments"] for c in server.calls}
    assert args["air_traffic"]["area"] == "ormuz" and args["tension"]["region"] == "golfo_persico" and args["events"]["region"] == "middle_east"


def test_watch_paid_plan(paid_server):
    r = Lumantir(KEY, base_url=paid_server.url).watch("Taiwan")
    keys = [s.key for s in r.sections]
    assert keys == ["tension", "conflict", "sky", "sea", "events"]
    assert r.headline.startswith("Persian Gulf")
    assert r.sections[1].points == ["Taipei · 08:10"]


def test_worry(lm):
    r = lm.worry("oil")
    assert [s.key for s in r.sections] == ["forecasts", "markets"]
    assert "59% no" in r.sections[0].points[0]
    assert r.sections[1].points[1] == "Oil: down (57% not up)"


def test_worry_nothing(lm):
    r = lm.worry("zzz")
    assert r.sections == [] and "Nothing on the Oracle's radar" in r.headline


def test_whatif_falls_back_to_forecasts(lm, server):
    r = lm.whatif("What if the strait closes for 14 days")
    assert server.tools()[0] == "what_if"
    assert r.sections and r.sections[0].key == "forecasts"
    assert server.calls[1]["body"]["params"]["arguments"]["query"] == "strait"
    assert r.sections[-1].key == "note" and "lumantir.com" in r.sections[-1].text


def test_briefing(lm, server):
    r = lm.briefing()
    assert [s.key for s in r.sections] == ["risk", "conflicts", "markets", "watch", "track"]
    assert r.sections[1].points[0] == "Alpha: more war in 3 months (64%)"
    assert r.headline == "Shipping slows near two straits"
    assert sorted(server.tools()) == ["markets", "track_record", "wars", "world_state"]
    markets = next(c["body"]["params"]["arguments"] for c in server.calls if c["body"]["params"]["name"] == "markets")
    assert markets == {"group": "main", "limit": 3, "language": "en"}


def test_sse_answers():
    s = FakeServer(sse=True)
    try:
        assert Lumantir(KEY, base_url=s.url).now().risk_level == 3
    finally:
        s.close()


def test_unreachable():
    with pytest.raises(LumantirError, match="Could not reach"):
        Lumantir(KEY, base_url="http://127.0.0.1:9/mcp", timeout=2).now()


def test_resolve_region():
    assert resolve_region("Black  Sea")["tension"] == "mar_negro"
    assert resolve_region("Brazil") == {"area": "Brazil", "tension": "Brazil", "country": "Brazil"}


def test_refused_tools_are_not_asked_again(lm, server):
    lm.watch("hormuz")
    first = len(server.calls)
    lm.watch("hormuz")
    again = server.tools()[first:]
    assert "air_traffic" not in again and "vessels" not in again and "tension" not in again
    lm.whatif("strait closed")
    n = server.tools().count("what_if")
    lm.whatif("strait closed")
    assert server.tools().count("what_if") == n == 1


def test_missing_data_leaves_the_part_out(lm, server, monkeypatch):
    real = server.answer

    def answer(name, args):
        if name == "events":
            return {"content": [{"type": "text", "text": '{"erro": "data unavailable now"}'}], "isError": False}
        return real(name, args)
    monkeypatch.setattr(server, "answer", answer)
    r = lm.watch("hormuz")
    assert "events" not in [s.key for s in r.sections]
    import pytest
    from lumantir import DataUnavailable
    with pytest.raises(DataUnavailable, match="not available right now"):
        lm.call("events")


def test_level_names_in_english(lm):
    assert [x.name for x in lm.now().levels] == ["Food", "Sea traffic", "Power"]
