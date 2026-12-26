"""Which type of buff or nerf moved jungle win rates in 2026? Two patches before vs two patches after.

"raw" is the plain change in points. "adj" removes what unchanged champions with the same starting
win rate did anyway (extreme win rates drift back to 50% by themselves). Run: python change_types.py
"""
import csv,glob,re,math,random
from collections import defaultdict
H={}
for r in csv.DictReader(open('results/champion_history.csv')):
    n=int(r['games']); H[(r['champion'],int(r['patch'][3:]))]=(n,round(n*float(r['win_rate'])))
ch=defaultdict(list)
for f in sorted(glob.glob('reference/changes_part*.psv')):
    for l in open(f):
        p=[x.strip() for x in l.split('|')]
        if len(p)>=5 and re.fullmatch(r'26\.\d+',p[1]) and p[2].upper() in('BUFF','NERF','MIXED'): ch[(p[0],int(p[1][3:]))].append((p[2].upper(),p[3],'|'.join(p[4:])))
def lev(t):
    t=t.lower()
    if re.search('monster|minion|jungle',t): return 'jungle clear'
    if re.search('cooldown|cdr|mana|energy|cost',t): return 'cooldown/cost'
    if re.search(r'growth|movement speed|base health|^armor|^health$|base armor|magic resist|^attack damage|^base attack|health regen',t): return 'base stats'
    if re.search('damage|ratio',t): return 'ability damage'
    if re.search('heal|shield|reduction',t): return 'heal/shield'
    return 'other'
def pool(c,ps):
    n=w=0
    for p in ps:
        a=H.get((c,p)); 
        if a: n+=a[0]; w+=a[1]
    return n,w
names={c for c,_ in H}; print('unmatched',{c for c,_ in ch}-names)
season=lambda n:1 if n<=8 else 2 if n<=14 else 3
MIN=100
ctl=[];ev=[]
for c in names:
  for p in range(2,24):
    b=pool(c,[p-2,p-1]);a=pool(c,[p,p+1])
    if b[0]<MIN or a[0]<MIN: continue
    x=b[1]/b[0]*100;y=a[1]/a[0]*100
    if not any((c,q) in ch for q in (p-1,p,p+1)): ctl.append((x,y-x,min(a[0],b[0])))
    if (c,p) in ch: ev.append((c,p,x,b[0],y,a[0]))
sw=sum(k[2] for k in ctl);mx=sum(k[0]*k[2] for k in ctl)/sw;my=sum(k[1]*k[2] for k in ctl)/sw
s=sum(k[2]*(k[0]-mx)*(k[1]-my) for k in ctl)/sum(k[2]*(k[0]-mx)**2 for k in ctl)
print('controls',len(ctl),'slope',round(s,3),'mean',round(mx,2),round(my,2))
G=defaultdict(list)
for c,p,x,nb,y,na in sorted(ev):
    L=ch[(c,p)];d={k[0] for k in L};D=d.pop() if len(d)==1 else 'MIXED'
    ls=sorted({lev(k[1]) for k in L})
    raw=y-x;adj=raw-(my+s*(x-mx));v=2500*(1/nb+1/na)
    print(c,p,D,ls,f'{x:.1f}({nb})->{y:.1f}({na}) raw{raw:+.1f} adj{adj:+.1f}')
    G[(D,'ALL')].append((raw,adj,v))
    if D!='MIXED':
        for l in ls: G[(D,l)].append((raw,adj,v))
        G[(D,'1 lever' if len(ls)==1 else '2+ levers')].append((raw,adj,v))
print()
for k,v in sorted(G.items()):
    w=[1/q[2] for q in v];W=sum(w);sg=1 if k[0]=='BUFF' else -1
    print(k,len(v),'raw %+.1f adj %+.1f ±%.1f right(raw) %d right(adj) %d'%(sum(a*q[0] for a,q in zip(w,v))/W,sum(a*q[1] for a,q in zip(w,v))/W,1.96/math.sqrt(W),sum(q[0]*sg>0 for q in v),sum(q[1]*sg>0 for q in v)))
# who gets picked: last 4 patches before change, wr by direction
print()
for D in('BUFF','NERF'):
    z=[x for c,p,x,*_ in ev if {k[0] for k in ch[(c,p)]}=={D}]
    z.sort();print(D,len(z),'median before',z[len(z)//2],'below50',sum(q<50 for q in z))
for c in ['Qiyana','Lee Sin','Hecarim','Nidalee','Pantheon']:
    print(c,[(p,H[(c,p)][0],round(H[(c,p)][1]/H[(c,p)][0]*100,1)) for p in range(1,24) if (c,p) in H and H[(c,p)][0]>0])
