import zipfile,glob,json,re,sys,collections
root=sys.argv[1]
kinds=collections.Counter(); per=collections.Counter(); uniq=set(); chars=0; total=0
reused=0
# existing Capitalism translations to reuse
cap={}
try:
    for v in json.load(open(sys.argv[2],encoding='utf-8')).items(): pass
except Exception: pass
def load(z,n):
    try: return json.loads(z.read(n).decode('utf-8-sig'))
    except Exception: return None
for j in glob.glob(root+'/mods/*.jar'):
    try: z=zipfile.ZipFile(j)
    except Exception: continue
    langs={}
    for n in z.namelist():
        m=re.match(r'assets/([^/]+)/lang/(en_us|uk_ua)\.json$',n)
        if m:
            d=load(z,n)
            if isinstance(d,dict): langs.setdefault(m.group(1),{})[m.group(2)]=d
    for ns,L in langs.items():
        en=L.get('en_us',{}); uk=L.get('uk_ua',{})
        for k,v in en.items():
            if not isinstance(v,str) or not re.search('[A-Za-z]',v): continue
            if isinstance(uk.get(k),str) and uk[k].strip(): continue
            total+=1; per[ns]+=1; uniq.add(v)
            kinds[k.split('.')[0]]+=1
print('keys',total,'unique strings',len(uniq),'chars',sum(len(s) for s in uniq))
print(kinds.most_common(15))
print(per.most_common(30))
