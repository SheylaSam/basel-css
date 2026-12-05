"""Check normalized data integrity and report missing coverage."""
import json
from collections import Counter
from dialect_common import ROOT, write_json


def validate():
    rows = [json.loads(line) for line in (ROOT / 'processed/all_dialects.jsonl').open(encoding='utf-8')]
    ids = [r['id'] for r in rows]
    errors = []
    if len(ids) != len(set(ids)):
        errors.append('duplicate IDs')
    for r in rows:
        if not r.get('variant') or not r.get('source_url') or not r.get('license'):
            errors.append(f"missing provenance/variant: {r['id']}")
        if r['human_verified'] or r['modern_usage_verified']:
            errors.append(f"unexpected verification: {r['id']}")
    report = {'total': len(rows), 'per_region': dict(Counter(r['region'] for r in rows)), 'per_canton': dict(Counter(r['canton'] for r in rows)), 'missing_lemma_de': sum(r['lemma_de'] is None for r in rows), 'missing_coordinates': sum(r['latitude'] is None for r in rows), 'duplicate_ids': len(ids)-len(set(ids)), 'errors': errors[:100]}
    write_json(ROOT / 'metadata/validation.json', report)
    if errors:
        raise ValueError(errors[:3])
    return report


if __name__ == '__main__':
    print(json.dumps(validate(), ensure_ascii=False))
