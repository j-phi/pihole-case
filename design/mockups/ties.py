"""Small cable ties (2.5 mm wide, 1.1 mm thick) around the modelled cables, for the preview and the checks of the mock-up."""
from case import *
TW,TT=2.5,1.1; HEAD=(4.6,4.6,3.2)      # strap width and thickness, size of the head
def cut(P,ax,v):      # point of a cable path where the coordinate ax has the value v
    P=np.array(P,float)
    for a,b in zip(P,P[1:]):
        if (a[ax]-v)*(b[ax]-v)<=0 and a[ax]!=b[ax] and a[0]<160: return a+(b-a)*(v-a[ax])/(b[ax]-a[ax])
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
    r=hull(sum((disc(c,0,x) for c in J if c['id'] in ids),[])+[CS.square((1.9,.5)).translate((y-.95,8.2)) for y in bars]); m=strap(r,bars[0],'top')      # drawn in y,z
    return m.transform(np.array([[0,0,1,x],[1,0,0,0],[0,1,0,0]],float))
def flat(J,z,ids,extra=(),head=None,side='side'):      # level tie round the cables that come down at the rear
    r=hull(sum((disc(c,2,z) for c in J if c['id'] in ids),[])+[CS.square((.1,.1)).translate(p) for p in extra]); b=r.bounds(); return strap(r,(b[1]+b[3])/2 if head is None else head,side).translate((0,0,z))
usb=lambda p: [f'pi{p}-usb{k}' for k in ('2a','2b','3a','3b')]
def new_ties(J,x): return [low(J,x,('pi1-usbc','pi1-hdmi0'),(18,)),low(J,x,('pi1-hdmi1','pi1-audio','pi2-usbc','pi2-audio'),(36,)),low(J,x,('pi2-hdmi0','pi2-hdmi1'),(54,))]+[flat(J,36,usb(p)+[f'pi{p}-eth']) for p in (1,2)]
def old_ties(J): return [flat(J,28.5,('pi1-eth','pi2-eth'),((136.8,33.9),(136.8,37.8)),30,'back')]+[flat(J,36,usb(p)) for p in (1,2)]      # one through the lower slot of the column, two loose
