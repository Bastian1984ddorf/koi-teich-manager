import os, json, threading, time, urllib.request, urllib.error, math, uuid, csv, io, re
from pathlib import Path
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
ADDON=os.getenv('KOI_ADDON')=='1'; ROOT=Path(__file__).parent
DATA=Path(os.getenv('KOI_DATA','/data' if ADDON else str(ROOT/'data'))); DATA.mkdir(parents=True,exist_ok=True)
DB=DATA/'pond.json'; LOCK=threading.RLock()
KEYS={'temp':'°C','ph':'pH','kh':'°dKH','gh':'°dGH','nh4':'mg/L','nh3':'mg/L','no2':'mg/L','no3':'mg/L','o2':'mg/L','po4':'mg/L','salt':'g/L','ec':'µS/cm'}
COLS=('readings','fish','logs','tasks')
def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def defaults(): return {'version':1,'settings':{'name':'Mein Koiteich','volume':0,'mapping':{},'limits':{},'interval':0,'camera':'','camera_interval':10,'references':True},'readings':[],'fish':[],'logs':[],'tasks':[],'sync':{'last':None,'error':None}}
def read():
    if not DB.exists(): return defaults()
    d=json.loads(DB.read_text('utf-8')); d['settings']={**defaults()['settings'],**d['settings']}; return d
def save(d):
    t=DB.with_suffix('.tmp'); t.write_text(json.dumps(d,ensure_ascii=False,allow_nan=False),'utf-8'); os.replace(t,DB)
def number(v, minval=None):
    if isinstance(v,bool): raise ValueError('Ungültige Zahl')
    n=float(v)
    if not math.isfinite(n) or (minval is not None and n<minval): raise ValueError('Ungültige Zahl')
    return n
def st(v,n=2000):
    if not isinstance(v,str) or len(v)>n: raise ValueError('Ungültiger Text')
    return v.strip()
def date(v):
    v=st(v,60); x=datetime.fromisoformat(v.replace('Z','+00:00'))
    if x.tzinfo is None: raise ValueError('Zeit ohne Zeitzone')
    return x.astimezone(timezone.utc).isoformat(timespec='seconds')
def idval(v):
    v=st(v,80)
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',v): raise ValueError('Ungültige ID')
    return v
def optnum(v): return None if v in ('',None) else number(v,0)
def settings(s):
    interval=int(number(s.get('interval',0),0));
    if interval not in (0,15,30,60,180,360,1440): raise ValueError('Ungültiges Intervall')
    mp={}
    for k,v in s.get('mapping',{}).items():
        if k not in KEYS: continue
        v=st(v,200)
        if v and not re.fullmatch(r'(sensor|input_number|number)\.[a-z0-9_]+',v): raise ValueError('Ungültige Sensor-ID')
        if v: mp[k]=v
    limits={}
    for k,v in s.get('limits',{}).items():
        if k not in KEYS: continue
        lo=optnum(v.get('min')); hi=optnum(v.get('max'))
        if lo is not None and hi is not None and lo>hi: raise ValueError('Minimum größer als Maximum')
        if lo is not None or hi is not None: limits[k]={'min':lo,'max':hi}
    camera=st(s.get('camera',''),200)
    if camera and not re.fullmatch(r'camera\.[a-z0-9_]+',camera): raise ValueError('Ungültige Kamera-Entität (camera.… erwartet)')
    ci=int(number(s.get('camera_interval',10),0))
    if ci not in (5,10,15,30,60): raise ValueError('Ungültiges Kamera-Intervall')
    return {'camera':camera,'camera_interval':ci,'references':bool(s.get('references',True)),'name':st(s.get('name','Mein Koiteich'),100) or 'Mein Koiteich','volume':number(s.get('volume',0),0),'mapping':mp,'limits':limits,'interval':interval}
def photo_value(photo,limit=1500000):
    if not isinstance(photo,str) or len(photo)>limit or (photo and not re.fullmatch(r'data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+',photo)): raise ValueError('Ungültiges Foto oder Foto zu groß')
    return photo

def history_photos(items):
    if not isinstance(items,list) or len(items)>20: raise ValueError('Maximal 20 Verlaufsfotos pro Fisch')
    result=[]
    for item in items:
        photo=photo_value(item['photo'],500000)
        if not photo: raise ValueError('Foto fehlt')
        result.append({'id':idval(item['id']) if item.get('id') else uuid.uuid4().hex,'date':date(item['date']),'photo':photo,'note':st(item.get('note',''),500)})
    if len({x['id'] for x in result})!=len(result): raise ValueError('Doppelte Foto-ID')
    return result

def record(col,o):
    r={'id':idval(o['id']) if o.get('id') else uuid.uuid4().hex}
    if col=='readings':
        vals={k:number(v, None if k=='temp' else 0) for k,v in o.get('values',{}).items() if k in KEYS and v not in ('',None)}
        if not vals: raise ValueError('Mindestens einen Messwert eingeben')
        if 'ph' in vals and not 0<=vals['ph']<=14: raise ValueError('pH muss zwischen 0 und 14 liegen')
        r.update(date=date(o.get('date',now())),values=vals,note=st(o.get('note','')),source='HA' if o.get('source')=='HA' else 'Manuell')
    elif col=='fish':
        photo=photo_value(o.get('photo',''))
        r.update(name=st(o.get('name',''),100),variety=st(o.get('variety',''),100),length=optnum(o.get('length')),weight=optnum(o.get('weight')),sex=st(o.get('sex',''),30),status=st(o.get('status','Aktiv'),30),since=st(o.get('since',''),20),note=st(o.get('note','')),photo=photo,growth=[{'date':date(g['date']),'length':optnum(g.get('length')),'weight':optnum(g.get('weight'))} for g in o.get('growth',[])][-500:])
        r.update(breeder=st(o.get('breeder',''),100),dealer=st(o.get('dealer',''),100),origin=st(o.get('origin',''),100),hatch_year=optnum(o.get('hatch_year')),price=optnum(o.get('price')),photos=history_photos(o.get('photos',[])))
        if r['hatch_year'] is not None and (r['hatch_year']%1 or not 1900<=r['hatch_year']<=datetime.now().year): raise ValueError('Ungültiges Schlupfjahr')
        if not r['name']: raise ValueError('Name fehlt')
    elif col=='logs':
        r.update(date=date(o.get('date',now())),kind=st(o.get('kind',''),80),amount=optnum(o.get('amount')),unit=st(o.get('unit',''),20),note=st(o.get('note','')),fish=st(o.get('fish',''),100))
        if not r['kind']: raise ValueError('Kategorie fehlt')
    elif col=='tasks':
        r.update(title=st(o.get('title',''),150),due=st(o.get('due',''),10),note=st(o.get('note','')),done=bool(o.get('done',False)))
        if not r['title'] or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',r['due']): raise ValueError('Titel und Datum erforderlich')
        datetime.strptime(r['due'],'%Y-%m-%d')
    return r
def ha_connection():
    token=os.getenv('SUPERVISOR_TOKEN') if ADDON else os.getenv('HA_TOKEN'); base='http://supervisor/core/api' if ADDON else os.getenv('HA_URL','').rstrip('/')+'/api'
    if not token: raise ValueError('Keine HA-Verbindung im lokalen Testmodus konfiguriert')
    return base,token
def camera_image(entity):
    if not re.fullmatch(r'camera\.[a-z0-9_]+',entity): raise ValueError('Keine Kamera konfiguriert')
    base,token=ha_connection()
    req=urllib.request.Request(base+'/camera_proxy/'+entity,headers={'Authorization':'Bearer '+token,'Accept':'image/*'})
    try:
        with urllib.request.urlopen(req,timeout=12) as res:
            ctype=res.headers.get_content_type(); data=res.read(12_000_001)
    except urllib.error.HTTPError as e: raise ValueError('Kamera: HA meldet HTTP '+str(e.code)) from None
    except OSError: raise ValueError('Kamera nicht erreichbar') from None
    if ctype not in ('image/jpeg','image/png','image/webp','image/gif') or not data or len(data)>12_000_000: raise ValueError('Ungültiges Kamerabild')
    return data,ctype
def ha_states():
    base,token=ha_connection()
    req=urllib.request.Request(base+'/states',headers={'Authorization':'Bearer '+token,'Accept':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=12) as res: result=json.load(res)
    except urllib.error.HTTPError as e: raise ValueError('Home Assistant meldet HTTP '+str(e.code)) from None
    except (OSError,urllib.error.URLError): raise ValueError('Home Assistant nicht erreichbar') from None
    if not isinstance(result,list): raise ValueError('Ungültige HA-Antwort')
    return [{'id':x['entity_id'],'name':x.get('attributes',{}).get('friendly_name',x['entity_id']),'state':x.get('state'),'unit':x.get('attributes',{}).get('unit_of_measurement',''),'updated':x.get('last_updated')} for x in result if x.get('entity_id','').split('.')[0] in ('sensor','input_number','number')]
def mapped(s,states):
    lookup={x['id']:x for x in states}; out={}; skipped={}
    for k,entity in s['mapping'].items():
        x=lookup.get(entity)
        if not x: skipped[k]='Entität fehlt'; continue
        u=str(x['unit'] or '').strip().lower().replace(' ','').replace('μ','µ')
        allowed={'temp':['°c','c','℃'],'ph':['','ph'],'kh':['°dkh','dkh','°dh','dh','°d'],'gh':['°dgh','dgh','°dh','dh','°d'],'salt':['g/l','‰','ppt'],'ec':['µs/cm','us/cm']}.get(k,['mg/l'])
        if u not in allowed: skipped[k]='Einheit nicht passend: '+(u or 'keine'); continue
        try:
            val=number(x['state'],None if k=='temp' else 0)
            if k=='ph' and val>14: raise ValueError()
            out[k]=val
        except (ValueError,TypeError): skipped[k]='Kein gültiger Messwert'
    return out,skipped
def sync():
    try:
        with LOCK: s=read()['settings']
        vals,skipped=mapped(s,ha_states())
        if not vals: raise ValueError('Keine gültigen zugeordneten Werte. '+('; '.join(skipped.values()) if skipped else 'Bitte Sensoren zuordnen.'))
        with LOCK:
            d=read(); r=record('readings',{'date':now(),'source':'HA','values':vals,'note':'Sensor-Snapshot'+(' · Übersprungen: '+', '.join(skipped) if skipped else '')}); d['readings'].append(r); d['sync']={'last':now(),'error':None}; save(d)
        return {'reading':r,'skipped':skipped}
    except Exception as e:
        with LOCK: d=read(); d['sync']['error']=str(e); save(d)
        raise
def worker():
    attempted=0
    while True:
        time.sleep(20)
        try:
            with LOCK: d=read()
            interval=d['settings']['interval']; last=d['sync'].get('last'); t=datetime.fromisoformat(last).timestamp() if last else 0
            if interval and d['settings']['mapping'] and time.time()-max(t,attempted)>=interval*60:
                attempted=time.time(); sync()
        except Exception as e: print('Automatische Messung:',e,flush=True)
class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,ctype='application/json; charset=utf-8',extra=None):
        if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(status); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self'; object-src 'none'; base-uri 'none'")
        for k,v in (extra or {}).items(): self.send_header(k,v)
        self.end_headers(); self.wfile.write(data)
    def allowed(self):
        if ADDON and self.client_address[0]!='172.30.32.2': self.send(403,{'error':'Nur HA Ingress erlaubt'}); return False
        return True
    def do_GET(self):
        if not self.allowed(): return
        p=urlsplit(self.path).path.rstrip('/') or '/'
        try:
            if p=='/': return self.send(200,(ROOT/'index.html').read_bytes(),'text/html; charset=utf-8')
            if p in ('/api/data','/api/backup'):
                with LOCK: d=read()
                return self.send(200,d,extra={'Content-Disposition':'attachment; filename="koi-backup.json"'} if p.endswith('backup') else None)
            if p=='/api/camera':
                with LOCK: entity=read()['settings']['camera']
                data,ctype=camera_image(entity); return self.send(200,data,ctype)
            if p=='/api/entities': return self.send(200,ha_states())
            if p=='/api/live':
                with LOCK: s=read()['settings']
                states=ha_states(); vals,skipped=mapped(s,states); return self.send(200,{'values':vals,'skipped':skipped,'states':{x['id']:x for x in states if x['id'] in s['mapping'].values()}})
            if p=='/api/csv':
                with LOCK: rows=read()['readings']
                f=io.StringIO(); w=csv.writer(f,delimiter=';'); w.writerow(['Datum','Quelle',*KEYS,'Notiz']);
                for r in sorted(rows,key=lambda a:a['date']): w.writerow([r['date'],r['source'],*[str(r['values'].get(k,'')).replace('.',',') for k in KEYS],("'" if r['note'][:1] in ('=','+','-','@','\t','\r') else '')+r['note']])
                return self.send(200,('\ufeff'+f.getvalue()).encode(),'text/csv; charset=utf-8',{'Content-Disposition':'attachment; filename="wasserwerte.csv"'})
            self.send(404,{'error':'Nicht gefunden'})
        except Exception as e: self.send(400,{'error':str(e)})
    def do_POST(self):
        if not self.allowed(): return
        if self.headers.get('X-Koi-Request')!='1' or self.headers.get('Content-Type','').split(';')[0]!='application/json': return self.send(403,{'error':'Ungültige Anfrage'})
        try:
            size=int(self.headers.get('Content-Length',0));
            if not 0<size<=100_000_000: raise ValueError('Datei zu groß oder leer')
            o=json.loads(self.rfile.read(size)); p=urlsplit(self.path).path.rstrip('/')
            if p=='/api/sync': return self.send(200,sync())
            with LOCK:
                d=read()
                if p=='/api/settings': d['settings']=settings(o)
                elif p=='/api/restore':
                    if o.get('version')!=1: raise ValueError('Unbekannte Backup-Version')
                    new=defaults(); new['settings']=settings(o['settings']);
                    for c in COLS:
                        new[c]=[record(c,r) for r in o[c]]
                        if len({r['id'] for r in new[c]})!=len(new[c]): raise ValueError('Doppelte IDs im Backup')
                    d=new
                elif p=='/api/delete':
                    c=o['collection']; i=idval(o['id']);
                    if c not in COLS: raise ValueError('Unbekannte Kategorie')
                    d[c]=[r for r in d[c] if r['id']!=i]
                elif p.removeprefix('/api/') in COLS:
                    c=p.removeprefix('/api/'); r=record(c,o); d[c]=[x for x in d[c] if x['id']!=r['id']]+[r]
                else: return self.send(404,{'error':'Nicht gefunden'})
                save(d)
            self.send(200,d)
        except Exception as e: self.send(400,{'error':str(e)})
if __name__=='__main__':
    threading.Thread(target=worker,daemon=True).start(); host='0.0.0.0' if ADDON else '127.0.0.1'; port=8099 if ADDON else int(os.getenv('KOI_PORT','8765')); print(f'Koi & Teich Manager: http://{host}:{port}',flush=True); ThreadingHTTPServer((host,port),Handler).serve_forever()
