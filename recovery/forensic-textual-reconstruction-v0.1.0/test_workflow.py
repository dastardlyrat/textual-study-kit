import tempfile,unittest,sqlite3,contextlib,io,json
from pathlib import Path
from forensic_text import run,markers
from validate_corpus import verify
class Workflow(unittest.TestCase):
 def test_marker_ambiguity(self):
  self.assertIn('SW.DET',markers('that')[0]);self.assertIn('SW.SUB',markers('that')[0]);self.assertIn('SW.NEG',markers("don't")[0]);self.assertEqual(markers("Go'ba'dan")[2],'INTERNAL_APOSTROPHE_UNRESOLVED');self.assertEqual(markers('Player')[3],1)
 def test_round_trip_and_corruption(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);source=p/'fixture.md';source.write_bytes(b'#### Page 23\r\n\r\n## FIXTURE\r\n**`{"}`** You can\'t see Go\'ba\'dan.\r\n**`{!}`** If the Player has not **`{K}`** Knowledge then **`{->}`** [The Keep](#the-keep)\r\n- Wait. **`{->}`** [The Keep](#the-keep)\r\n')
   out=p/'out'
   with contextlib.redirect_stdout(io.StringIO()):run(source,out)
   checks=verify(source,out);self.assertTrue(all(checks.values()),checks)
   db=sqlite3.connect(out/'corpus.sqlite');self.assertEqual(db.execute("SELECT count(*) FROM word WHERE surface=?",("Go'ba'dan",)).fetchone()[0],1);self.assertEqual(db.execute("SELECT count(*) FROM word WHERE normalized='keep'").fetchone()[0],2);self.assertEqual(db.execute("SELECT count(*) FROM segment WHERE kind='anchor'").fetchone()[0],2)
   db.execute("UPDATE segment SET raw='X' WHERE id=(SELECT min(id) FROM segment)");db.commit();db.close();bad=verify(source,out);self.assertFalse(bad['source_partition']);self.assertFalse(bad['source_digest'])
 def test_source_refusal(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);src=p/'source';src.write_bytes(b'abc');out=p/'out';out.mkdir();(out/'corpus.sqlite').write_bytes(b'keep')
   with self.assertRaises(FileExistsError):run(src,out)
   self.assertEqual((out/'corpus.sqlite').read_bytes(),b'keep')
if __name__=='__main__':unittest.main(verbosity=2)
