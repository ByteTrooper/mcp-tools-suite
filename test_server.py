import json
from client_example import Client
from server import csv_summary, date_diff, text_stats, unit_convert


def test_units():
    assert unit_convert(1, "km", "m") == 1000
    assert unit_convert(100, "c", "f") == 212
    assert unit_convert(1, "lb", "oz") == 16.0


def test_date_diff():
    assert date_diff("2026-01-01", "2026-01-15") == {"days": 14, "weeks": 2.0}


def test_csv_summary():
    s = csv_summary("a,b\n1,x\n3,y\n")
    assert s["rows"] == 2 and s["columns"]["a"]["mean"] == 2.0 and s["columns"]["b"]["distinct"] == 2


def test_text_stats():
    assert text_stats("Hi there. Bye!")["words"] == 3


def test_protocol_roundtrip():
    c = Client()
    try:
        assert c.call("initialize")["result"]["serverInfo"]["name"] == "mcp-tools-suite"
        names = {t["name"] for t in c.call("tools/list")["result"]["tools"]}
        assert names == {"unit_convert", "date_diff", "csv_summary", "text_stats"}
        ok = c.call("tools/call", {"name": "unit_convert", "arguments": {"value": 2, "from_unit": "kg", "to_unit": "g"}})
        assert json.loads(ok["result"]["content"][0]["text"]) == 2000
        bad = c.call("tools/call", {"name": "unit_convert", "arguments": {"value": 1, "from_unit": "kg", "to_unit": "m"}})
        assert bad["result"]["isError"] is True
        assert c.call("nope")["error"]["code"] == -32601
    finally:
        c.close()
