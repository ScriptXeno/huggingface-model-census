import gzip,json,glob,re,collections as C
from multiprocessing import Pool
B=re.compile(r'\.(bin|pt|pth|ckpt|pkl|pickle|joblib|dill)$',re.I);S=re.compile(r'\.(safetensors|gguf|onnx|h5|keras|tflite|msgpack|pb|npz)$',re.I)
def one(p):
    c=C.Counter();n=C.Counter()
    for m in json.load(gzip.open(p)):
        fs=[s['rfilename'] for s in m.get('siblings') or []];d=m.get('downloads') or 0
        b=[f for f in fs if B.search(f)];k='1000+' if d>=1000 else 'rest';c[k,'n']+=1;c[k,'broad']+=bool(b);c[k,'broad_only']+=bool(b) and not any(S.search(f) for f in fs)
        if d>=1000:
            for x in {f.rsplit('/',1)[-1] for f in b}: n[re.sub(r'\d+','N',x)]+=1
    return c,n
if __name__=='__main__':
    T=C.Counter();N=C.Counter()
    with Pool(4) as P:
        for c,n in P.imap_unordered(one,sorted(glob.glob('data/models/*.json.gz')),16): T.update(c);N.update(n)
    print(T);print(N.most_common(30))
