"""Cable routes against the case, both boards, each other, and minimum bend radius."""
from case import *
import subprocess, itertools
subprocess.run(['node','web/dump.mjs'],check=True); J=json.load(open('web/routes.json')); AREA.clear()
allp=build(); bad=0
def tube(p,r):
    s=M.sphere(r,10); b=[s.translate(tuple(q)) for q in p]; return U([M.batch_hull([b[i],b[i+1]]) for i in range(len(b)-1)])
def rad(p):
    p=np.array(p)[::1]; a,b,c=p[:-2],p[1:-1],p[2:]; ab,bc,ca=[np.linalg.norm(v,axis=1) for v in (b-a,c-b,a-c)]
    ar=np.linalg.norm(np.cross(b-a,c-a),axis=1); ok=ar>1e-3; R=(ab*bc*ca/np.maximum(2*ar,1e-9))[ok&(np.minimum(ab,bc)>.4)]; return R.min() if len(R) else 1e9
for key,sty in (('tall','A'),('low','A-117mm')):
    print('---',sty); set_raise(sty); parts={n:m for n,m,_ in allp[sty]}; B=[board(y) for y in YP]
    T={}
    hx=dict(usbc=(6,3.33),hdmi0=(6,3.9),hdmi1=(6,3.9),audio=(4.2,4.2),usb2a=(7.8,3.6),usb2b=(7.8,3.6),usb3a=(7.8,3.6),usb3b=(7.8,3.6),eth=(5.9,4.6))
    for c in J[key]:
        m=c['mouth']; u,v=hx[c['kind']]; L=c['body']
        if c['where']=='bottom': h=box(m[0]-u,m[0]+u,m[1]-v,m[1]+v,m[2]-L,m[2]-.05)
        else: h=box(m[0]+.05,m[0]+L,m[1]-v,m[1]+v,m[2]-u,m[2]+u)
        T[c['id']]=(tube([p for p in c['path'] if p[0]<215],c['r']),h); R=rad(c['path'])
        if c['pi']==1: print(f"{c['kind']:6} cable dia {2*c['r']:.1f}  min bend radius {R:.1f} = {R/(2*c['r']):.1f} x dia")
        if R<7.5: bad+=1; print('  FAIL tight bend')
    case=[(n,m) for n,m in parts.items()]
    for n,(t,h) in T.items():
        for cn,cm in case+[(f'pi{i+1}-{k}',v) for i in (0,1) for k,v in B[i].items()]:
            for w,q in (('cable',t),('plug',h)):
                v=(q^cm).volume()
                if v>.05: bad+=1; print('  FAIL',n,w,'x',cn,round(v,2))
    for (a,(ta,ha)),(b,(tb,hb)) in itertools.combinations(T.items(),2):
        for w,q in (('cables',ta^tb),('plugs',ha^hb),('cable/plug',(ta^hb)+(ha^tb))):
            if q.volume()>.05: bad+=1; print('  FAIL',a,b,w,round(q.volume(),2),[round(x) for x in q.bounding_box()])
print('cable problems:',bad)
