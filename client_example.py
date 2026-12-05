"""Spawn the server, list its tools and call a few."""
import json
import subprocess
import sys


class Client:
    def __init__(self):
        self.p = subprocess.Popen([sys.executable, "server.py"], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True)
        self.n = 0

    def call(self, method, params=None):
        self.n += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params or {}}) + "\n")
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=5)


if __name__ == "__main__":
    c = Client()
    print(c.call("initialize")["result"]["serverInfo"])
    print([t["name"] for t in c.call("tools/list")["result"]["tools"]])
    print(c.call("tools/call", {"name": "unit_convert", "arguments": {"value": 5, "from_unit": "km", "to_unit": "mi"}})["result"]["content"][0]["text"])
    print(c.call("tools/call", {"name": "date_diff", "arguments": {"start": "2026-01-01", "end": "2026-03-01"}})["result"]["content"][0]["text"])
    c.close()
