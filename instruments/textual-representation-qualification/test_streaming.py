import hashlib
import io
import json
import unittest
from streaming import BYTE_LIMIT, BLOCK_SIZE, LimitedReader, stream_header, stream_structure

MAPPINGS = [{'historical_field':'first','proposed_field':'first_value'}, {'historical_field':'second','proposed_field':'second_value'}]


class GeneratedBytes:
    def __init__(self, size):
        self.remaining = size
        self.maximum_request = 0

    def read(self, requested):
        self.maximum_request = max(self.maximum_request, requested)
        amount = min(self.remaining, requested)
        self.remaining -= amount
        return b' ' * amount


class StreamingTests(unittest.TestCase):
    def test_actual_cap(self):
        for length in (BYTE_LIMIT, BYTE_LIMIT+1):
            source = GeneratedBytes(length)
            reader = LimitedReader(source)
            buffer = bytearray(BLOCK_SIZE)
            if length == BYTE_LIMIT:
                while reader.readinto(buffer):
                    pass
                self.assertEqual(reader.byte_count, BYTE_LIMIT)
            else:
                with self.assertRaisesRegex(ValueError, 'BYTE_BUDGET_EXCEEDED'):
                    while reader.readinto(buffer):
                        pass
            self.assertLessEqual(source.maximum_request, BLOCK_SIZE)

    def test_csv_multiblock(self):
        body = (b'"multiline\r\nvalue",0\r\n' * 60000)
        original = b'first,second\r\n' + body
        digest = hashlib.sha256(original).hexdigest()
        receipt = stream_header(io.BytesIO(original), digest, MAPPINGS)
        self.assertGreater(len(original), 1_048_576)
        self.assertEqual(receipt['record_count'], 60000)
        self.assertEqual(receipt['reconstructed_sha256'], digest)
        self.assertEqual(receipt['candidate_projection_sha256'], hashlib.sha256(b'first_value,second_value\r\n'+body).hexdigest())
        with self.assertRaisesRegex(ValueError, 'BYTE_BUDGET_EXCEEDED'):
            stream_header(io.BytesIO(original), digest, MAPPINGS, len(original)-1)

    def test_csv_reject_malformed(self):
        for body in (b'"unclosed,0', b'one,two,three\n', b'\xff,0\n'):
            source = b'first,second\n'+body
            with self.subTest(body=body), self.assertRaises((ValueError, UnicodeError, __import__('csv').Error)):
                stream_header(io.BytesIO(source), hashlib.sha256(source).hexdigest(), MAPPINGS)

    def test_json_multiblock(self):
        source = b'['+b'{"field":"\\u00e9","other":null},'*40000+b'{"field":"hello","other":false}]'
        self.assertGreater(len(source), 1_048_576)
        receipt = stream_structure(io.BytesIO(source), len(source))
        self.assertEqual(receipt['native_null_occurrences'], 40000)
        self.assertEqual(receipt['short_string_candidates'], 40000)
        self.assertEqual(receipt['field_path_count'], 2)
        self.assertEqual(receipt['source_sha256'], hashlib.sha256(source).hexdigest())
        with self.assertRaisesRegex(ValueError, 'BYTE_BUDGET_EXCEEDED'):
            stream_structure(io.BytesIO(source), len(source)-1)

    def test_json_rejections(self):
        for source in (b'{}x', b'[1,]', b'{"x":0,"\\u0078":1}', b'01', b'NaN', b'{"x":"\\q"}', b'['*130+b']'*130, b'{"x":', b'1e', b'"\xff"'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                stream_structure(io.BytesIO(source))

    def test_utf8_block_boundary(self):
        source = b' '* (BLOCK_SIZE-2) + '"é"'.encode('utf-8')
        receipt = stream_structure(io.BytesIO(source))
        self.assertEqual(receipt['short_string_candidates'], 1)
        self.assertEqual(receipt['source_byte_count'], len(source))

    def test_json_reference(self):
        from standalone import structured_receipt
        from qualify_representation import inventory_structure
        from collections import Counter
        sample = {'a':[{'hello':None},{'hello':'abc','other':False}], 'b':{'nested':[1, -1.2e+4, 'abcdef']}}
        keys, values = Counter(), Counter()
        inventory_structure(sample, (), keys, values)
        receipt = structured_receipt(json.dumps(sample).encode())
        self.assertEqual(receipt['field_path_count'], len(keys))
        self.assertEqual(receipt['native_null_occurrences'], sum(count for (_,category),count in values.items() if category=='NATIVE_NULL'))
        self.assertEqual(receipt['short_string_candidates'], sum(count for (_,category),count in values.items() if category=='SHORT_STRING_CANDIDATE'))


if __name__ == '__main__':
    unittest.main()
