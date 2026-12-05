import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from dialect_retriever import DialectRetriever, build_index
from build_dialect_lexicon import REGIONS


class DialectLexiconTest(unittest.TestCase):
    def test_historical_canton_codes(self):
        self.assertEqual(REGIONS['BA'], 'basel')
        self.assertEqual(REGIONS['WS'], 'wallis')
        self.assertEqual(REGIONS['UW'], 'innerschweiz')

    def test_offline_region_filter_and_prompt_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, db = Path(tmp) / 'entries.jsonl', Path(tmp) / 'lexicon.sqlite'
            rows = [dict(id=f'sds:{i}', lemma_de=None, variant='Rächn-ig', map_title='Rechnung', region=region, canton=code, municipality='Ort', source_url='https://sprachatlas.ch/p/karten/3893', validation_status='historical_unverified', modern_usage_verified=False) for i, (region, code) in enumerate([('basel','BA'), ('bern','BE')])]
            src.write_text(''.join(json.dumps(row) + '\n' for row in rows), encoding='utf-8')
            build_index(src, db)
            retriever = DialectRetriever(db)
            hits = retriever.search('Rechnung bezahlen', 'basel')
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0]['canton'], 'BA')
            self.assertIn('Ungeprüfte historische', retriever.prompt_context(hits))
            self.assertEqual(retriever.search('Rechnung', 'wallis'), [])


if __name__ == '__main__':
    unittest.main()
