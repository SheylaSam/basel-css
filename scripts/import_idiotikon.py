"""Cache Idiotikon lemma pages. No regional assignment is inferred from lemmata."""
import argparse
import hashlib
from urllib.parse import urlencode
from dialect_common import ROOT, fetch, write_json, checksum


def run(max_pages=1, page_size=25, query=None, with_meanings=False):
    manifest = []
    count = None
    for page in range(max_pages):
        offset = page * page_size
        params = {'limit': page_size, 'offset': offset}
        if query:
            params['query'] = query
        query_tag = hashlib.sha256((query or '').encode()).hexdigest()[:8]
        name = f'lemmata_{query_tag}_{page_size}_{offset:07d}.json'
        data = fetch('idiotikon', f'/api/lemmata?{urlencode(params)}', name)
        count = data['count']
        if with_meanings:
            for lemma in data['results']:
                if lemma.get('semEntryCount', 0):
                    lemma_id = lemma['lemmaID']
                    fetch('idiotikon', f'/api/lemmata/{lemma_id}/meanings', f'meanings_{lemma_id}.json')
        manifest.append({'file': str((ROOT / 'raw/idiotikon' / name).relative_to(ROOT)), 'sha256': checksum(ROOT / 'raw/idiotikon' / name), 'records': len(data['results'])})
        if not data['results'] or offset + page_size >= count:
            break
    write_json(ROOT / 'metadata/idiotikon_import.json', {'count_available': count, 'pages': manifest, 'complete': bool(count is not None and (len(manifest) * page_size >= count))})
    return manifest


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--max-pages', type=int, default=1)
    p.add_argument('--page-size', type=int, default=25)
    p.add_argument('--query')
    p.add_argument('--with-meanings', action='store_true')
    a = p.parse_args()
    run(a.max_pages, a.page_size, a.query, a.with_meanings)
