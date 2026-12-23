import gzip,csv,collections as C
R=[l.rstrip("\n").split("\t") for l in gzip.open("out/facts.tsv.gz","rt")]
W=[r for r in R if r[4]!="no weights" and "blockassist" not in r[0].lower()]
T={"all":W,"1000+ downloads":[r for r in W if int(r[2])>=1000],"10000+ downloads":[r for r in W if int(r[2])>=10000]}
w=csv.writer(open("out/licences.csv","w",newline=""));w.writerow(["group","licence","models","share_percent","downloads_30_days"])
for g,X in T.items():
    n=C.Counter(r[5] for r in X);d=C.Counter()
    for r in X: d[r[5]]+=int(r[2])
    for l,c in n.most_common():
        if c>=(100 if g=="all" else 20): w.writerow([g,l,c,round(100*c/len(X),2),d[l]])
    un=[r for r in X if r[5]=="none"];print(g,len(X),"none",len(un),round(100*len(un)/len(X),1),"with licence file",sum(r[6]=="1" for r in un),"with base model",sum(r[7]=="1" for r in un),"readme",sum(r[10]=="1" for r in un))
for y in range(2022,2027):
    X=[r for r in W if r[1][:4]==str(y)];print(y,round(100*sum(r[5]=="none" for r in X)/len(X),1))
G=[r for r in W if r[5]=="none" and int(r[2])>=1000];print(C.Counter(r[4] for r in G).most_common(),C.Counter(r[0].split("/")[0] for r in G).most_common(8))
