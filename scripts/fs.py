# Per-scanner results for the pickle files of: every pickle-only repo with 10,000+ downloads in 30 days (624) and 600 random pickle-only repos below that.
import gzip,json,random,time,urllib.request,urllib.error,urllib.parse,threading,os
from concurrent.futures import ThreadPoolExecutor
from hf_an import PK,AUX
R=[l.rstrip('\n').split('\t') for l in gzip.open('out/facts.tsv.gz','rt')]
P=[r for r in R if r[4]=='pickle only' and 'blockassist' not in r[0].lower()];rnd=random.Random(1202)
J=[('popular',r) for r in P if int(r[2])>=10000]+[('random',r) for r in rnd.sample([r for r in P if int(r[2])<10000],600)]
K=threading.Lock();nxt=[time.time()]
def turn():
    with K: t=max(nxt[0],time.time());nxt[0]=t+0.7
    time.sleep(max(0,t-time.time()))
w=open('out/filescan.jsonl','w')
def go(j):
    g,r=j;fs=None;e='gave up'
    for a in range(5):
        turn()
        try:
            q=urllib.request.Request('https://huggingface.co/api/models/'+urllib.parse.quote(r[0])+'/tree/main?recursive=true&expand=true',headers={'User-Agent':'ScriptXeno-research/1.0 (+https://scriptxeno.github.io/about/)'})
            fs=[{'path':f['path'],'size':f.get('size'),'s':{k:(v.get('status') if isinstance(v,dict) else v) for k,v in (f.get('securityFileStatus') or {}).items()},'av':((f.get('securityFileStatus') or {}).get('avScan') or {}).get('message'),'pai':((f.get('securityFileStatus') or {}).get('protectAiScan') or {}).get('message')} for f in json.load(urllib.request.urlopen(q,timeout=40)) if f['type']=='file' and PK.search(f['path']) and not AUX.search(f['path'])];e=None;break
        except urllib.error.HTTPError as x:
            e=x.code
            if x.code!=429: break
            with K: nxt[0]=time.time()+90
        except Exception as x: e=str(x)[:80];time.sleep(5)
    with K: w.write(json.dumps({'g':g,'id':r[0],'dl':int(r[2]),'files':fs,'err':e})+'\n');w.flush()
print(len(J),flush=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(go,J))
print('complete',flush=True)
