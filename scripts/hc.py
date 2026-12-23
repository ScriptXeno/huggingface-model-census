import gzip,random,json,urllib.request,urllib.parse,time,csv
from hf_an import flags,fmt,lic
R=[l.rstrip("\n").split("\t") for l in gzip.open("out/facts.tsv.gz","rt")]
rnd=random.Random(20261223);J=[]
for k in("pickle only","pickle + other format","safetensors","gguf"): J+=rnd.sample([r for r in R if r[4]==k and "blockassist" not in r[0]],15)
ok=0;out=[]
for r in J:
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request("https://huggingface.co/api/models/"+urllib.parse.quote(r[0]),headers={"User-Agent":"ScriptXeno-research/1.0 (+https://scriptxeno.github.io/about/)"}),timeout=30));fs=[s["rfilename"] for s in d.get("siblings",[])];n=fmt(flags(fs));L=lic(d);same=n==r[4] and L==r[5]
    except Exception as e: fs=[];n=str(e)[:40];L="";same=None
    out.append((same,r[0],r[4],n,r[5],L,[f for f in fs if not f.startswith(".") and not f.endswith((".json",".md",".txt"))][:4]));time.sleep(.8)
import collections;print(collections.Counter(str(o[0]) for o in out))
for o in out: print(*o,sep=" | ")
