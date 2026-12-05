"""Cache places, map catalogue, symbols and matches; full import is explicit."""
import argparse
from dialect_common import ROOT, fetch, write_json, checksum


def run(max_maps=3, full=False):
    maps = fetch('sprachatlas', '/public-api/maps', 'maps.json')
    fetch('sprachatlas', '/public-api/places', 'places.json')
    keywords = ('kind', 'mutter', 'vater', 'nicht', 'rechnung', 'krank', 'geld', 'arzt', 'spital')
    selected = maps if full else [m for m in maps if any(k in (m.get('title') or '').lower() for k in keywords)][:max_maps]
    files = ['maps.json', 'places.json']
    for m in selected:
        map_id = m['id']
        for kind in ('symbols', 'matches'):
            name = f'map_{map_id}_{kind}.json'
            fetch('sprachatlas', f'/public-api/maps/{map_id}/{kind}', name)
            files.append(name)
    write_json(ROOT / 'metadata/sprachatlas_import.json', {'maps_available': len(maps), 'maps_imported': len(selected), 'complete': len(selected) == len(maps), 'files': [{'file': str((ROOT / 'raw/sprachatlas' / f).relative_to(ROOT)), 'sha256': checksum(ROOT / 'raw/sprachatlas' / f)} for f in files]})
    return selected


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--max-maps', type=int, default=3)
    p.add_argument('--full', action='store_true')
    a = p.parse_args()
    run(a.max_maps, a.full)
