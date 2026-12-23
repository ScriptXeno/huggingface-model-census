"""sx-hf-census analysis. Usage: hf_an.py. Reads data/models/*.json.gz, writes out/models.json (counters) and prints them.
File classes come from names only: nothing is downloaded. pickle = formats that torch.load / pickle.load / joblib.load open."""
import gzip,json,glob,re,collections as C,os,sys
from multiprocessing import Pool
PK=re.compile(r'(^|/)(pytorch_model[^/]*|adapter_model|diffusion_pytorch_model[^/]*)\.bin$|\.(pt|pth|ckpt|pkl|pickle|joblib)$',re.I)
AUX=re.compile(r'(^|/)(training_args\.bin|optimizer\.(pt|bin)|scheduler\.(pt|bin)|rng_state[^/]*\.pth|scaler\.pt)$',re.I)
def flags(fs):
    r=set()
    for f in fs:
        l=f.lower()
        if AUX.search(l): r.add('aux')
        elif PK.search(l): r.add('pickle')
        elif l.endswith('.safetensors'): r.add('safetensors')
        elif l.endswith('.gguf'): r.add('gguf')
        elif l.endswith(('.onnx','.h5','.keras','.tflite','.msgpack','.mlmodel','.mlpackage','.pb','.npz','.nemo','.engine','.ot','.zip','.bin','.task','.litertlm','.weights','.xml')): r.add('other')
        if l=='readme.md': r.add('readme')
        if l.endswith('adapter_config.json'): r.add('adapter')
        if l.endswith('.py'): r.add('py')
    return r
def lic(m):
    v=(m.get('cardData') or {}).get('license')
    if isinstance(v,list): v=v[0] if v else None
    if not v: v=next((t[8:] for t in m.get('tags') or [] if t.startswith('license:')),None)
    return str(v).lower() if v else 'none'
def fmt(r):
    if 'pickle' in r: return 'pickle only' if not r&{'safetensors','gguf','other'} else 'pickle + other format'
    if 'safetensors' in r: return 'safetensors'
    if 'gguf' in r: return 'gguf'
    if 'other' in r: return 'other format'
    return 'no weights'
def bucket(d): return '0' if d==0 else '1-99' if d<100 else '100-9,999' if d<10000 else '10,000+'
def one(p):
    c=C.Counter();top=[]
    for m in json.load(gzip.open(p)):
        y=m['createdAt'][:4];d=m.get('downloads') or 0;a=m.get('downloadsAllTime') or 0;r=flags(s['rfilename'] for s in m.get('siblings') or []);L=lic(m);F=fmt(r);b=bucket(d)
        c['n']+=1;c['dl']+=d;c['dlall']+=a;c['nosib']+='siblings' not in m
        for k in(('y',y),('b',b),('F',F),('Fy',F,y),('Fb',F,b),('L',L),('gated',str(m.get('gated'))),('lib',m.get('library_name') or 'none')): c[repr(k)]+=1
        c[repr(('Fdl',F))]+=d;c[repr(('Ldl',L))]+=d
        N='none' if L=='none' else 'set';c[repr(('Nb',N,b))]+=1;c[repr(('Ny',N,y))]+=1
        if F!='no weights': c[repr(('NbW',N,b))]+=1;c[repr(('LW',L))]+=1
        if 'readme' not in r: c['noreadme']+=1
        if 'aux' in r: c['aux']+=1
        if 'pickle' in r or 'aux' in r: c['anypickle']+=1
        if 'adapter' in r: c['adapter']+=1
        if a==0: c['never']+=1
        if d>=20000: top.append((d,a,m['id'],F,L,y,str(m.get('gated')),m.get('library_name')))
    return c,top
if __name__=='__main__':
    assert fmt(flags(['a.pt','README.md']))=='pickle only' and fmt(flags(['x/model.safetensors','training_args.bin']))=='safetensors' and fmt(flags(['README.md','.gitattributes']))=='no weights' and fmt(flags(['pytorch_model-00001-of-2.bin','m.safetensors']))=='pickle + other format'
    T=C.Counter();top=[]
    with Pool(3) as P:
        for c,t in P.imap_unordered(one,sorted(glob.glob('data/models/*.json.gz')),16): T.update(c);top+=t
    os.makedirs('out',exist_ok=True);top.sort(reverse=True);json.dump({'c':T,'top':top},open('out/models.json','w'))
    print({k:v for k,v in T.items() if not k.startswith('(')})
    for g in('y','b','F','Fdl','gated','L','Ldl','LW','lib'):
        X=[(eval(k)[1],v) for k,v in T.items() if k.startswith(f"('{g}',")];print(g,sorted(X,key=lambda x:-x[1])[:22])
    for g in('Fy','Fb','Nb','NbW','Ny'):
        print(g);X={eval(k)[1:]:v for k,v in T.items() if k.startswith(f"('{g}',")}
        for col in sorted({k[1] for k in X}):
            s=sum(v for k,v in X.items() if k[1]==col);print('  ',col,s,{k[0]:f'{100*v/s:.1f}' for k,v in sorted(X.items()) if k[1]==col})
    pk=[t for t in top if t[3]=='pickle only'];print('top >=20k',len(top),'pickle only',len(pk));[print(*t) for t in pk[:40]]
    nl=[t for t in top if t[4]=='none'];print('top no licence',len(nl));[print(*t) for t in nl[:30]]
