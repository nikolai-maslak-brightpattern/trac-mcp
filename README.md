# trac-mcp

Download attachments from Trac tickets.

## Setup

```bash
cp example.env .env
# fill in TRAC_USER and TRAC_PASS in .env
uv sync
```

## Run

```bash
uv run python download_trac_attachments.py <ticket_id>
```

Downloads all attachments into `<ticket_id>/` directory.
