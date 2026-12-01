import json,os,urllib.request as rq
U=os.environ["MAKEFUN_ENV_URL"]
MAN=[0]*32;KING=[0]*32
def RF(s):
 r=s>>2;return r,((s&3)<<1)|(r&1)
def SQ(r,f):return r*4+(f>>1)
for s in range(32):
 r,f=RF(s);m=[0,0,2,4,7,11,16,0][r]
 if 2<=r<=5 and 2<=f<=5:m+=3
 if f in(0,7):m-=1
 if r==0:m+=8 if f in(2,6)else 4 if f==4 else 0
 MAN[s]=m;KING[s]=3*(min(f,7-f)+min(r,7-r))-6
STEP=[[]for _ in range(32)];JUMP=[[]for _ in range(32)]
for s in range(32):
 r,f=RF(s)
 for d,(dr,df)in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  r1,f1=r+dr,f+df;r2,f2=r+2*dr,f+2*df
  if 0<=r1<8 and 0<=f1<8:STEP[s].append((d,SQ(r1,f1)))
  if 0<=r2<8 and 0<=f2<8:JUMP[s].append((d,SQ(r1,f1),SQ(r2,f2)))
def own(p,sd):return p and((sd==0)==(p<3))
def foe(p,sd):return p and((sd==0)!=(p<3))
def dirs(pc):return(0,1)if pc==1 else(2,3)if pc==3 else(0,1,2,3)
def mid(a,c):
 ra,fa=RF(a);rc,fc=RF(c);return SQ((ra+rc)//2,(fa+fc)//2)
def dfs(b,pos,pc,sd,path,out):
 ext=False;ds=dirs(pc)
 for d,md,land in JUMP[pos]:
  if d not in ds:continue
  mp=b[md]
  if foe(mp,sd)and b[land]==0:
   ext=True;b[pos]=0;b[md]=0;crown=(pc==1 and land>=28)or(pc==3 and land<4)
   if crown:b[land]=pc+1;out.append(path+[land])
   else:b[land]=pc;dfs(b,land,pc,sd,path+[land],out)
   b[pos]=pc;b[md]=mp;b[land]=0
 if not ext and len(path)>1:out.append(tuple(path))
def gen(b,sd):
 out=[]
 for s in range(32):
  p=b[s]
  if own(p,sd):dfs(b,s,p,sd,[s],out)
 if out:return out,True
 mv=[]
 for s in range(32):
  p=b[s]
  if own(p,sd):
   for d,t in STEP[s]:
    if d in dirs(p)and b[t]==0:mv.append((s,t))
 return mv,False
def apply(b,mv):
 nb=b[:];pc=nb[mv[0]];nb[mv[0]]=0
 for a,c in zip(mv,mv[1:]):
  if abs(RF(c)[0]-RF(a)[0])==2:nb[mid(a,c)]=0
 if pc==1 and mv[-1]>=28:pc=2
 if pc==3 and mv[-1]<4:pc=4
 nb[mv[-1]]=pc;return nb
def ev(b,sd):
 mat=pos=n=0
 for s,p in enumerate(b):
  if p:
   n+=1
   if p==1:mat+=100;pos+=MAN[s]
   elif p==2:mat+=130;pos+=KING[s]
   elif p==3:mat-=100;pos-=MAN[31-s]
   else:mat-=130;pos-=KING[31-s]
 t=mat*(24-n);sc=mat+pos+(t//96 if t>=0 else-((-t)//96))
 return sc if sd==0 else-sc
INF=10**9;MATE=100000;N=[0];LIM=[20000];TT={}
class Abort(Exception):pass
def bump():
 N[0]+=1
 if N[0]>LIM[0]:raise Abort()
def order(b,mvs,cap,ttm):
 def k(mv):
  sc=10**7 if mv==ttm else 0
  if cap:
   for a,c in zip(mv,mv[1:]):
    if abs(RF(c)[0]-RF(a)[0])==2:sc+=(100,130,100,130)[b[mid(a,c)]-1]
  return-sc
 return sorted(mvs,key=k)
def qs(b,sd,a,be,ply):
 bump();mvs,cap=gen(b,sd)
 if not mvs:return-MATE+ply
 if not cap:return ev(b,sd)
 best=-INF
 for mv in order(b,mvs,cap,None):
  sc=-qs(apply(b,mv),1-sd,-be,-a,ply+1)
  if sc>best:best=sc
  if sc>a:a=sc
  if a>=be:break
 return best
def ab(b,sd,d,a,be,ply):
 if d<=0:return qs(b,sd,a,be,ply)
 bump();key=(bytes(b),sd);ent=TT.get(key);ttm=ent[2]if ent else None
 if ent and ent[0]>=d:return ent[1]
 mvs,cap=gen(b,sd)
 if not mvs:return-MATE+ply
 best=-INF;bm=None
 for mv in order(b,mvs,cap,ttm):
  sc=-ab(apply(b,mv),1-sd,d-1,-be,-a,ply+1)
  if sc>best:best=sc;bm=mv
  if sc>a:a=sc
  if a>=be:break
 TT[key]=(d,best,bm);return best
def name(mv):return"".join("abcdefgh"[RF(s)[1]]+str(RF(s)[0]+1)for s in mv)
def choose(pos,legal):
 pp=pos.split();sd=0 if pp[1]=="b"else 1
 b=[".bBwW".index(c)for c in pp[0]]
 if len(legal)==1:return legal[0]
 mvs,cap=gen(b,sd);cand=[mv for mv in mvs if name(mv)in legal]
 if not cand:return legal[0]
 LIM[0]=36000 if sum(map(bool,b))<=10 else 20000;best=cand[0]
 for d in range(1,25):
  N[0]=0;TT.clear();cur=None;bs=-INF;a=-INF
  try:
   for mv in order(b,cand,cap,best):
    sc=-ab(apply(b,mv),1-sd,d-1,-INF,-a,1)if cur else-ab(apply(b,mv),1-sd,d-1,-INF,INF,1)
    if cur is None or sc>bs:bs=sc;cur=mv
    if sc>a:a=sc
  except Abort:break
  if cur:best=cur
 return name(best)
def post(pth,body):
 r=rq.Request(U+pth,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 return json.load(rq.urlopen(r))
if __name__=="__main__":
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
