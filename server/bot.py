"""GitHub Actions-only worker. No student data is written to Git, artifacts or logs."""
import base64, hashlib, json, os, re, sys, unicodedata, uuid
from datetime import datetime, timezone, timedelta, date
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from pdf import build_pdf, PDFLayoutError

MAX_BYTES=20000
CODE=re.compile(r'^[a-f0-9]{32}$')
LIMITS={'firstName':60,'lastName':60,'parentFirst':60,'parentLast':60,'parentRelation':30,'birthDate':10,'grade':3,'parentPhone':24,'studentPhone':24,'otherInterests':120,'skills':300,'subjects':180,'clubs':220,'essay':1500}
INTERESTS={'Dasturlash','Matematika','Robototexnika','Sun’iy intellekt','Veb-saytlar','Mobil ilovalar','Telegram botlar','Ingliz tili','Mantiqiy masalalar','Dizayn','Desktop dasturlar','Chrome kengaytmalari','Algoritmlar'}
CONSENTS=('parentConsent','rulesConsent','privacyConsent')
class Invalid(ValueError): pass
class RemoteError(Exception): pass

def validate_package(raw):
    if not isinstance(raw,dict) or type(raw.get('version')) is not int or raw['version']!=1 or not isinstance(raw.get('code'),str) or not CODE.fullmatch(raw['code']) or not isinstance(raw.get('data'),dict):raise Invalid('Ariza fayli noto‘g‘ri. Portal orqali yangi fayl oling.')
    data=raw['data']; d={}
    for k,n in LIMITS.items():
        v=data.get(k,'')
        if not isinstance(v,str):raise Invalid('Arizada noto‘g‘ri maydon mavjud.')
        v=unicodedata.normalize('NFC',v).replace('\r\n','\n').replace('\r','\n').strip()
        if len(v.encode('utf-16-le',errors='surrogatepass'))//2>n or any((ord(c)<32 and c not in '\n\t') or ord(c)==127 or unicodedata.category(c) in ('Cs','Cf') for c in v):raise Invalid('Arizada juda uzun yoki noto‘g‘ri belgili maydon mavjud.')
        # PDF font supports Uzbek Latin and Cyrillic; avoid missing-glyph boxes.
        if any(not (c in '\n\t' or 32<=ord(c)<=126 or 0xa0<=ord(c)<=0x2ff or 0x300<=ord(c)<=0x52f or 0x2000<=ord(c)<=0x206f) for c in v):raise Invalid('Lotin yoki kirill yozuvi va oddiy tinish belgilaridan foydalaning.')
        d[k]=v
    for k in ('firstName','lastName','parentFirst','parentLast'):
        v=d[k]
        if len(v)<2 or not any(c.isalpha() for c in v) or any(not(c.isalpha() or unicodedata.category(c).startswith('M') or c in "- .’‘'ʻʼ") for c in v):raise Invalid('Ism va familiyani tekshiring.')
    if d['parentRelation'] not in ('Ota','Ona','Qonuniy vasiy') or d['grade'] not in ('8-A','8-B','8-D','9-A','9-B','9-D'):raise Invalid('Sinf yoki vasiy ma’lumoti noto‘g‘ri.')
    try:
        b=date.fromisoformat(d['birthDate']);assert b.isoformat()==d['birthDate'] and date(2000,1,1)<=b<=date.today()
    except (ValueError,AssertionError):raise Invalid('Tug‘ilgan sanani tekshiring.')
    for k in ('parentPhone','studentPhone'):
        d[k]=re.sub(r'[\s()-]','',d[k]);
        if (k=='parentPhone' or d[k]) and not re.fullmatch(r'\+998[0-9]{9}',d[k]):raise Invalid('Telefon raqamini tekshiring.')
    if d['studentPhone'] and d['studentPhone']==d['parentPhone']:raise Invalid('Ota-ona telefoni alohida bo‘lishi kerak.')
    ints=data.get('interests');
    if not isinstance(ints,list) or len(ints)>len(INTERESTS) or any(not isinstance(x,str) or x not in INTERESTS for x in ints):raise Invalid('Qiziqishlarni tekshiring.')
    d['interests']=list(dict.fromkeys(ints))
    if not ints and not d['otherInterests']:raise Invalid('Qiziqishlarni kiriting.')
    if any(len(d[k])<2 for k in ('skills','subjects','clubs')) or len(d['essay'].split())<30:raise Invalid('Bilim, fanlar, to‘garak va kamida 30 so‘zli inshoni to‘ldiring.')
    if any(data.get(k) is not True for k in CONSENTS):raise Invalid('Ota-ona roziligi va barcha tasdiqlar majburiy.')
    d.update({k:True for k in CONSENTS});return raw['code'],d

def request(url, data=None, headers=None, method=None, limit=2_000_000):
    try:
        with urlopen(Request(url,data=data,headers=headers or {},method=method),timeout=25) as r:
            b=r.read(limit+1)
            if len(b)>limit:raise RemoteError('Response too large')
            return b
    except Exception:raise RemoteError('Remote request failed') from None

def json_bytes(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).encode('utf-8')
class Telegram:
    def __init__(self,token):self.token=token;self.base='https://api.telegram.org/bot'+token+'/'
    def call(self,method,params=None):
        result=json.loads(request(self.base+method,json_bytes(params or {}),{'Content-Type':'application/json'}))
        if not result.get('ok'):raise RemoteError('Telegram rejected request')
        return result['result']
    def say(self,chat,text):
        # An applicant may block the bot after submitting. A notification failure
        # must not hold up the entire polling queue or cause a duplicate PDF.
        try:return self.call('sendMessage',{'chat_id':chat,'text':text,'link_preview_options':{'is_disabled':True}})
        except RemoteError:return None
    def download(self,doc):
        file=self.call('getFile',{'file_id':doc['file_id']});path=file.get('file_path','')
        if not re.fullmatch(r'[A-Za-z0-9_./-]+',path) or '..' in path:raise RemoteError('Invalid file path')
        return request('https://api.telegram.org/file/bot'+self.token+'/'+path,limit=MAX_BYTES)
    def send_pdf(self,admin,pdf,receipt):
        boundary='----'+uuid.uuid4().hex
        parts=[]
        for name,val in [('chat_id',str(admin)),('caption','Yangi shogirdlik arizasi · '+receipt+'\nMaxfiy. Faqat tanlov uchun.')]:parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{val}\r\n'.encode())
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{receipt}.pdf"\r\nContent-Type: application/pdf\r\n\r\n'.encode()+pdf+b'\r\n');parts.append(f'--{boundary}--\r\n'.encode())
        r=json.loads(request(self.base+'sendDocument',b''.join(parts),{'Content-Type':'multipart/form-data; boundary='+boundary}))
        if not r.get('ok'):raise RemoteError('PDF delivery rejected')
        return r['result']

class Registry:
    """Opaque codes and document hashes only. No student data, chat IDs or files."""
    def __init__(self,repo,token,sha):
        self.base='https://api.github.com/repos/'+repo+'/';self.headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Content-Type':'application/json'};self.sha=sha;self.file_sha=None;self.records={}
    def api(self,path,method='GET',data=None,optional=False):
        try:
            with urlopen(Request(self.base+path,data=json_bytes(data) if data is not None else None,headers=self.headers,method=method),timeout=25) as r:return json.load(r)
        except HTTPError as e:
            if optional and e.code==404:return None
            raise RemoteError('Registry API failed') from None
        except Exception:raise RemoteError('Registry API failed') from None
    def load(self):
        if self.api('git/ref/heads/shogirdlik-registry',optional=True) is None:self.api('git/refs','POST',{'ref':'refs/heads/shogirdlik-registry','sha':self.sha})
        r=self.api('contents/registry.json?ref=shogirdlik-registry',optional=True)
        if r:self.file_sha=r['sha'];self.records=json.loads(base64.b64decode(r['content']))['records']
    def save(self):
        payload={'message':'Update anonymous application registry','content':base64.b64encode(json_bytes({'records':self.records})).decode(),'branch':'shogirdlik-registry'}
        if self.file_sha:payload['sha']=self.file_sha
        r=self.api('contents/registry.json','PUT',payload);self.file_sha=r['content']['sha']


def handle(msg,tg,registry,admin,base):
    chat=msg.get('chat',{});cid=chat.get('id')
    if chat.get('type')!='private' or not isinstance(cid,int):return
    text=msg.get('text','')
    if isinstance(text,str) and cid==admin and text.startswith(('/confirm ','/reset ')):
        parts=text.split(maxsplit=1)
        if len(parts)!=2:tg.say(cid,'Ariza kodini kiriting.');return
        cmd,code=parts;code=code.strip().lower();r=registry.records.get(code)
        if not r or r['status']!='pending':tg.say(cid,'Faqat noaniq (pending) ariza kodini kiriting.');return
        if cmd=='/confirm':r['status']='confirmed'
        else:del registry.records[code]
        registry.save();tg.say(cid,'Holat yangilandi.');return
    if 'document' not in msg:
        if isinstance(text,str) and text.startswith('/start'):tg.say(cid,'Shogirdlik portalida arizani ota-onangiz bilan to‘ldiring: '+base+'register/\nYuklangan .json faylni shu botga hujjat sifatida yuboring. Tasdiq kechikishi mumkin.')
        return
    doc=msg['document']
    if not isinstance(doc,dict) or not isinstance(doc.get('file_name'),str) or not isinstance(doc.get('file_id'),str) or type(doc.get('file_size')) is not int or not re.fullmatch(r'shogirdlik-[a-f0-9]{32}\.json',doc['file_name']) or not 0<doc['file_size']<=MAX_BYTES:tg.say(cid,'Faqat portal yaratgan shogirdlik-….json faylini yuboring.');return
    try:
        raw=json.loads(tg.download(doc));code,data=validate_package(raw)
        if doc['file_name']!='shogirdlik-'+code+'.json':raise Invalid('Fayl nomi o‘zgargan. Portal orqali qayta oling.')
    except RemoteError:tg.say(cid,'Faylni o‘qib bo‘lmadi. Arizani hujjat sifatida qayta yuboring.');return
    except (Invalid,ValueError,UnicodeError,RecursionError) as e:tg.say(cid,str(e) if isinstance(e,Invalid) else 'Fayl formati noto‘g‘ri. Portal orqali yangi fayl oling.');return
    url=base+'verify/?code='+code;receipt='SH-'+code[:12].upper()
    if code in registry.records:
        r=registry.records[code];tg.say(cid,('Ariza avval ustozga yuborilgan.' if r['status']=='confirmed' else 'Ariza holati noaniq. Ustozga murojaat qiling.')+'\n'+url);return
    now=datetime.now(timezone(timedelta(hours=5)))
    try:pdf=build_pdf(data,receipt,now,url)
    except PDFLayoutError:tg.say(cid,'Ariza bir sahifaga sig‘madi. Uzun javoblarni qisqartirib, yangi fayl yuboring.');return
    # Reserve before calling Telegram: never auto-send a possibly delivered PDF again.
    registry.records[code]={'receipt':receipt,'submitted':now.isoformat(),'status':'pending','pdf_hash':hashlib.sha256(pdf).hexdigest()};registry.save()
    try:tg.send_pdf(admin,pdf,receipt)
    except RemoteError:
        tg.say(cid,'Yuborish holati noaniq. Ustozga ariza kodini ayting: '+code);return
    registry.records[code]['status']='confirmed';registry.save()
    tg.say(cid,'Arizangiz ustozga PDF shaklida yuborildi. Bu shogirdlikka qabul qilinganlik emas.\n'+receipt+'\n'+url+'\nImtihon: https://t.me/matematika_029')

def run():
    token=os.environ['TELEGRAM_TOKEN'];admin=int(os.environ['TELEGRAM_USER_ID']);base=os.environ['PAGES_URL'].rstrip('/')+'/'
    p=urlsplit(base)
    if p.scheme!='https' or not p.netloc or p.query or p.fragment or len(base)>220 or admin<=0 or not re.fullmatch(r'[0-9]+:[A-Za-z0-9_-]+',token):raise ValueError('Configuration invalid')
    tg=Telegram(token);registry=Registry(os.environ['GITHUB_REPOSITORY'],os.environ['GH_TOKEN'],os.environ['GITHUB_SHA']);registry.load()
    bot=tg.call('getMe');username=bot.get('username','')
    if not re.fullmatch(r'[A-Za-z0-9_]{5,32}',username):raise ValueError('Bot username invalid')
    if tg.call('getWebhookInfo').get('url'):raise ValueError('Bot webhook configured; remove it manually before using polling')
    # No concurrent getUpdates. Acknowledge only after handling each message.
    offset=None;counts={}; processed=0
    for _ in range(3):
        args={'limit':20,'timeout':0,'allowed_updates':['message']}
        if offset is not None:args['offset']=offset
        updates=tg.call('getUpdates',args)
        if not updates:break
        for u in updates:
            msg=u.get('message',{});cid=msg.get('chat',{}).get('id')
            if cid is not None and counts.get(cid,0)<5:
                handle(msg,tg,registry,admin,base);counts[cid]=counts.get(cid,0)+1
            elif cid is not None and counts.get(cid)==5 and msg.get('chat',{}).get('type')=='private':
                tg.say(cid,'Juda ko‘p xabar. Keyingi tekshiruvdan so‘ng ariza faylini qayta yuboring.');counts[cid]=6
            offset=u['update_id']+1;processed+=1
            # Offset acknowledgement can return next updates; do not consume them here.
        if offset is not None:tg.call('getUpdates',{'offset':offset,'limit':1,'timeout':0,'allowed_updates':['message']})
    snapshot={'records':registry.records};config={'username':username}
    Path('public/registry.json').write_bytes(json_bytes(snapshot));Path('public/bot-config.json').write_bytes(json_bytes(config))
    changed=True
    try:
        old=json.loads(request(base+'registry.json',limit=2_000_000));oldcfg=json.loads(request(base+'bot-config.json',limit=10000));changed=old!=snapshot or oldcfg!=config
    except Exception:pass
    with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('changed='+str(changed).lower()+'\n')
    print('Telegram batch processed:',processed,'; public registry refreshed.')

if __name__=='__main__':
    try:run()
    except Exception:
        print('Bot worker failed. Check bot token, private chat ID, webhook, GitHub permissions and network. No private data logged.',file=sys.stderr);sys.exit(1)
