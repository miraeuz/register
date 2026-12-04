import json, sys, unittest, copy, hashlib, re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'server'))
from bot import validate_package, handle, Invalid, RemoteError, Telegram
from pdf import build_pdf, PDFLayoutError
BASE='https://example.github.io/shogirdlik/'
CODE='0123456789abcdef0123456789abcdef'
SAMPLE=json.loads((Path(__file__).parent/'sample.json').read_text());SAMPLE.pop('requestId',None)
def pack():return {'version':1,'code':CODE,'data':copy.deepcopy(SAMPLE)}
class FakeRegistry:
 def __init__(self):self.records={};self.saves=0
 def save(self):self.saves+=1
class FakeTelegram:
 def __init__(self,raw=None,fail=False):self.raw=raw or pack();self.fail=fail;self.pdfs=[];self.messages=[]
 def download(self,doc):return json.dumps(self.raw).encode()
 def send_pdf(self,admin,pdf,receipt):
  if self.fail:raise RemoteError('Simulated failure')
  self.pdfs.append((admin,pdf,receipt))
 def say(self,cid,text):self.messages.append((cid,text))
def message():return {'chat':{'id':123,'type':'private'},'document':{'file_name':'shogirdlik-'+CODE+'.json','file_size':1000,'file_id':'fake'}}
class WorkerTests(unittest.TestCase):
 def test_valid(self):
  code,data=validate_package(pack());self.assertEqual(code,CODE);self.assertEqual(data['parentPhone'],'+998900000000')
 def test_required(self):
  for key,value in [('parentPhone',''),('parentConsent',False),('grade','7-A'),('birthDate','2012-02-31'),('essay','Short'),('firstName','123'),('skills','<invalid>\x00')]:
   with self.subTest(key=key):
    p=pack();p['data'][key]=value
    with self.assertRaises(Invalid):validate_package(p)
 def test_utf(self):
  p=pack();p['data']['firstName']='Gʻayrat';p['data']['skills']='Python va Ўзбек тили';validate_package(p)
 def test_invalid_package(self):
  for p in [[],{}, {'version':True,'code':CODE,'data':SAMPLE}, {'version':1,'code':'../test','data':SAMPLE}]:
   with self.assertRaises(Invalid):validate_package(p)
 def test_pdf_and_duplicate(self):
  r=FakeRegistry();t=FakeTelegram();handle(message(),t,r,999,BASE);self.assertEqual(len(t.pdfs),1);pdf=t.pdfs[0][1];self.assertTrue(pdf.startswith(b'%PDF'));self.assertEqual(len(re.findall(rb'/Type\s*/Page\b',pdf)),1);self.assertEqual(r.records[CODE]['pdf_hash'],hashlib.sha256(pdf).hexdigest());self.assertEqual(r.records[CODE]['status'],'confirmed');self.assertNotIn('parentPhone',json.dumps(r.records));handle(message(),t,r,999,BASE);self.assertEqual(len(t.pdfs),1)
 def test_uncertain_no_double_send(self):
  r=FakeRegistry();t=FakeTelegram(fail=True);handle(message(),t,r,999,BASE);self.assertEqual(r.records[CODE]['status'],'pending');t.fail=False;handle(message(),t,r,999,BASE);self.assertEqual(len(t.pdfs),0);handle({'chat':{'id':999,'type':'private'},'text':'/reset '+CODE},t,r,999,BASE);self.assertNotIn(CODE,r.records);handle(message(),t,r,999,BASE);self.assertEqual(len(t.pdfs),1)
 def test_bad_file_and_group(self):
  r=FakeRegistry();t=FakeTelegram();m=message();m['document']['file_name']='other.pdf';handle(m,t,r,999,BASE);m=message();m['chat']['type']='group';handle(m,t,r,999,BASE);self.assertFalse(r.records);self.assertFalse(t.pdfs)
 def test_max_essay(self):
  p=pack();p['data']['essay']=('Men dasturlashni o‘rganaman. '*65)[:1500];code,d=validate_package(p);pdf=build_pdf(d,'SH-'+code[:12].upper(),verify_url=BASE+'verify/?code='+code);self.assertEqual(len(re.findall(rb'/Type\s*/Page\b',pdf)),1)
 def test_oversize_layout(self):
  p=pack();p['data']['essay']='\n'.join(['Salom']*100);code,d=validate_package(p)
  with self.assertRaises(PDFLayoutError):build_pdf(d,'SH-'+code[:12].upper(),verify_url=BASE+'verify/?code='+code)
 def test_malformed_metadata_and_admin_command(self):
  r=FakeRegistry();t=FakeTelegram();m=message();m['document']['file_size']='1000';handle(m,t,r,999,BASE);self.assertFalse(r.records)
  handle({'chat':{'id':999,'type':'private'},'text':'/confirm   '},t,r,999,BASE);self.assertTrue(t.messages)
 def test_download_failure_can_be_retried(self):
  r=FakeRegistry();t=FakeTelegram()
  def fail(doc):raise RemoteError('Unavailable')
  t.download=fail;handle(message(),t,r,999,BASE);self.assertFalse(r.records);self.assertFalse(t.pdfs);self.assertIn('qayta yuboring',t.messages[-1][1])
 def test_deep_invalid_json_rejected(self):
  r=FakeRegistry();t=FakeTelegram();t.download=lambda doc: ('['*1500+']'*1500).encode();handle(message(),t,r,999,BASE);self.assertFalse(r.records);self.assertFalse(t.pdfs)
 def test_notification_failure_does_not_stop_worker(self):
  tg=Telegram('test')
  def fail(*args):raise RemoteError('Blocked')
  tg.call=fail;self.assertIsNone(tg.say(123,'Test'))
if __name__=='__main__':unittest.main()
