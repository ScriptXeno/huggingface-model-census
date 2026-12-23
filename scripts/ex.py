import gzip,collections as C,csv
R=[l.rstrip("\n").split("\t") for l in gzip.open("out/facts.tsv.gz","rt")]
ba=[r for r in R if "blockassist" in r[0].lower()];print("blockassist",len(ba),C.Counter(r[4] for r in ba),C.Counter(r[1][:4] for r in ba),"dl",sum(int(r[2]) for r in ba),"nolic",sum(r[5]=="none" for r in ba),"accounts",len({r[0].split("/")[0] for r in ba}))
W=[r for r in R if r[4]!="no weights" and "blockassist" not in r[0].lower()]
w=csv.writer(open("out/by-year.csv","w",newline=""));w.writerow(["created","models_with_weights","only_pickle","pickle_and_another_format","safetensors","gguf","other_format"])
def f(n,X):
    c=C.Counter(r[4] for r in X);a=len(X);print(n,a,"only %.1f any %.1f st %.1f gguf %.1f other %.1f"%tuple(100*x/a for x in(c["pickle only"],c["pickle only"]+c["pickle + other format"],c["safetensors"],c["gguf"],c["other format"])),c["pickle only"],c["pickle only"]+c["pickle + other format"]);w.writerow([n,a,c["pickle only"],c["pickle + other format"],c["safetensors"],c["gguf"],c["other format"]])
f("all",W)
for y in range(2022,2027): f(str(y),[r for r in W if r[1][:4]==str(y)])
G=[r for r in W if int(r[2])>=1000];f("1000+ downloads",G);f("10,000+ downloads",[r for r in W if int(r[2])>=10000])
print("1000+ without gguf");f("1000+ no gguf",[r for r in G if r[4]!="gguf"])
