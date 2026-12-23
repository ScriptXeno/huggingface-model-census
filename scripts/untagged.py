# Of 250 random models with weights and no licence tag, how many mention a licence in the text of their README? Slow on purpose: one request every 2 s.
import gzip,json,random,re,time,urllib.request,urllib.error,urllib.parse,collections as C
R=[l.rstrip('\n').split('\t') for l in gzip.open('out/facts.tsv.gz','rt')]
N=[r for r in R if r[4]!='no weights' and r[5]=='none' and 'blockassist' not in r[0].lower()]
n=C.Counter();w=open('out/untagged.jsonl','w')
for r in random.Random(214).sample(N,250):
    hit=[]
    if r[10]!='1': k='no README'
    else:
        try:
            t=urllib.request.urlopen(urllib.request.Request('https://huggingface.co/'+urllib.parse.quote(r[0])+'/raw/main/README.md',headers={'User-Agent':'ScriptXeno-research/1.0 (+https://scriptxeno.github.io/about/)'}),timeout=30).read().decode('utf-8','replace')
            hit=[l.strip()[:200] for l in t.splitlines() if re.search(r'licen[sc]e|non-?commercial',l,re.I)];k='README mentions licence' if hit else 'README, no mention'
        except urllib.error.HTTPError as e: k='http %d'%e.code
        except Exception as e: k='error'
        time.sleep(2)
    n[k]+=1;w.write(json.dumps({'id':r[0],'k':k,'hit':hit[:5],'lf':r[6]})+'\n');w.flush()
print(n,flush=True);print('complete')
