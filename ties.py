"""Small cable ties (2.5 mm wide, 1.1 mm thick) around the modelled cables, for the checks. The page makes the same shapes."""
from case import *
TW,TT=2.5,1.1; HEAD=(4.6,4.6,3.2)      # strap width and thickness, size of the head
def cut(P,ax,v):      # point of a cable path where the coordinate ax has the value v
    P=np.array(P,float)
    for a,b in zip(P,P[1:]):
        if (a[ax]-v)*(b[ax]-v)<=0 and a[ax]!=b[ax] and a[0]<200: return a+(b-a)*(v-a[ax])/(b[ax]-a[ax])
def strap(ring_in,head,side):      # flat strap round a 2D outline. head = position along the outline, side = direction in which the head points
    o=ring_in.offset(TT,JT.Round,2.0,48); s=(o-ring_in).extrude(TW).translate((0,0,-TW/2)); x0,y0,x1,y1=o.bounds(); a,b,h=HEAD
    m=M.cube((b,h,a)).translate((head-b/2,y1-.3,-a/2))+M.cube((1.6,TT,TW)).translate((head+b/2-.1,y1+.4,-TW/2)) if side=='top' else M.cube((h,b,a)).translate((x0-h+.3,head-b/2,-a/2))+M.cube((TT,1.6,TW)).translate((x0-1.5,head+b/2-.1,-TW/2))
    if side=='back': m=M.cube((h,b,a)).translate((x1-.5,head-b/2,-a/2))+M.cube((TT,1.6,TW)).translate((x1+.4,head+b/2-.1,-TW/2))
    return s+m
from manifold3d import JoinType as JT
hull=lambda cs: CS.batch_hull(cs)
def disc(c,ax,v):      # the cable in the plane of the tie, over the width of the strap
    k=(1,2) if ax==0 else (0,1); return [CS.circle(c['r']+.08,40).translate(tuple(float(cut(c['path'],ax,v+e)[i]) for i in k)) for e in (-TW/2,0,TW/2)]
def low(J,x,ids,bars):      # upright tie in the floor channel: round cables and the top bar of a guide
    r=hull(sum((disc(c,0,x) for c in J if c['id'] in ids),[])+[CS.square((1.9,1.9)).translate((y-.95,6.8)) for y in bars]); b=r.bounds(); m=strap(r,bars[0] if bars else (b[0]+b[2])/2,'top')      # drawn in y,z
    return m.transform(np.array([[0,0,1,x],[1,0,0,0],[0,1,0,0]],float))
def flat(J,z,ids,extra=(),head=None,side='side'):      # level tie round the cables that come down at the rear
    r=hull(sum((disc(c,2,z) for c in J if c['id'] in ids),[])+[CS.square((.1,.1)).translate(p) for p in extra]); b=r.bounds(); return strap(r,(b[1]+b[3])/2 if head is None else head,side).translate((0,0,z))
def one(J,q):      # q = one tie from ties() in web/cables.js
    c=[k for k in J if k['id'] in q['ids']]; bar=[q['bar']] if 'bar' in q else []
    if not c: return None
    return low(J,q['at'],q['ids'],bar) if q['ax']=='x' else flat(J,q['at'],q['ids'])
def spec(D,key): return D['ties'][key]
