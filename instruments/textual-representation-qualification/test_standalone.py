import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from standalone import header_receipt, structured_receipt, read_mapping, MAPPING_BYTE_LIMIT

SOURCE_BYTES = b'first,second\r\n"sample,word",0\r\n'
SOURCE_DIGEST = hashlib.sha256(SOURCE_BYTES).hexdigest()
MAPPINGS = [{'historical_field':'first','proposed_field':'first_value'}, {'historical_field':'second','proposed_field':'second_value'}]


class StandaloneTests(unittest.TestCase):
    def test_roundtrip(self):
        receipt = header_receipt(SOURCE_BYTES, SOURCE_DIGEST, MAPPINGS)
        self.assertEqual(receipt['reconstructed_sha256'], SOURCE_DIGEST)
        self.assertEqual(receipt['record_count'], 1)

    def test_wrong_digest(self):
        with self.assertRaises(ValueError):
            header_receipt(SOURCE_BYTES, '0'*64, MAPPINGS)

    def test_bad_mapping(self):
        for mapping in ([], list(reversed(MAPPINGS)), [{'historical_field':'first','proposed_field':False}], MAPPINGS[:1]):
            with self.subTest(mapping=mapping), self.assertRaises(ValueError):
                header_receipt(SOURCE_BYTES, SOURCE_DIGEST, mapping)

    def test_structure(self):
        receipt = structured_receipt(b'{"field":[null,"a",0,false]}')
        self.assertEqual(receipt['native_null_occurrences'], 1)
        self.assertEqual(receipt['short_string_candidates'], 1)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            structured_receipt(b'{"field":1,"field":2}')

    def test_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            source_path = pathlib.Path(directory)/'sample.json'
            source_path.write_bytes(b' '* (MAPPING_BYTE_LIMIT+1))
            with self.assertRaises(ValueError):
                read_mapping(source_path)

    def test_cli_from_other_directory(self):
        script_path = pathlib.Path(__file__).with_name('standalone.py').resolve()
        with tempfile.TemporaryDirectory() as directory:
            source_path = pathlib.Path(directory)/'sample.csv'
            mapping_path = pathlib.Path(directory)/'mapping.json'
            source_path.write_bytes(SOURCE_BYTES)
            mapping_path.write_text(json.dumps(MAPPINGS), encoding='utf-8')
            command = [sys.executable, *(['-O'] if sys.flags.optimize else []), str(script_path), 'header', str(source_path), str(mapping_path), SOURCE_DIGEST]
            result = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)['reconstructed_sha256'], SOURCE_DIGEST)
            self.assertEqual(source_path.read_bytes(), SOURCE_BYTES)
            refused = subprocess.run(command[:-1]+['0'*64], cwd=directory, capture_output=True, text=True, timeout=10)
            self.assertEqual(refused.returncode, 2)
            self.assertEqual(refused.stdout, '')


if __name__ == '__main__':
    unittest.main()
