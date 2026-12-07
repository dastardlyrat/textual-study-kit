#!/usr/bin/env python3
"""Independent, stdlib-only verification of source and derivative ledgers."""
import argparse, collections, csv, hashlib, json, sqlite3
from pathlib import Path

def verify(source, results):
    original=source.read_bytes(); f=json.loads((results/'fingerprint.json').read_text())
    db=sqlite3.connect((results/'corpus.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
    checks={}; pos=0; h=hashlib.sha256(); exact=True; segment_counts=collections.Counter()
    for kind,start,end,raw in db.execute('SELECT kind,start_byte,end_byte,raw FROM segment ORDER BY id'):
        payload=raw.encode('utf-8'); exact &= start==pos and end==pos+len(payload) and original[start:end]==payload
        h.update(payload);pos=end;segment_counts[kind]+=1
    checks['source_partition']=bool(exact and pos==len(original))
    checks['source_digest']=h.hexdigest()==hashlib.sha256(original).hexdigest()==f['source']['sha256']
    checks['segment_counts']=sum(segment_counts.values())==f['coverage']['segments'] and segment_counts['word']==f['coverage']['words'] and segment_counts['symbol']==f['coverage']['symbols'] and segment_counts['anchor']==f['coverage']['anchors']
    checks['word_segment_bijection']=db.execute("SELECT count(*) FROM segment s LEFT JOIN word w ON w.segment_id=s.id WHERE (s.kind='word' AND (w.id IS NULL OR w.surface!=s.raw)) OR (s.kind!='word' AND w.id IS NOT NULL)").fetchone()[0]==0
    checks['word_annotations']=db.execute("SELECT count(*) FROM word WHERE markers='' OR stop_lists='' OR surface='' OR normalized='' OR markers IS NULL OR stop_lists IS NULL").fetchone()[0]==0
    counts=dict(db.execute('SELECT normalized,count(*) FROM word GROUP BY normalized'))
    with (results/'compendium.csv').open(newline='',encoding='utf-8') as fcsv:
        rows=list(csv.DictReader(fcsv))
    checks['compendium_agreement']=len(rows)==len(counts) and {r['normalized']:int(r['count']) for r in rows}==counts
    with (results/'occurrences.csv').open(newline='',encoding='utf-8') as fcsv:
        rows=csv.DictReader(fcsv); n=0; match=True
        cur=db.execute('SELECT id,surface,markers,prev_id,next_id,stream FROM word ORDER BY id')
        for row in rows:
            expected=cur.fetchone();n+=1
            match &= expected==(int(row['id']),row['surface'],row['markers'],int(row['prev_id']),int(row['next_id']),row['stream'])
        checks['occurrence_csv_agreement']=bool(match and n==sum(counts.values()) and cur.fetchone() is None)
    checks['neighbor_edges']=db.execute('''SELECT count(*) FROM word w LEFT JOIN word p ON p.id=w.prev_id LEFT JOIN word n ON n.id=w.next_id WHERE (w.prev_id!=0 AND (p.id IS NULL OR p.next_id!=w.id OR p.stream!=w.stream OR p.block!=w.block OR p.markers!=w.prev_markers OR p.id>=w.id)) OR (w.next_id!=0 AND (n.id IS NULL OR n.prev_id!=w.id OR n.stream!=w.stream OR n.block!=w.block OR n.markers!=w.next_markers OR n.id<=w.id))''').fetchone()[0]==0
    checks['grammar_count']=db.execute('SELECT count(*) FROM grammar').fetchone()[0]==f['coverage']['grammar_candidate_words']
    checks['rhythm_count']=db.execute('SELECT count(*) FROM rhythm').fetchone()[0]==sum(counts.values())
    checks['stream_count_conservation']=sum(v['tokens'] for v in f['streams'].values())==sum(counts.values())
    checks['sqlite_integrity']=db.execute('PRAGMA integrity_check').fetchone()[0]=='ok';db.close()
    return checks
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('results',type=Path);a=p.parse_args();c=verify(a.source,a.results);print(json.dumps(c,indent=2));raise SystemExit(0 if all(c.values()) else 1)
