import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from src.research_core import FREEZE, claim, digest, dump, resolve, transcript_kind, validate_review
from src.research_worker import convert, prepare
from src.analysis_receipts import save_receipt


class ResearchCoreTest(unittest.TestCase):
    def test_video_receipt_preserves_output_without_completion_credit(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);response={'relevant':False,'visual_notes':['observed unrelated scene']}
            relative=save_receipt(root,'abcdefghijk',response)
            first=(root/relative).read_bytes()
            self.assertEqual(save_receipt(root,'abcdefghijk',response),relative)
            self.assertEqual((root/relative).read_bytes(),first)
            record=json.loads(first)
            self.assertEqual(record['response'],response)
            self.assertEqual(record['analysis_credit'],0)
            with self.assertRaises(ValueError): save_receipt(root,'../escape',response)

    def test_description_cannot_become_speech_by_label(self):
        text = 'Long description ' * 100
        for source in ('transcript', 'whisper', 'description', ''):
            self.assertEqual(transcript_kind({'description':text,'transcript':text,'transcript_source':source}), 'fallback')
        self.assertEqual(transcript_kind({'transcript':'short intro','transcript_source':'transcript'}),'fragment')
        self.assertEqual(transcript_kind({'transcript':'speech '*100,'transcript_source':'unknown'}),'unverified_transcript')

    def test_frozen_locator_handles_slashes_and_array_indices(self):
        class Store:
            def get(self,path):
                return {'feeds':{'publisher/blog':{'url':'https://example.org'}}} if 'feeds_health' in path else {'items':[{'title':'one'}]}
        self.assertEqual(resolve(Store(),'feeds_health/feeds/publisher/blog/url')[1],'https://example.org')
        self.assertEqual(resolve(Store(),'social_intake/items/0/title')[1],'one')

    def fixture(self,kind='transcript_candidate'):
        body={'transcript':'An actual source statement with enough characters to quote.'}
        e={'revision':FREEZE,'locator':'processed/abcdefghijk.json','sha256':digest(dump(body)),'kind':kind,'body':body}
        d={'id':'yt:abcdefghijk','category':'yt','finding_count':0,'evidence':[e]}
        row={'id':d['id'],'decision':'review','analyst_finding':'A concrete assessment of the actual source statement.',
             'use_when':'Use this as a test of exact source grounding.', 'limitations':'It does not establish any publisher readiness.',
             'field':'transcript','quote':body['transcript']}
        return d,convert(row,e)

    def test_later_review_cannot_borrow_frozen_credit(self):
        d,r=self.fixture()
        d['cohort']='subsequent'
        d['evidence'][0]['revision']='a'*40
        with patch('src.research_core.subject_detail',return_value=d):
            with self.assertRaises(ValueError): validate_review(None,r)
            r['snapshot_revision']='a'*40
            r.pop('frozen_revision')
            with self.assertRaises(ValueError): validate_review(None,r)
            r['anchors'][0]['revision']='a'*40
            self.assertTrue(validate_review(None,r))

    def test_hash_and_exact_quote_are_required(self):
        d,r=self.fixture()
        with patch('src.research_core.subject_detail',return_value=d):
            self.assertTrue(validate_review(None,r))
            r['anchors'][0]['quote']='A fabricated quotation that is long enough.'
            with self.assertRaises(ValueError): validate_review(None,r)
            r['anchors'][0]['quote']=d['evidence'][0]['body']['transcript']
            r['anchors'][0]['sha256']='0'*64
            with self.assertRaises(ValueError): validate_review(None,r)

    def test_no_metadata_video_or_readiness_credit(self):
        d,r=self.fixture('fallback')
        with patch('src.research_core.subject_detail',return_value=d):
            with self.assertRaises(ValueError): validate_review(None,r)
        d,r=self.fixture();r['readiness_credit']=1
        with patch('src.research_core.subject_detail',return_value=d):
            with self.assertRaises(ValueError): validate_review(None,r)

    def test_existing_finding_cannot_be_counted_twice(self):
        d,r=self.fixture();d['finding_count']=1
        with patch('src.research_core.subject_detail',return_value=d):
            with self.assertRaises(ValueError): validate_review(None,r)

    def test_worker_does_not_truncate_large_sources(self):
        d,r=self.fixture();d['evidence'][0]['body']['transcript']='x'*30001
        self.assertIsNone(prepare(d))

    def test_claims_do_not_overlap_and_expire(self):
        with tempfile.TemporaryDirectory() as td:
            a=sqlite3.connect(Path(td)/'db');b=sqlite3.connect(Path(td)/'db')
            a.executescript('CREATE TABLE subjects(id TEXT,queue TEXT,finding_count INTEGER); CREATE TABLE leases(subject TEXT PRIMARY KEY,owner TEXT,expires REAL);')
            a.executemany('INSERT INTO subjects VALUES(?,?,?)',[('a','q',0),('b','q',0),('c','q',1)])
            a.commit()
            with patch('src.research_core.subject_detail',side_effect=lambda db,s:s):
                self.assertEqual(claim(a,'q',1,'first'),['a'])
                self.assertEqual(claim(b,'q',2,'second'),['b'])
                a.execute('UPDATE leases SET expires=0');a.commit()
                self.assertEqual(claim(b,'q',2,'third'),['a','b'])
            a.close();b.close()


if __name__ == '__main__': unittest.main()
