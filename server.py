"""A small MCP server over stdio (JSON-RPC 2.0, newline-delimited), standard library only.

Tools: unit_convert, date_diff, csv_summary, text_stats.
Implements initialize, tools/list and tools/call, enough for a client to discover and use the tools.
"""
import csv
import io
import json
import re
import sys
from datetime import date

PROTOCOL = "2024-11-05"

UNITS = {  # to a base unit per dimension
    "length": {"m": 1, "km": 1000, "cm": 0.01, "mi": 1609.344, "ft": 0.3048, "in": 0.0254},
    "mass": {"g": 1, "kg": 1000, "lb": 453.59237, "oz": 28.349523125},
}


def unit_convert(value, from_unit, to_unit):
    for dim, table in UNITS.items():
        if from_unit in table and to_unit in table:
            return round(value * table[from_unit] / table[to_unit], 6)
    if {from_unit, to_unit} <= {"c", "f", "k"}:
        c = {"c": value, "f": (value - 32) * 5 / 9, "k": value - 273.15}[from_unit]
        return round({"c": c, "f": c * 9 / 5 + 32, "k": c + 273.15}[to_unit], 6)
    raise ValueError(f"cannot convert {from_unit} to {to_unit}")


def date_diff(start, end):
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    return {"days": (b - a).days, "weeks": round((b - a).days / 7, 2)}


def csv_summary(text):
    rows = list(csv.DictReader(io.StringIO(text)))
    out = {"rows": len(rows), "columns": {}}
    for col in (rows[0].keys() if rows else []):
        vals = [r[col] for r in rows if r[col] != ""]
        try:
            nums = [float(v) for v in vals]
            out["columns"][col] = {"type": "number", "min": min(nums), "max": max(nums),
                                   "mean": round(sum(nums) / len(nums), 4)}
        except ValueError:
            out["columns"][col] = {"type": "text", "distinct": len(set(vals))}
    return out


def text_stats(text):
    words = re.findall(r"\w+", text)
    return {"chars": len(text), "words": len(words), "sentences": len(re.findall(r"[.!?]+", text)) or (1 if text else 0)}


S = lambda props, req: {"type": "object", "properties": props, "required": req}
TOOLS = {
    "unit_convert": (unit_convert, "Convert length, mass or temperature units.",
                     S({"value": {"type": "number"}, "from_unit": {"type": "string"}, "to_unit": {"type": "string"}},
                       ["value", "from_unit", "to_unit"])),
    "date_diff": (date_diff, "Days and weeks between two ISO dates.",
                  S({"start": {"type": "string"}, "end": {"type": "string"}}, ["start", "end"])),
    "csv_summary": (csv_summary, "Row count and per-column stats for CSV text.", S({"text": {"type": "string"}}, ["text"])),
    "text_stats": (text_stats, "Character, word and sentence counts.", S({"text": {"type": "string"}}, ["text"])),
}


def handle(msg):
    method, mid = msg.get("method"), msg.get("id")
    if mid is None:  # notification, no reply
        return None
    if method == "initialize":
        result = {"protocolVersion": PROTOCOL, "capabilities": {"tools": {}},
                  "serverInfo": {"name": "mcp-tools-suite", "version": "0.1.0"}}
    elif method == "tools/list":
        result = {"tools": [{"name": n, "description": d, "inputSchema": s} for n, (_, d, s) in TOOLS.items()]}
    elif method == "tools/call":
        p = msg.get("params", {})
        name = p.get("name")
        if name not in TOOLS:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": f"unknown tool {name}"}}
        try:
            out = TOOLS[name][0](**p.get("arguments", {}))
            result = {"content": [{"type": "text", "text": json.dumps(out)}], "isError": False}
        except Exception as e:  # tool errors are results, not protocol errors
            result = {"content": [{"type": "text", "text": str(e)}], "isError": True}
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            reply = handle(json.loads(line))
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
