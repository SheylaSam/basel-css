"""Shared, rate-limited HTTP and atomic raw-cache helpers for public dialect APIs."""
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1] / 'datasets/dialect_lexicon'
BASES = {'idiotikon': 'https://digital.idiotikon.ch', 'sprachatlas': 'https://api.sprachatlas.ch'}


def fetch(source, path, cache_name, *, delay=0.15, retries=8):
    if not path.startswith('/') or urlparse(path).netloc:
        raise ValueError('Only relative API paths are accepted')
    dest = ROOT / 'raw' / source / cache_name
    if dest.exists():
        return json.loads(dest.read_text(encoding='utf-8'))
    url = BASES[source] + path
    for attempt in range(retries + 1):
        try:
            time.sleep(delay)
            with urlopen(Request(url, headers={'User-Agent': 'basel-css-dialect-lexicon/1.0'}), timeout=40) as response:
                body = response.read()
            data = json.loads(body)
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = dest.with_suffix(dest.suffix + '.tmp')
            tmp.write_bytes(body)
            tmp.replace(dest)
            return data
        except (HTTPError, URLError, TimeoutError) as exc:
            if isinstance(exc, HTTPError) and exc.code not in (429, 500, 502, 503, 504):
                raise
            if attempt == retries:
                raise
            time.sleep(min(30, 2 ** attempt))


def checksum(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
