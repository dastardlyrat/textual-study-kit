import hashlib
import random
import unittest
from textual_evidence import register_text, EvidenceRefused, COMPLETE_PROFILE, LITERARY_PROFILE

SOURCE_BYTES = b'The lantern glowed. The wind rose.\n[Instruction: Record the result.]\n'

def independent_words(source_bytes):
    records = []
    start_byte = -1
    for position, character in enumerate(source_bytes + b' '):
        letter = 65 <= character <= 90 or 97 <= character <= 122
        if letter and start_byte == -1:
            start_byte = position
        if not letter and start_byte != -1:
            records.append((start_byte, position, source_bytes[start_byte:position].decode('ascii')))
            start_byte = -1
    return records

class EvidenceTests(unittest.TestCase):
    def register(self, source_bytes, spans, **budgets):
        return register_text(source_bytes, spans, **({'byte_budget':10000,'record_budget':10000}|budgets))
    def test_pinned_study(self):
        boundary = SOURCE_BYTES.index(b'[')
        result = self.register(SOURCE_BYTES, [(0,boundary,'LITERARY_PROSE'),(boundary,len(SOURCE_BYTES),'NONPROSE')])
        self.assertEqual(hashlib.sha1(b'blob '+str(len(SOURCE_BYTES)).encode()+b'\0'+SOURCE_BYTES).hexdigest(),'878ce0e5fbb66195715fb6b03c23e7d3656a8430')
        for profile, expected in [(COMPLETE_PROFILE,(10,8,7)),(LITERARY_PROFILE,(6,5,4))]:
            summary = result['profiles'][profile]
            self.assertEqual(tuple(summary[field] for field in ('word_occurrences','distinct_forms','hapax_forms')), expected)
        self.assertEqual(result['partition_counts'],{'LITERARY_PROSE':6,'NONPROSE':4,'UNRESOLVED':0})
        self.assertEqual(result['source_sha256'],hashlib.sha256(SOURCE_BYTES).hexdigest())
    def test_empty(self):
        self.assertEqual(self.register(b'',[])['occurrences'],[])
    def test_unresolved(self):
        result = self.register(b'word',[(0,4,'UNRESOLVED')])
        self.assertEqual(result['partition_counts']['UNRESOLVED'],1)
        self.assertEqual(result['profiles'][LITERARY_PROFILE]['word_occurrences'],0)
    def test_refusals(self):
        cases = [(b'abc',[] ,{}),(b'abc',[(1,3,'NONPROSE')],{}),(b'abc',[(0,2,'NONPROSE'),(1,3,'NONPROSE')],{}),
                 (b'abc',[(0,1,'NONPROSE'),(1,3,'LITERARY_PROSE')],{}),(b'abc',[(0,3,'UNKNOWN')],{}),
                 (b'abc',[(0,3,'NONPROSE')],{'byte_budget':2}),(b'abc',[(0,3,'NONPROSE')],{'record_budget':1}),
                 (b'\xff',[(0,1,'NONPROSE')],{}),('é'.encode(),[(0,1,'NONPROSE'),(1,2,'NONPROSE')],{}),
                 (b'a',[(False,1,'NONPROSE')],{}),(b'a',[(0,1,[])],{}),(b'a',[(0,1,'NONPROSE')],{'record_budget':True})]
        for source_bytes, spans, budgets in cases:
            with self.subTest(source_bytes=source_bytes,spans=spans,budgets=budgets):
                with self.assertRaises(EvidenceRefused): self.register(source_bytes,spans,**budgets)
    def test_unicode_coordinate(self):
        source_bytes='é A\r\nB'.encode()
        result=self.register(source_bytes,[(0,len(source_bytes),'LITERARY_PROSE')])
        self.assertEqual([(record['start_byte'],record['end_byte']) for record in result['occurrences']],[(3,4),(6,7)])
    def test_deterministic_hammer(self):
        generator=random.Random(72941)
        for iteration in range(1000):
            source_bytes=bytes(generator.choice(b'AbZxy 09\r\n[]!') for index in range(generator.randrange(101)))
            expected=independent_words(source_bytes)
            spans=[(0,len(source_bytes),'LITERARY_PROSE')] if source_bytes else []
            result=self.register(source_bytes,spans)
            observed=[(record['start_byte'],record['end_byte'],record['surface_form']) for record in result['occurrences']]
            self.assertEqual(observed,expected)
            self.assertEqual(result,self.register(source_bytes,spans))
            self.assertEqual(sum(result['partition_counts'].values()),len(expected))

if __name__=='__main__': unittest.main()
