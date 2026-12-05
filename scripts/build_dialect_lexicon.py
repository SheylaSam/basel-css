"""Build geographically evidenced, unverified lexical observations from SDS."""
import json
import re
from pathlib import Path
from contextlib import ExitStack
from collections import Counter
from dialect_common import ROOT, write_json

REGIONS = {'BA':'basel','BS':'basel','BL':'basel','BE':'bern','AG':'aargau','ZH':'zuerich','WS':'wallis','VS':'wallis', 'LU':'innerschweiz','UR':'innerschweiz','SZ':'innerschweiz','UW':'innerschweiz','OW':'innerschweiz','NW':'innerschweiz','ZG':'innerschweiz'}
FIELDS = ('id','lemma_de','variant','region','canton','municipality','latitude','longitude','part_of_speech','meaning_de','example_sentences','source','source_id','source_url','license','historical_period','human_verified','modern_usage_verified','language_region','map_id','map_title','validation_status')


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def build():
    raw = ROOT / 'raw/sprachatlas'
    places = {p['sdsId']: p for p in load(raw / 'places.json')}
    maps = {m['id']: m for m in load(raw / 'maps.json')}
    counts = Counter()
    seen = set()
    out = ROOT / 'processed'
    out.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        writers = {region: stack.enter_context((out / f'{region}.jsonl').open('w', encoding='utf-8')) for region in sorted(set(REGIONS.values()))}
        all_writer = stack.enter_context((out / 'all_dialects.jsonl').open('w', encoding='utf-8'))
        for file in sorted(raw.glob('map_*_matches.json')):
            map_id = int(file.name.split('_')[1])
            symbols = {symbol['id']: symbol for symbol in load(raw / f'map_{map_id}_symbols.json')}
            for match in load(file):
                place = places.get(match.get('placeId'))
                symbol = symbols.get(match.get('symbolId'))
                if not place or not symbol:
                    continue
                region = REGIONS.get(place.get('canton'))
                label = (symbol.get('label') or '').strip()
                if not region or not label or any(x in label.lower() for x in ('nicht gefragt', 'keine angabe', 'fehlend', 'vereinzelte')):
                    continue
                key = f"sds:{map_id}:{match['id']}"
                if key in seen:
                    continue
                seen.add(key)
                coord = re.search(r'POINT\s*\(([-\d.]+)\s+([-\d.]+)\)', place.get('coord') or '')
                row = dict.fromkeys(FIELDS)
                row.update(id=key, lemma_de=None, variant=label, region=region, canton=place['canton'], municipality=place['name'], latitude=float(coord[2]) if coord else None, longitude=float(coord[1]) if coord else None, example_sentences=[], source='Sprachatlas der deutschen Schweiz', source_id=str(match['id']), source_url=maps[map_id].get('url'), license='CC BY-SA 4.0', human_verified=False, modern_usage_verified=False, language_region='de-CH', map_id=map_id, map_title=maps[map_id].get('title'), validation_status='historical_unverified')
                line = json.dumps(row, ensure_ascii=False) + '\n'
                writers[region].write(line)
                all_writer.write(line)
                counts[region] += 1
    write_json(ROOT / 'metadata/build_summary.json', {'counts': dict(counts), 'total': sum(counts.values()), 'note': 'SDS symbol labels are unverified historical map legend labels, not guaranteed everyday variants.'})
    return dict(counts)


if __name__ == '__main__':
    build()
