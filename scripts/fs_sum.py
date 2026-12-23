# Per-model verdicts from filescan.jsonl: a model takes the worst verdict of its pickle files. Writes scan-summary.csv.
import json,csv,collections as C
L=[json.loads(l) for l in open('out/filescan.jsonl')];O=['unsafe','suspicious','caution','error','queued','unscanned','safe']
S=['status','protectAiScan','avScan','pickleImportScan','virusTotalScan','jFrogScan'];w=csv.writer(open('out/scan-summary.csv','w',newline=''));w.writerow(['group','scanner','verdict','models'])
def worst(r,s): v=[f['s'].get(s) for f in r['files'] if f['s'].get(s)];return min(v,key=O.index) if v else 'no result'
for g in('popular','random'):
    X=[r for r in L if r['g']==g];print(g,len(X),'no pickle listed now',sum(not r['files'] for r in X));X=[r for r in X if r['files']]
    for s in S:
        n=C.Counter(worst(r,s) for r in X);print(' ',s,n.most_common())
        for k in O+['no result']:
            if n[k]: w.writerow([g,'overall' if s=='status' else s,k,n[k]])
    U=[r for r in X if worst(r,'status')=='unsafe']
    for r in U: print('  U',r['id'],r['dl'],{s:worst(r,s) for s in S[1:]},[f['path'] for f in r['files'] if f['s'].get('status')=='unsafe'][:3],{f['av'] for f in r['files'] if f['s'].get('status')=='unsafe'})
    print('  caution',[(r['id'],r['dl']) for r in X if worst(r,'status')=='caution'][:14])
