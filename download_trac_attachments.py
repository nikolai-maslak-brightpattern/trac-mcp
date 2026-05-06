import sys
import os
import re
import requests
from pathlib import Path
from urllib.parse import unquote
from dotenv import load_dotenv

load_dotenv()


BASE_URL = "https://trac.brightpattern.com"


def err(msg):
    print(f"error: {msg}", file=sys.stderr)


def _get_authenticated_session(source_creds):
    session = requests.Session()
    session.headers.update({
        'User-Agent': f'TracSync/1.0 ({BASE_URL}/bot)'
    })
    session.auth = (source_creds.get("username"), source_creds.get("password"))
    return session


def download_attachments(ticket_id, session, dest_dir="."):
    resp = session.get(f"{BASE_URL}/attachment/ticket/{ticket_id}/")
    if not resp.ok:
        err(f"failed to fetch attachment list (HTTP {resp.status_code})")
        sys.exit(1)

    pattern = rf'/raw-attachment/ticket/{re.escape(str(ticket_id))}/([^"\'<>\s]+)'
    filenames = re.findall(pattern, resp.text)

    if not filenames:
        print("no attachments found")
        return

    dest_folder = Path(dest_dir) / str(ticket_id)
    dest_folder.mkdir(parents=True, exist_ok=True)

    print(f"found {len(filenames)} attachment(s) → {dest_folder}/")

    for filename in filenames:
        url = f"{BASE_URL}/raw-attachment/ticket/{ticket_id}/{filename}"
        file_resp = session.get(url)
        decoded_name = unquote(filename)
        if not file_resp.ok:
            err(f"  {decoded_name}: HTTP {file_resp.status_code}")
            continue
        dest_path = dest_folder / decoded_name
        dest_path.write_bytes(file_resp.content)
        print(f"  ✓ {decoded_name}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: uv run python download_trac_attachments.py <ticket_id>", file=sys.stderr)
        sys.exit(1)

    ticket_id = sys.argv[1]

    trac_user = os.environ.get("TRAC_USER")
    trac_pass = os.environ.get("TRAC_PASS")
    if not trac_user or not trac_pass:
        err("TRAC_USER and TRAC_PASS are not set")
        print("  hint: cp example.env .env  # then fill in your credentials", file=sys.stderr)
        sys.exit(1)

    source_creds = {
        "username": trac_user,
        "password": trac_pass,
    }

    session = _get_authenticated_session(source_creds)

    print(f"fetching attachments for ticket #{ticket_id}...")
    download_attachments(ticket_id, session)
