import glob,sys,os
os.chdir('C:/Users/dimak/OneDrive/Documents/synthesis/tools/ua_pack/c2work')
done=set()
for f in glob.glob('t_*.txt'):
    for l in open(f,encoding='utf-8'):
        if '\t' in l: done.add(l.split('\t',1)[0])
n=int(sys.argv[1]); lim=int(sys.argv[2]) if len(sys.argv)>2 else 10**9
out=[]
for k in range(n,200):
    f='b_%03d.txt'%k
    if not os.path.exists(f): break
    for l in open(f,encoding='utf-8'):
        if '\t' in l and l.split('\t',1)[0] not in done: out.append(l.rstrip('\n'))
    if len(out)>=lim: break
sys.stdout.buffer.write(('\n'.join(out[:lim])+'\n').encode('utf-8'))
