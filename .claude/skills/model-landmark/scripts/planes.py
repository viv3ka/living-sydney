"""What a finished-looking landmark hides: two paints in one plane (they flicker), small steps between parallel faces, and solids that touch nothing.
From a checkout's root:

  CITY=melbourne .geo/venv/bin/python <skill>/scripts/planes.py cities.<file>:<function> --frame LON,LAT,AXIS [--lines 30] [--step 0.07] [--ground Z]

Places are given as b, a, z in the model's frame. It rounds to the bake's grid (1/64 m), pairs triangles of different paint that overlap
within 12 mm, and leaves out those buried in a solid.
  VISIBLE SHARED PLANES  square metres by pair of paints. Downward faces at the foot are under the ground: pass them by. The rest flicker in the app.
  VISIBLE STEPS          parallel faces that stand between one grid step and --step apart: 0.07 finds faces that may round level; 0.16 on a modern
                         building lists every lip and ledge, each to be found in a photograph or taken out.
  LOOSE                  solids above --ground (the lowest point and half a metre, unless given) that touch no other.
It lists places to look, and proves nothing about what is seen. Paints: P floodlit, L lit, D dark, G glass, C clear, B beam, W wash, R rough stone,
M lamplit, K brick (24 to 26, 28, 29, 31), S dressed stone, O block, F faience, A ashlar, U bluestone, H channelled.
(Gateway's audit of 2 January 2027, as widened since by the hall's, Cowan's and the synthesis sessions.)
"""
import sys,math,numpy as np
sys.path[:0]=['tools/bake']
from collections import defaultdict
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import importlib, argparse
from cities.classical import Frame
ap=argparse.ArgumentParser();ap.add_argument('model');ap.add_argument('--frame',required=True);ap.add_argument('--lines',type=int,default=30);ap.add_argument('--step',type=float,default=.07);ap.add_argument('--ground',type=float);arg=ap.parse_args()
L=Frame(*(float(x) for x in arg.frame.split(',')));_m,_f=arg.model.split(':');ps=getattr(importlib.import_module(_m),_f)();R=np.stack([L.B,L.A,[0,0,1]])
nm=lambda p:'%s#%02x%02x%02x'%({15:'P',16:'L',17:'D',18:'G',19:'C',20:'B',21:'W',22:'R',23:'M',24:'K',25:'K',26:'K',27:'S',28:'K',29:'K',30:'O',31:'K',32:'F',33:'A',38:'U',39:'H',41:'U',42:'N'}.get(p[5],'X'),*p[6])
T=[];solids=[]
for p in ps:
    v=(np.round(p[2]*64)/64-L.O)@R.T;t=p[3];n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);a=np.linalg.norm(n,axis=1);ok=a>1e-4
    for q,nn in zip(t[ok],(n[ok].T/a[ok]).T): T.append((nn,float(nn@v[q[0]]),v[q],nm(p)))
    N=len(p[2]);lab=connected_components(coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(N,N)),directed=False)[1]
    for l in np.unique(lab[t[:,0]]): w=v[lab==l];solids.append((w.min(0),w.max(0),nm(p)))
g=defaultdict(list)
for x in T: g[tuple(np.round(x[0],2)+0.)].append(x)
NM={}
V=np.array([x[2] for x in T]);Nn=np.array([x[0] for x in T]);solid=np.array([x[3][0]!='C' for x in T]);E1=V[:,1]-V[:,0];E2=V[:,2]-V[:,0]
def hidden(p,n):
    o=p+n*.03;dr=n+np.array([.0137,.0071,.0113]);dr/=np.linalg.norm(dr);h=np.cross(dr,E2);a=(E1*h).sum(1);ok=np.abs(a)>1e-9;f=np.where(ok,1/np.where(ok,a,1),0);q=o-V[:,0];u=f*(q*h).sum(1);qq=np.cross(q,E1);v=f*(qq@dr);t=f*(E2*qq).sum(1);m=ok&solid&(u>=0)&(v>=0)&(u+v<=1)&(t>1e-5)
    return (np.sign(Nn[m]@dr)).sum()>.5
bad=[];step=[];o_step=arg.step;ground=arg.ground if arg.ground is not None else min(s[0][2] for s in solids)+.5
for key,xs in g.items():
    n=np.array(xs[0][0]);u=np.cross([0,0,1],n) if abs(n[2])<.9 else np.array([1.,0,0]);u/=np.linalg.norm(u);w=np.cross(n,u)
    polys=[Polygon(np.c_[x[2]@u,x[2]@w]).buffer(0) for x in xs];d=np.array([x[1] for x in xs]);tree=STRtree(polys)
    for i,x in enumerate(xs):
        for j in tree.query(polys[i],predicate='dwithin',distance=.01):
            if j<=i: continue
            y=xs[j];A=polys[i].intersection(polys[j]);over=A.area>.004 and A.area>.01*min(polys[i].area,polys[j].area)
            e=A if over else polys[i].buffer(.011).intersection(polys[j].buffer(.011))
            if e.is_empty: continue
            c=e.representative_point();P=u*c.x+w*c.y;zi,zj=[(z[1]-z[0]@P)/(z[0]@n) for z in (x,y)];o=abs(zi-zj);P=P+n*max(zi,zj)
            if over and o<=.0125 and x[3]!=y[3]:
                if not hidden(P,n): bad.append((A.area,tuple(sorted((x[3],y[3]))),tuple(np.round(P,1).tolist()),tuple(float(k) for k in key)))
            elif not over and .0135<o<o_step and min(polys[i].area,polys[j].area)>.15 and e.area/.022>.4:
                if not hidden(P,n): step.append((e.area/.022,(x[3],y[3],'step %.2f'%o),tuple(np.round(P,1).tolist()),tuple(float(k) for k in key)))
def show(title,bad):
    agg=defaultdict(lambda:[0,0,None,0])
    for A,c,pos,key in bad: e=agg[(c,key)];e[0]+=A;e[1]+=1;(e.__setitem__(2,pos),e.__setitem__(3,A)) if A>e[3] else None
    print(title,len(bad))
    for (c,key),e in sorted(agg.items(),key=lambda z:-z[1][0])[:arg.lines]: print('%7.2f %4d  %s  at %s facing %s'%(e[0],e[1],' / '.join(c),e[2],key))
show('VISIBLE SHARED PLANES (m2)',bad);show('VISIBLE STEPS (m)',step)
lo=np.array([s[0] for s in solids]);hi=np.array([s[1] for s in solids]);print('LOOSE')
for i,s in enumerate(solids):
    m=np.all((lo<=hi[i]+.02)&(hi>=lo[i]-.02),axis=1);m[i]=False
    if not m.any() and hi[i][2]>ground: print('  ',s[2],np.round((lo[i]+hi[i])/2,2),np.round(hi[i]-lo[i],2))
