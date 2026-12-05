# mcp-tools-suite

A small Model Context Protocol server with four practical tools, plus a client that spawns it and calls them. Standard library only, so you can read the whole protocol exchange in one file.

Tools: `unit_convert`, `date_diff`, `csv_summary`, `text_stats`.

## Run

```bash
python client_example.py   # starts server.py, lists tools, calls two
python -m pytest -q        # includes a full stdio round trip
```

To use it from an MCP client such as Claude Desktop, point the client at `python /path/to/server.py` as a stdio server.

## Notes

- Transport is newline-delimited JSON-RPC 2.0 over stdio. Implemented methods: `initialize`, `tools/list`, `tools/call`.
- Tool failures come back as results with `isError: true`, unknown methods as JSON-RPC errors.
- Not implemented: resources, prompts, progress and cancellation. For production use the official MCP SDK.
