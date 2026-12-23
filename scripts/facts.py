# one row per model: id, year, downloads 30d, all-time, format class, licence, licence file (0/1), has base model, gated, library
import gzip,json,glob,sys
from multiprocessing import Pool
from hf_an import flags,lic,fmt
from hf2 import LF
def one(p):
    o=[]
    for m in json.load(gzip.open(p)):
        fs=[s['rfilename'] for s in m.get('siblings') or []];r=flags(fs)
        bm=(m.get('cardData') or {}).get('base_model') or any(t.startswith('base_model:') for t in m.get('tags') or [])
        o.append('\t'.join(map(str,(m['id'],m['createdAt'][:10],m.get('downloads') or 0,m.get('downloadsAllTime') or 0,fmt(r),lic(m).replace('\t',' '),int(any(LF.search(f) for f in fs)),int(bool(bm)),m.get('gated'),m.get('library_name') or '-',int('readme' in r)))))
    return '\n'.join(o)
with Pool(4) as P, gzip.open('out/facts.tsv.gz','wt',compresslevel=3) as w:
    for t in P.imap(one,sorted(glob.glob('data/models/*.json.gz')),16): w.write(t+'\n')
