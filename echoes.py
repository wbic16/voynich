import numpy as np,re,functools
from pathlib import Path
from itertools import combinations
@functools.lru_cache(300000)
def near(a,b):
 if len(a)>len(b):return near(b,a)
 if len(a)==len(b):return sum(x!=y for x,y in zip(a,b))==1
 return len(a)+1==len(b) and any(a==b[:i]+b[i+1:] for i in range(len(b)))
def parse(file):
 pages={}; active=False
 for line in Path(file).read_text().splitlines():
  if not line.startswith('<'):continue
  m=re.match(r'<(f\w+)\.([^,]+),([@+*])P0>\s*(.*)',line)
  if not m:active=False;continue
  page,num,mark,t=m.groups()
  ps=pages.setdefault(page,[])
  if not active or mark!='+' or '<%>' in t:ps.append([])
  active='<$>' not in t
  clean=re.sub('<[^>]*>','',t.replace('<->','.'))
  words=[w for w in re.split('[.,]',clean) if re.fullmatch('[a-z]{3,}',w)]
  ps[-1].append((line,words))
 return pages
def run(e,file,strict=False):
 rng=np.random.default_rng(2130)
 pages=parse(file);out=[];examples=[]
 N=4999
 total=np.zeros((N+1,3),dtype=int);count=lines=0
 for j,(page,ps) in enumerate(pages.items(),1):
  chapters=[]
  for k,p in enumerate(ps,1):
   n=len(p)
   chapters.append('\x18'.join('\x17'.join([l]+w) for l,w in p))
   if n<4:continue
   count+=1;lines+=n
   M=np.zeros((n,n,3),int)
   for a,b in combinations(range(n),2):
    x,y=p[a][1],p[b][1]
    if strict:x,y=set(x)-set(y),set(y)-set(x)
    eq=sum(i==h for i in x for h in y)
    close=sum(near(i,h) for i in x for h in y)
    M[a,b]=M[b,a]=[eq,close,len(x)*len(y)]
    if b==a+1:
     examples.append((eq,close,page,f'1.1.1/1.{e}.{j}/{k}.{a+1}.1',p[a][0],p[b][0]))
   ix=np.tile(np.arange(n),(N+1,1))
   if strict:
    for t in range(1,n-2,2):
     flip=rng.integers(2,size=N)
     ix[1:,t]+=flip
     ix[1:,t+1]-=flip
   else:ix[1:,1:-1]=rng.random((N,n-2)).argsort(axis=1)+1
   total+=M[ix[:,:-1],ix[:,1:]].sum(axis=1)
  out.append('\x19'.join(chapters))
 print(file,len(pages),'pages with P0 data;',count,'eligible blocks;',lines,'eligible lines;',total[0])
 for name,col in zip(['exact','one edit'],[0,1]):
  v=10000*total[:,col]/total[:,2];s=v[1:]
  print(name,'per 10k, observed / mean / central 95% / upper p',round(v[0],2),round(s.mean(),2),np.quantile(s,[.025,.975]).round(2),(1+sum(s>=v[0]))/(N+1))
 if strict:return
 Path(str(e)+'-pairs.tsv').write_text('exact\tnear\tpage\tfirst_address\tfirst\tsecond\n'+''.join('\t'.join(map(str,row))+'\n' for row in sorted(examples,reverse=True)))
 return '\x1a'.join(out)
Path('Voynich.phext').write_bytes('\x1c'.join(run(e,f) for e,f in enumerate(['ZL3b-n.txt','IT2a-n.txt'],1)).encode())

print("Local swaps, unique disjoint sets, exact forced to zero")
for e,f in enumerate(['ZL3b-n.txt','IT2a-n.txt'],1):run(e,f,True)
