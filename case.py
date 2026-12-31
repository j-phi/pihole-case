"""Fanless dual Raspberry Pi 4B case. Units mm. X=depth (front->rear), Y=across, Z=up.
Board x -> X, board y -> Z, components face -Y. Run: .venv/bin/python case.py"""
import numpy as np, trimesh, os, json, math, re
from manifold3d import Manifold as M, CrossSection as CS, JoinType
import manifold3d
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
# ---------------- parameters ----------------
SINK_H   = 8.0    # heat sink reserve above board surface (ASSUMED height)
SINK_AIR = 4.0    # minimum free air beyond the reserve (checked)
PCB_T    = 1.4    # ASSUMED (not on drawing)
STANDOFF = 5.0    # underside gap; solder tails ASSUMED <= 3
SLED_T   = 3.0
PITCH    = 35.0
YA       = 22.0   # component face of board A from inner wall
ZB       = 48.0   # height of the port edge: 42 mm below audio jack for plugs
FIT      = 0.2    # sliding clearance per side
WALL     = 3.0
SCREW_PILOT, SCREW_CLR = 2.1, 2.9
X0, X1   = -11.0, 86.0       # cavity
XR       = 88.4              # rear outer face
YIN      = YA+PITCH+15       # cavity width (72)
ZF, ZRI, ZTOP = 3.0, 114.0, 117.0
RAISE    = {'A':8.0}         # extra height under the boards, for gentler bottom-cable bends (A-117mm, B, C: 0)
DZ       = 0.0
# shell lock: 'screws' (two side screws) or 'slide' (drop on SLIDE mm to the rear, push forward under hooks until it clicks)
# cable bay: the case gets longer at the rear. 'full' takes every plug. 'short' takes the bottom plugs and slim Ethernet cables, no USB. All plugs are inside. Cables leave through a gate that drops over them.
LOCKS, SLIDE, BAY_L = ('screws','slide'), 3.5, {'':0,'short':52.8,'full':79.2}      # 8 and 12 vent pitches
REFINE = True     # False: the first version of the style A base, only to compare in the viewer
LOCK, BAY, FINE = 'screws', '', True                  # FINE=False: fewer facets, for the viewer
GATES, CHAN, CHAN_W = ('server','all'), (14,22,30,42,50,58), 6.2     # cable channels across Y, one row or three rows
def set_variant(lock='screws',bay=''):
    global LOCK,BAY,X1,XR
    LOCK,BAY=lock,bay; X1,XR=86.0+BAY_L[bay],88.4+BAY_L[bay]
def dxb(): return BAY_L[BAY]-BAY_L['full']      # rear parts are placed for the full bay and move forward with the wall
def shell_screws(): return [] if LOCK=='slide' else [SX]+[SX_BAY+dxb()]*bool(BAY)
def set_raise(style):        # moves boards, sleds, posts, roof and button together
    global DZ,ZB,ZRI,ZTOP,BTN_Z
    DZ=RAISE.get(style.split(' ')[0],0.0); ZB,ZRI,ZTOP,BTN_Z=48.0+DZ,114.0+DZ,117.0+DZ,105.6+DZ
YP = [YA, YA+PITCH]
HOLES = [(3.5,3.5),(61.5,3.5),(3.5,52.5),(61.5,52.5)]   # official drawing
MOUNTS = ('screws','rivets','snap')   # how a board is held on its sled
# rivets: Essentra SR-2655, hole 2.7-2.8, grip 3.4-4.3, head dia 5.0, anchor 6.4. Grip here = board 1.4 + 2.5 plastic
RIV_HOLE, RIV_GRIP, RIV_POCKET = 2.75, 3.9, 5.6
# snap: two printed pins locate the board (2.7 holes), lips take the plug forces, a cap with two spring arms holds it down
PINS = [HOLES[2],HOLES[3]]; PIN_D = 2.3; LIP = .15; CAP_T = 3.0; ARM_X = (18,44); ARM_W = 8; ARM_T = 1.6
SEG=48
# ---------------- helpers ----------------
def box(x0,x1,y0,y1,z0,z1): return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def U(l): 
    return M.batch_boolean(l, __import__('manifold3d').OpType.Add) if l else M()
def cylY(x,z,y0,y1,d,seg=SEG): return M.cylinder(y1-y0,d/2,d/2,seg).rotate((-90,0,0)).translate((x,y0,z))
def cylX(y,z,x0,x1,d,d2=None): return M.cylinder(x1-x0,d/2,(d2 or d)/2,SEG).rotate((0,90,0)).translate((x0,y,z))
def rrect(x0,x1,y0,y1,r):
    return CS.square((x1-x0-2*r,y1-y0-2*r)).offset(r,JoinType.Round,2.0,96 if FINE else 40).translate((x0+r,y0+r)) if r>0 else CS.square((x1-x0,y1-y0)).translate((x0,y0))
def rr2(x0,x1,y0,y1,rf,rb):   # rounded rect, front (x0) and rear (x1) radii
    c=lambda x,y,r: CS.circle(r,96 if FINE else 40).translate((x,y))
    return CS.batch_hull([c(x0+rf,y0+rf,rf),c(x0+rf,y1-rf,rf),c(x1-rb,y0+rb,rb),c(x1-rb,y1-rb,rb)])
def cavity(st,g=0):           # inner outline, shrunk by g
    return rr2(X0+g,X1-g,g,YIN-g,max(st['ri']-g,.5),max(min(st['ri'],2.5)-g,.5))
def stad(cx,cy,w,h):   # stadium section
    r=min(w,h)/2-1e-3; return rrect(cx-w/2,cx+w/2,cy-h/2,cy+h/2,r)
def onY(cs,y0,y1):     # section (X,Z) -> prism along Y
    return cs.extrude(y1-y0).rotate((90,0,0)).translate((0,y1,0))
def onX(cs,x0,x1):     # section (Y,Z) -> prism along X
    return cs.extrude(x1-x0).transform([[0,0,1,x0],[1,0,0,0],[0,1,0,0]])
def text(s,size,weight='bold'):
    p=TextPath((0,0),s,size=size,prop=FontProperties(family='DejaVu Sans',weight=weight))
    c=CS.even_odd([np.array(q[:-1] if np.allclose(q[0],q[-1]) else q) for q in p.to_polygons()])
    b=c.bounds(); return c.translate((-(b[0]+b[2])/2,-(b[1]+b[3])/2))
def poly(pts): return CS.non_zero([np.array(pts,float)])
# ---------------- reference board (display + checks) ----------------
def board(yp):
    def c(x0,x1,z0,z1,h,y=0): return box(x0,x1,yp-h,yp-y,ZB+z0,ZB+z1)
    pcb=onY(rrect(0,85,0,56,3),yp,yp+PCB_T).translate((0,0,ZB))
    for h in HOLES: pcb-=cylY(h[0],ZB+h[1],yp-1,yp+3,2.7)
    metal=[c(66.6,88,37.95,53.5,13.5),c(70.5,88,20.4,33.6,16),c(70.5,88,2.4,15.6,16),
           c(6.9,15.5,-1.2,6.2,3.2),c(22.9,29.1,-1.4,6.5,3),c(36.4,42.6,-1.4,6.5,3)]
    dark=[c(50.5,57.5,0,12.5,6),cylZ(54,yp-3,ZB-2.5,ZB,6),c(7.1,57.9,50,55,8.5),
          c(0,5.5,16.8,39.2,5.5),c(58.9,64.1,44.8,50,8.5),   # display connector and PoE header: from a photo
          c(45,49,.3,22.7,5.5),
          c(-2.5,12,22.5,33.5,-PCB_T-.2,-PCB_T-1.2)]   # microSD, underside, ASSUMED
    chips=[c(21.75,36.75,25,40,2.4),c(39,50.5,25,40,1.2),c(55.5,61.5,35,41,1),c(55.5,63.5,20,28,1),c(5.4,16.8,37.5,50,2)]
    tails=[c(68,80,2.5,53.5,-PCB_T,-PCB_T-3)]   # solder tail zone ASSUMED
    def sink(cx,cz,w,d,b):
        s=c(cx-w/2,cx+w/2,cz-d/2,cz+d/2,b+1.5,b)
        n=int(w//2.8); 
        for i in range(n):
            x=cx-w/2+(w-1.1)*i/(n-1); s+=c(x,x+1.1,cz-d/2,cz+d/2,SINK_H,b+1.4)
        return s
    sinks=[sink(29.25,32.5,14,14,2.4),sink(44.75,32.5,10,14,1.2),sink(58.5,38,9,9,1),sink(59.5,24,9,9,1)]
    reserve=[c(22.25,36.25,25.5,39.5,SINK_H),c(39.75,49.75,25.5,39.5,SINK_H),c(54,63,33.5,42.5,SINK_H),c(55,64,19.5,28.5,SINK_H)]
    return dict(pcb=pcb,metal=U(metal),dark=U(dark),chips=U(chips),sinks=U(sinks),reserve=U(reserve),tails=U(tails))
def cylZ(x,y,z0,z1,d): return M.cylinder(z1-z0,d/2,d/2,SEG).translate((x,y,z0))
def plugs(yp):   # plug housing envelopes, all at once (ASSUMED sizes)
    L=40
    return dict(
      usbc=box(11.2-6,11.2+6,yp-1.6-3.5,yp-1.6+3.5,ZB-1.2-L,ZB-1.2),
      hdmi0=box(26-6.5,26+6.5,yp-1.5-4.5,yp-1.5+4.5,ZB-1.4-L,ZB-1.4),
      hdmi1=box(39.5-6.5,39.5+6.5,yp-1.5-4.5,yp-1.5+4.5,ZB-1.4-L,ZB-1.4),
      audio=cylZ(54,yp-3,ZB-2.5-L,ZB-2.5,10),
      usbL=box(88.05,128,yp-17.5,yp-.2,ZB+9-8,ZB+9+8), usbR=box(88.05,128,yp-17.5,yp-.2,ZB+27-8,ZB+27+8),
      rj45=box(88.05,128,yp-15.5,yp+.5,ZB+45.75-8,ZB+45.75+8))
# ---------------- shared internals ----------------
def sled(yp,mount='screws'):
    y0,y1=yp+PCB_T+STANDOFF, yp+PCB_T+STANDOFF+SLED_T
    s=onY(rrect(-6.6,83,44+DZ,107+DZ,1.5),y0,y1)
    s-=onY(rrect(-20,54.5,ZB+15,ZB+42,3),y0-1,y1+1)      # air window + microSD finger notch
    s-=onY(rrect(11,54.5,57.5+DZ,95+DZ,3),y0-1,y1+1)
    s-=onY(rrect(68,79,57.5+DZ,95+DZ,3),y0-1,y1+1)
    for h in HOLES: s+=cylY(h[0],ZB+h[1],yp+PCB_T,y0+.1,6)
    if mount=='screws':
        for h in HOLES: s-=cylY(h[0],ZB+h[1],yp-1,y1+1,SCREW_PILOT)
    if mount=='rivets':
        for h in HOLES:   # wide boss with a pocket behind, so that a short rivet can grip
            s+=cone(h,yp+PCB_T,yp+PCB_T+1.3,6,8.8)+cylY(h[0],ZB+h[1],yp+PCB_T+1.3,y0+.1,8.8)
            s-=cylY(h[0],ZB+h[1],yp-1,y1+1,RIV_HOLE)+cylY(h[0],ZB+h[1],yp+RIV_GRIP,y1+1,RIV_POCKET)
    if mount=='snap': s+=snap_features(yp,y0)
    return s
def cone(h,y0,y1,d0,d1): return M.cylinder(y1-y0,d0/2,d1/2,SEG).rotate((-90,0,0)).translate((h[0],y0,ZB+h[1]))
def yz(pts,x0,x1): return onX(poly(pts),x0,x1)      # (Y,Z) outline -> prism along X
def snap_features(yp,y0):
    f=[]; r=y0+.1
    for h in PINS: f+=[cylY(h[0],ZB+h[1],yp-1.9,yp+PCB_T+.1,PIN_D),cone(h,yp-2.5,yp-1.9,PIN_D-.8,PIN_D)]
    z=ZB+56                                          # top edge, opposite USB-C, HDMI and audio
    for x0,x1 in ((1,13),(29,41),(55,65)): f.append(box(x0,x1,yp,r,z+LIP,z+3))
    f+=[box(-3.2,-LIP,yp,r,ZB+z0,ZB+z1) for z0,z1 in ((3.5,13),(43,52))]   # front edge, opposite USB and Ethernet
    for x0,x1 in ((1,4.9),(60.2,69)):                # fixed hooks: the board edge goes under these first
        w=-.25; f.append(yz([(r,ZB+w),(yp+.05,ZB+w),(yp-1.2,ZB+w+1.25),(yp-2.2,ZB+w+1.25),(yp-2.2,ZB-1.6),(yp-1.2,ZB-2.8),(r,ZB-2.8)][::-1],x0,x1))
    zi=z+3-ARM_T; c=yp-CAP_T-.15; tip=z+.6           # spring arms with a catch over the cap
    for x in ARM_X: f.append(yz([(r,z+3),(c-1.7,z+3),(c-1.7,zi-.1),(c-.5,tip),(c,tip),(c,zi),(y0-1.2,zi),(y0,zi-1.2),(r,zi-1.2)],x,x+ARM_W))
    return U(f)
def cap(yp):     # one per board, prints flat. Rests on the board edge and on the two pads at the pin holes
    z=ZB+56; y0=yp-CAP_T; ze=z+1.2
    c=onY(rrect(.4,65.4,z-.6,ze,.5),y0,yp)
    c+=onY(rrect(.4,6.6,z-5.4,ze,1),y0,yp)+onY(rrect(58.6,65.4,z-5.4,ze,1),y0,yp)
    c+=onY(rrect(28,42,z-.6,z+3,1),y0,yp-.2)         # thumb pad
    for h in PINS: c-=cylY(h[0],ZB+h[1],y0-1,yp+1,PIN_D+.4)
    return c
def rivet(h,yp):  # display and check model of SR-2655, closed: body, then push pin
    b=cylY(h[0],ZB+h[1],yp-1.4,yp,5)+cylY(h[0],ZB+h[1],yp,yp+4.2,2.6)+cone(h,yp+4.2,yp+4.9,2.6,3.9)+cone(h,yp+4.9,yp+6.4,3.9,2.2)
    b-=cylY(h[0],ZB+h[1],yp-2,yp+7,1.3)+box(h[0]-.25,h[0]+.25,yp+2.2,yp+7,ZB+h[1]-3,ZB+h[1]+3)+box(h[0]-3,h[0]+3,yp+2.2,yp+7,ZB+h[1]-.25,ZB+h[1]+.25)
    p=cylY(h[0],ZB+h[1],yp-1.9,yp-1.4,3.4)+cylY(h[0],ZB+h[1],yp-1.5,yp+6.1,1.25)
    return b,p
def screwpart(x,y,z,dirn):  # M2.5x8 pan head display, axis +/-Y, y = under-head plane
    s=cylY(0,0,0,8,2.4)+M.batch_hull([cylY(0,0,-1.0,0,4.8),cylY(0,0,-1.45,-1,4.4),cylY(0,0,-1.7,-1.4,3.7)])-box(-1.8,1.8,-2,-1,-.35,.35)-box(-.35,.35,-2,-1,-1.8,1.8)
    if dirn<0: s=s.rotate((0,0,180))
    return s.translate((x,y,z))
SX,SZ,SX_BAY=71,9.5,147   # case screw positions
def mir(m): return m.mirror((0,1,0)).translate((0,YIN,0))     # near side wall -> far side wall
def both(m): return m+mir(m)
def hook_x(): return [2,22,50,80]+{'':[],'short':[101.6,123.6],'full':[96,128,150]}[BAY]
GUIDE_H, GUIDE_LEAD = 40, 3.2                                    # guide posts: height, and how far too far forward the cover can be when it meets them
def guide(a,H=GUIDE_H):        # a hook that goes on upward. The front face of the ledge on the shell slides down its rear face, so the cover comes down in the correct position
    r=a+3.2; q=lambda z,x1,y0,y1: [(x,y,z) for x in (a-1.6,x1) for y in (y0,y1)]
    return M.hull_points(np.array(q(9.5,r,.35,6)+q(H-6,r,.35,3.9)+q(H-3,r-GUIDE_LEAD/2,.35,3.7)+q(H,r-GUIDE_LEAD,1.5,3.5)))
RIB_X=37.5                                                     # click point, between two vent columns
def slide_base(guides=None,H=GUIDE_H):     # guides: the hooks that are also guide posts, default the first and the last. Hooks with 45 degree faces, a front stop on each, and one spring fin on each side
    p=[]
    for a in hook_x():
        p+=[box(a-1.6,a+3.2,3,6,0,11.6),box(a-1.6,a,.35,3.1,0,11.6),yz([(.35,9),(3.1,6.25),(3.1,11.6),(.35,11.6)],a-1.6,a+3.2)]
    if REFINE: p=[U(p)-U([onY(poly([(a-1.7,9.9),(a-.6,11.61),(a-1.7,11.61)]),0,7) for a in hook_x()])]     # slope at the front top edge: catches a cover that is too far back
    x=RIB_X+.7
    if REFINE:        # spring along the layers: a tongue from the second hook, free of the plate (see click_slot). The rails hold the walls, so the tongue does all the bending
        p+=[rail(r) for r in rail_x()]+[guide(a,H) for a in guides or (hook_x()[0],hook_x()[-1])]
        p+=[box(SPR_X-1.6,RIB_X+4.8,3,3+TONGUE,0,18),poly([(SPR_X-1.6,3),(SPR_X+1.4,3),(SPR_X+1.4,4.6),(SPR_X+.2,5.7),(SPR_X-1.6,5.7)]).extrude(18),poly([(TIP-TF-2.45/OPEN,3.1),(TIP-TF,.65),(TIP+TF,.65),(TIP+TF+2.45/SHUT,3.1)]).extrude(18)]
        return both(U(p))
    p+=[box(RIB_X-5,RIB_X+5,2.4,4,0,18),poly([(x-1.8,2.5),(x,.65),(x+1.8,2.5)]).extrude(11).translate((0,0,7))]
    return both(U(p))
SPR_X=25.6                                                     # root of the click spring
def click_slot(): return both(box(SPR_X+.4,RIB_X+5.9,-.3,5.8,-1,ZF+.01))
# click: a long ramp to close, a steep ramp to open. The tongue stays bent by HOLD in the locked position, and that pushes the shell against its front stops
CLICK, HOLD, SHUT, OPEN, TF, TONGUE = .8, .15, .7, 1.1, .15, 1.4      # overlap at the peak, overlap when locked, ramp slopes, half width of the flat tips, tongue thickness
CLICK_H = .65+CLICK                                            # height of the ridge on the shell
TIP = RIB_X+2*TF+(CLICK-HOLD)/OPEN                             # position of the tooth on the tongue
# wedge rails: a rib on the base goes into a groove in the bottom edge of the shell wall. The inner faces are at a small angle, so the slide pulls the wall in until it is flush
RAIL_L, WEDGE, SNUG = 7.2, .07, .03                            # length, slope along X (0.25 mm in one slide), gap when locked
def rail_x(): return [9.4,57.4]+{'':[],'short':[87.4,109],'full':[103.4,135.4]}[BAY]
def rail(a):          # chamfered top: catches a wall that is up to 2.4 mm too far out
    e,f=a+RAIL_L,lambda x: .6-WEDGE*(x-a); q=lambda x: [(x,-1.55,2.9),(x,f(x),2.9),(x,f(x),6.5),(x,f(x)-1.15,7.65),(x,-1.2,7.65),(x,-1.55,7.3)]
    return M.hull_points(np.array(q(a)+q(e)))
def rail_shell(a):    # returns the part to add and the groove to cut
    e,f=a+RAIL_L,lambda x: .6+SNUG-WEDGE*(x-a)
    add=yz([(-.5,3.3),(1.7,3.3),(2.6,4.2),(2.6,8),(0,10.6),(-.5,10.6)],a,e)
    q=lambda x: [(x,-1.75,2),(x,f(x)+1.3+1.0,2),(x,f(x)+1.3,3.3),(x,f(x),4.9),(x,f(x),8),(x,-1.75,8)]
    o=lambda x0,x1,g: M.hull_points(np.array([(x,y,z) for x in (x0,x1) for y,z in ((-1.75,2),(g(x),2),(g(x),8),(-1.75,8))]))
    cut=o(a-SLIDE-.4,a+.01,lambda x:.9)+o(a,e,f)+M.hull_points(np.array([(x,y,z) for x in (a-.01,e+.01) for y,z in ((-1.75,2),(f(x)+1.3,2),(f(x)+1.3,3.3),(f(x),4.9),(-1.75,4.9))]))+o(e-.01,e+.4,lambda x:.9)
    return add,cut
def slide_shell(ch=None):
    ch=ch or CLICK_H
    p=[yz([(-.5,3.3),(2.7,3.3),(2.7,6.3),(0,9),(-.5,9)],a+.1,a+3.2) for a in hook_x()]
    p.append(poly([(RIB_X-TF-(ch+.05)/SHUT,-.05),(RIB_X+TF+(ch+.05)/OPEN,-.05),(RIB_X+TF,ch),(RIB_X-TF,ch)]).extrude(16).translate((0,0,3.3)))
    p+=[rail_shell(a)[0] for a in rail_x()]
    return both(U(p))
def slide_cut(): return both(U([rail_shell(a)[1] for a in rail_x()]))
def bay_base():       # guides, strap fin, and the two grooved posts that hold the gate
    g=XR-6.7; p=[]; a,tx={'short':(106,108),'full':(126,113)}[BAY]
    fin=box(a,a+18,34.5,37.3,0,62)+onX(poly([(33.4,2.9),(38.6,2.9),(37.4,4.4),(34.6,4.4)]),a,a+18)
    if REFINE: fin+=onX(poly([(33.3,0),(38.5,0),(37.3,36),(34.5,36)]),a,a+18)      # wide foot: a strap can also pull sideways
    for z in (22,43): fin-=box(a+7,a+11,30,42,z,z+13)
    p.append(fin)
    for y in GUIDES: p.append(box(tx,tx+3,y-.7,y+.7,0,8.6))
    for q in (0,1):
        y0=36-33.4 if q==0 else 36+29.4
        t=box(g-2.2,g+4.1,y0,y0+4,0,20); t-=box(g-.1,g+2.4,36-31,36+31,2.99,30)+box(g+2.3,g+5,36-31.05,36+31.05,SHO-.1,30); p.append(t)      # the wall behind the groove is lower: the shoulder of the gate rests on it
    return U(p)
GUIDES=(10,16.2,28.5,41.4,47.7,60)      # between the bottom cables
def gate(kind):       # drops over the cables from above; the base plate closes the channels
    g=XR-6.7; h={'server':9.6,'all':22.2}[kind]
    p=box(g+2.2,XR-.1,36-26.7,36+26.7,3.1,25.3)+box(g,g+2.3,36-30.8,36+30.8,3.1,27.5)+shoulders(g)+box(g,XR-.1,36-26.7,36+26.7,ZF-FOOT+.1,3.2)
    for y in CHAN:
        p-=box(g-1,XR+1,y-CHAN_W/2,y+CHAN_W/2,0,h-CHAN_W/2)+cylX(y,h-CHAN_W/2,g-1,XR+1,CHAN_W)
        p-=poly_cone(y,h,g)
    return top_mark(p,g)
# the gate fits one way only. Turned or upside down, its shoulders stop on the posts. The dividers go into shallow recesses in the floor, so that the base shows the position
SHO, FOOT = 11.0, .8      # underside of the shoulders, depth of the recesses
def shoulders(g): return both(box(g+.5,g+3.7,5.2,10,SHO,27.5))      # on the outside face, clear of the print bed
def feet(): g=gate('all'); return g.slice(ZF-.3)      # outline of all dividers
def recesses(): return feet().offset(.25,manifold3d.JoinType.Round).extrude(FOOT+2).translate((0,0,ZF-FOOT))
def top_mark(p,g,k=.7): return p-ENG['top'].scale((k,k)).rotate(90).translate(((g+2.3+XR-.1)/2,36)).extrude(3).translate((0,0,25.3-.5)).trim_by_plane((1,0,0),g+2.3)      # reads from the rear. The closed cover hides it
def poly_cone(y,h,g):   # flared mouths, so that no sharp edge touches a cable
    w=CHAN_W/2; f=lambda x0,x1,e0,e1: M.hull_points(np.array([(x,y+sg*(w+e),z) for x,e in ((x0,e0),(x1,e1)) for sg in (-1,1) for z in (0,h-w)]+[(x,y+(w+e)*math.cos(t),h-w+(w+e)*math.sin(t)) for x,e in ((x0,e0),(x1,e1)) for t in np.linspace(0,math.pi,13)]))
    return f(g-.01,g+.3,.3,0)+f(XR-.9,XR,0,.8)      # small mouth on the print bed side: the bars between the channels are 1.2 mm wide there and touch the bed
# engraved lettering and icons: outlines made by engrave.py
ENG={k:CS.non_zero([np.array(p) for p in v]) for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'engrave.json'))).items()}
def on_floor(k,x,y,d=.5): return ENG[k].translate((x,y)).extrude(d+1).translate((0,0,ZF-d))
def underneath(k,x,y,d=.4): return ENG[k].mirror((1,0)).translate((x,y)).extrude(d+1).translate((0,0,-1))      # reads from below
def close_marks(low_top,d=.4):     # the steps to close the shell, inside both side walls, just above the lower vents
    k='close' if BAY=='full' else 'close2'; at=((X0+X1)/2,low_top+7.5)
    return onY(ENG[k].translate(at),YIN-1,YIN+d)+onY(ENG[k+'_r'].mirror((1,0)).translate(at),-d,1)
LAND, LAND_L = (-11.7,-10.9), 8.5                              # landing line: all of it shows in front of a cover that is in the correct position to lower. The locked cover hides it
def details(sl):      # what is cut into the base plate, and what stands on it
    cut=[on_floor('primary',38.5,22),on_floor('secondary',38.5,58)]                      # which Pi goes where
    cut+=[cylZ(x,y,-1,.8,10.4) for x in (-5,XR-9) for y in (6,66)]                        # seats for 10 mm rubber feet
    cut.append(underneath('underside',(-14+XR)/2,36))                                    # name of the case
    if sl: cut.append(ENG['lock'].rotate(-90).translate((-11.2,YIN/2)).extrude(1.5).translate((0,0,ZF-.5)))    # along the front edge, in front of the sled posts
    if sl: cut+=[box(*LAND,y0,y1,ZF-.5,ZF+1) for y0,y1 in ((-2.2,LAND_L),(YIN-LAND_L,YIN+2.2))]      # landing line, from each front corner to the text
    card=box(20,35,36.4,43.6,1,10)                                                       # holder for two spare microSD cards. Starts inside the floor: it must not fill the underside lettering
    for y in (38.6,41.4): card-=box(21.7,33.3,y-.65,y+.65,ZF,11)+onX(poly([(y-1.15,10.01),(y+1.15,10.01),(y+.65,9.4),(y-.65,9.4)]),21.7,33.3)
    card-=onY(ENG['card'].translate((27.5,6.5)),35,36.8)+onY(ENG['card'].mirror((1,0)).translate((27.5,6.5)),43.2,45)      # card icon on both long walls
    return U(cut),card
def chassis(style):
    b=style['base_cs'].extrude(ZF); sl=LOCK=='slide'; fx=-8.4 if sl else -9; ref=REFINE and 'refine' in style
    lip=(cavity(style,.25)-cavity(style,2.25)).extrude(6)
    if not BAY:
        for yp in YP: lip-=box(80,100,yp-19,yp+2.6,ZF,20)
    if sl: lip^=box(X1-2.5,X1+1,4,YIN-4,-1,20)            # the hooks locate the sides and the front
    if BAY: lip-=box(XR-12,XR,36-33.6,36+33.6,ZF,20)          # open for the cables and the gate
    b+=lip
    for yp in YP:
        g0,g1=yp+PCB_T+STANDOFF-FIT, yp+PCB_T+STANDOFF+SLED_T+FIT
        b+=onY(poly([(85.6,0),(85.6,104+DZ),(72,104+DZ),(45,0)]),g1,g1+2.4)
        b+=onY(poly([(fx,0),(fx,64+DZ),(-2,64+DZ),(14,0)]),g1,g1+2.4)
        b+=box(80.6,85.6,g0-2.4,g1+.1,0,104+DZ)-box(70,83.2,g0,g1,44+DZ,200)
        b+=box(fx,-3.6,g0-2.4,g1+.1,0,64+DZ)-box(-6.8,5,g0,g1,44+DZ,200)
        if ref:
            for x0,x1,zt in ((80.6,85.6,104+DZ),(-7.2 if sl else fx,-3.6,64+DZ)):      # the front wall passes the front posts when it slides
                e=g1+2.4; b+=yz([(g0-4.6,0),(g0-2.3,0),(g0-2.3,7.6),(g0-2.4,7.6),(g0-4.6,3)],x0,x1)       # wide foot
                if yp==YP[0]: b+=yz([(e-.1,0),(e+2,0),(e+2,3),(e,7.6),(e-.1,7.6)],x0,x1)
                b-=yz([(g0,zt-3),(g1,zt-3),(g1+.9,zt+.01),(g0-.9,zt+.01)],x0-2,x1+1)                       # funnel for the sled
    for x in shell_screws(): b+=both(box(x-5,x+5,.25,10,0,SZ+5))
    for x in shell_screws(): b-=both(cylY(x,SZ,-1,9,SCREW_PILOT))      # drilled last: the sled guides cross here
    if sl:
        if REFINE: b-=click_slot()
        b+=slide_base()
    if BAY: b+=bay_base()
    elif sl: b+=box(85.5,XR,YP[0]+2.9,YP[1]-19.3,0,ZB+56.7)    # rear strip stands on the base, not on the shell
    else: b-=box(85.75,87.45,YP[0]+3.5,YP[1]-20,.8,ZF+.01)     # tongue slot for the shell's rear centre strip
    if ref:
        for yp in YP:      # lip behind the rear edge of the board, below the overhanging ports: takes the pull on a plug
            q=yp+PCB_T+STANDOFF-FIT-2.4; zb=ZB+3; zt=104+DZ
            sec=poly([(82.4,q+.1),(84,yp+1.7),(85.2,yp+1.7),(85.2,yp+.15),(87.4,yp+.15),(87.4,yp+2.45),(85.8,yp+2.45),(85.8,q+.1)])
            r=sec.extrude(zt-zb+9).translate((0,0,zb-9))
            r-=yz([(yp-1,zb-9.1),(q,zb-9.1),(q,zb-7),(yp-1,zb-1)],82,88)+onY(poly([(85.8,zb-9.1),(88,zb-9.1),(88,zb-4),(85.8,zb-6.2)]),yp-1,q)      # 45 degree start
            r-=onY(poly([(85.19,zt-2),(86.3,zt+.1),(85.19,zt+.1)]),yp-1,yp+1.69)                                                        # lead-in for the board
            b+=r
    if ref: cut,card=details(sl); b=b-cut+card     # last, so that nothing fills the seats
    if BAY: b-=recesses()
    return b
def shell(style,vents):
    s=style['outer']-cavity(style).extrude(ZRI-ZF+.01).translate((0,0,ZF-.01))
    if BAY: s-=box(X1-1,XR+1,36-27,36+27,-1,25.6)              # notch for the gate
    elif LOCK=='slide': s-=box(X1-6,XR+20,YP[0]-19,YP[1]+2.6,-1,ZB+57)
    else:
        for yp in YP: s-=box(X1-6,XR+20,yp-19,yp+2.6,-1,ZB+57)
    s-=vents
    for yp in YP:   # hold-down ribs over the sleds
        y=yp+PCB_T+STANDOFF
        for x in (4,64): s+=box(x,x+10,y,y+SLED_T,107.4+DZ,ZRI+.5)
    if not BAY and LOCK=='screws': s+=box(X1+.05,87.2,YP[0]+3.8,YP[1]-20.3,1,ZF+1)       # rear tongue
    for x in shell_screws(): s-=cylY(x,SZ,-20,YIN+20,SCREW_CLR)+cylY(x,SZ,-20,-1.5,5.8)+cylY(x,SZ,YIN+1.5,YIN+20,5.8)
    if LOCK=='slide':
        s=s+slide_shell()-slide_cut()
        for yp in YP:   # relief in the front wall: the front posts pass here before the shell slides forward
            z=64+DZ+2.4; s-=onY(poly([(X0+.1,2),(X0+.1,z),(X0,z),(X0-1.4,z-1.4),(X0-1.4,2)]),yp+3.3,yp+12.5)
    return s
def prism(csf,prof):  # stack convex slices (inset,z)
    pts=[]
    for i,z in prof:
        for p in csf(i).to_polygons()[0]: pts.append((p[0],p[1],z))
    return M.hull_points(np.array(pts))
AREA={}
def vent_group(n,cs_list): AREA[n]=AREA.get(n,0)+sum(c.area() for c in cs_list)
def sides(cs_list,depth=None):
    c=CS.batch_boolean(cs_list,__import__('manifold3d').OpType.Add) if len(cs_list)>1 else cs_list[0]
    if depth: return onY(c,-10,-WALL+depth)+onY(c,YIN+WALL-depth,YIN+10)
    return onY(c,-10,2)+onY(c,YIN-2,YIN+10)
def near_screw(x,z,r): return any(abs(x-q)<r+4.2 and abs(z-SZ)<r+4.2 for q in shell_screws())
def roof(cs_list): 
    return CS.batch_boolean(cs_list,__import__('manifold3d').OpType.Add).extrude(20).translate((0,0,ZRI-1))
def front(cs_list,x0=-30,x1=X0+1): return onX(CS.batch_boolean(cs_list,__import__('manifold3d').OpType.Add),x0,x1)
# ---------------- styles ----------------
# front power button: C&K 8225SHZBE (DPDT momentary). Body 12.70 x 11.43 x 10.41, terminals 3.94,
# 1/4-40 bushing 6.35 long, plunger dia 3.10 x 5.54 (datasheet p. A-28). Body face seats at X=BX.
BX, BTN_Y, BTN_Z = -4.0, 6.3, 105.6
set_raise('A')
def switch():
    s=box(BX,BX+10.41,BTN_Y-6.35,BTN_Y+6.35,BTN_Z-5.715,BTN_Z+5.715)
    s+=cylX(BTN_Y,BTN_Z,BX-6.35,BX+.1,6.3)+cylX(BTN_Y,BTN_Z,BX-6.35-5.54,BX,3.1)+cylX(BTN_Y,BTN_Z,BX-6.2,BX-4.02,9.1)
    for z in (-2.415,2.415):      # turned 90 degrees: clears the Pi 1 lead when the shell slides
        for y in (-4.7,0,4.7): s+=box(BX+10.3,BX+14.35,BTN_Y+y-.38,BTN_Y+y+.38,BTN_Z+z-1,BTN_Z+z+1)
    return s
LOOK_RIB=6.9   # rib diameter of the look-only button in the 6.6 hole: light press fit, tune with sandpaper
def look_only(y,z,face,rib):
    """Same face and height as the working cap. Bottoms on the pocket floor; push out from inside through the hole."""
    s=face+cylX(y,z,-16.5,BX-4,11.2)+cylX(y,z,BX-4.1,BX-.2,6.3)
    r=(cylX(y,z,BX-4.1,BX-1.2,rib)+cylX(y,z,BX-1.2,BX-.2,rib,6.2))^(box(-20,0,y-.4,y+.4,z-5,z+5)+box(-20,0,y-5,y+5,z-.4,z+.4))
    return s+r
def style_A(button=True):
    f=lambda i: rrect(-14+i,XR-i,-3+i,YIN+3-i,2.5)
    st=dict(ri=2.5,outer=prism(f,[(0,ZF),(0,ZTOP-.8),(.8,ZTOP)]),base_cs=f(0))
    P=6.6; xs=[37.5+P*(i-6.5) for i in range({'':14,'short':22,'full':26}[BAY])]; ys=[36+P*(i-4.5) for i in range(10)]
    circ=lambda a,b:CS.circle(2.5,32 if FINE else 18).translate((a,b))
    top=[circ(x,y) for x in xs for y in ys]
    up=[circ(x,92.4+DZ+P*k) for x in xs for k in range(3)]
    rows=6 if DZ>=6.6 else 5
    lo=[circ(x,12+P*k) for x in xs for k in range(rows) if not near_screw(x,12+P*k,2.5)]
    fr=[circ(y,12+P*k) for y in ys for k in range(rows)]
    k=14/len(xs); vent_group('A_roof',top); vent_group('A_up',up*2); AREA['A_roof']*=k; AREA['A_up']*=k;   # exhaust: only the vents above the boards count
    vent_group('A_low',lo*2+fr)
    v=roof(top)+sides(up)+sides(lo)+front(fr)
    dy,dz=ys[0],92.4+DZ+2*P
    assert abs(dy-BTN_Y)<.01 and abs(dz-BTN_Z)<.01
    # one shell for both button versions, so the switch can be added later without a reprint
    st['shell']=shell(st,v)+box(X0-.5,BX,-.5,13.2,BTN_Z-7.2,ZRI+.5)-cylX(dy,dz,-30,BX-4,11.6)-cylX(dy,dz,-30,BX+1,6.6)
    st['shell']-=box(BX,BX+11,-.4,.1,dz-6.2,dz+6.2)      # relief for the switch body
    face=cylX(dy,dz,-17.0,-16.5,10.2,11.2)
    if LOCK=='slide': st['shell']-=close_marks(12+P*(rows-1)+2.5)
    if button:
        cap=cylX(dy,dz,-16.5,-13.0,11.2)+face-cylX(dy,dz,-15.92,-12,3.15)
        st['accents']=[('accent-button-cap',cap,'PCTG'),('switch',switch(),None,'#30343a')]
    else: st['accents']=[('accent-button-look-only',look_only(dy,dz,face,LOOK_RIB),'PCTG')]
    st['colors']=dict(shell='#e9e6dc',base='#c9c6bc',accent='#4f7a52',sled='#d8d5cb'); st['refine']=1; return st
def style_B():
    f=lambda i: rr2(-14+i,XR-i,-3+i,YIN+3-i,8-i,4-i)
    st=dict(ri=5,outer=prism(f,[(0,ZF),(0,ZTOP-2.4),(2.4,ZTOP)]),base_cs=rrect(-17,XR+.6,-6,YIN+6,10))
    xs=[-2+10*i for i in range(9)]
    top=[stad(x,y,6,29) for x in xs for y in (18.5,53.5)]
    up=[stad(x,100,6,16) for x in xs]
    lo=[stad(x,(23.5 if x<60 else 29),6,(29 if x<60 else 18)) for x in xs]
    fr=[stad(y,17,6,16) for y in (11,21,31,41,51,61)]
    vent_group('B_roof',top); vent_group('B_up',up*2); vent_group('B_low',lo*2+fr)
    v=roof(top)+sides(up)+sides(lo)+front(fr)
    # inlaid label plate, printed face down (3 colours, first 0.6 mm only). PCTG: it sits near Pi 1's sinks
    acc=[]; y0=-WALL-.8
    v+=onY(rrect(-2,80,45,87,5),-10,-WALL+1.2)
    plate=onY(rrect(-1.8,79.8,45.2,86.8,4.8),y0,-WALL+1.1)
    for x in (4,74):
        v+=cylY(x,66,-10,2,6); plate+=cylY(x,66,-WALL+1,.6,5.95)
    g=text('2×Pi4',15).translate((28,74))
    for x,t in ((11.2,'PWR'),(26,'HDMI0'),(39.5,'HDMI1'),(54,'A/V')):
        g+=text(t,3.9 if len(t)<5 else 3.3).translate((x,57)); g+=poly([(x-2.4,53),(x+2.4,53),(x,48.5)])
    ar=poly([(65.5,62),(70.5,62),(70.5,71),(75,71),(68,81),(61,71),(65.5,71)])
    g=onY(g,y0,y0+.6); ar=onY(ar,y0,y0+.6)
    acc+=[('label-plate',plate-g-ar,'PCTG','#26292b'),('label-text',g,'PCTG','#e8e9e6'),('label-arrow',ar,'PCTG','#ff5a1f')]
    for k,yp in enumerate(YP):
        cy=yp-3.5
        v+=cylX(cy,44,-30,0,12)+cylX(cy,44,-14.01,-12.6,26.4)
        d=cylX(cy,44,-15.2,-12.7,26)+(cylX(cy,44,-12.8,-10,11.9,11.7))
        num=text(str(2-k),17).mirror((1,0)).translate((cy,44))
        d-=onX(num,-20,-14.2)
        acc.append((f'disc-{2-k}',d,'PLA'))
    st['shell']=shell(st,v); st['accents']=acc
    st['colors']=dict(shell='#dcdedb',base='#ff5a1f',accent='#ff5a1f',sled='#9ea3a3'); return st
def style_C():
    XFc=-17
    f=lambda i: rr2(XFc+i,XR-i,-3+i,YIN+3-i,14-i,5-i)
    r=9; prof=[(0,ZF)]+[(r*(1-math.cos(t)),ZTOP-r*(math.sin(math.pi/4)-math.sin(t))) for t in np.linspace(0,math.pi/4,9)]
    st=dict(ri=7.5,outer=prism(f,prof),base_cs=f(0))
    P=4.8; W=2.4; xs=[37.0+P*(i-8) for i in range(17)]
    top=[stad(x,y,W,30) for x in xs for y in (19,53)]
    up=[stad(x,93,W,26) for x in xs]
    lo=[stad(x,(26 if not near_screw(x,SZ,1) else 31),W,(36 if not near_screw(x,SZ,1) else 26)) for x in xs]
    vent_group('C_roof',top); vent_group('C_up',up*2); vent_group('C_low',lo*2)
    groove=[stad(x,(8+106)/2,W,98) if not near_screw(x,SZ,1) else stad(x,(18+106)/2,W,88) for x in xs]
    v=roof(top)+sides(up)+sides(lo)+sides(groove,1.2)
    # dovetail channel, open at the bottom; base plate retains the wood-look panel
    def dove(g): # section in X,Y
        return poly([(XFc-.01,36-22-g),(XFc-.01,36+22+g),(XFc+3+g,36+24+g),(XFc+3+g,36-24-g)])
    v+=dove(.2).extrude(83-ZF+1).translate((0,0,ZF-1))
    st['shell']=shell(st,v)
    pnl=dove(0).extrude(79.6).translate((0,0,ZF+.1))
    for y in range(18,58,6): pnl-=box(XFc-1,XFc+.7,y-.4,y+.4,0,90)   # plank grooves
    st['accents']=[('wood-panel',pnl,'PLA')]
    st['colors']=dict(shell='#1c1c1d',base='#1c1c1d',accent='#a8703f',sled='#2b2b2d'); return st
STYLES={'A-117mm':('Rams grid, compact',style_A),'A':('Rams grid',style_A),'B':('Teenage',style_B),'C':('Terra slats',style_C)}
# ---------------- test print ----------------
def coupon():
    # board plane = XY here. plate 3, bosses 5: same as the sled
    p=rrect(-4,83,-4,58,2).extrude(3)-rrect(10,55,10,46,3).extrude(9).translate((0,0,-3))-rrect(67,79,10,46,3).extrude(9).translate((0,0,-3))
    for h in HOLES: p+=M.cylinder(5.1,3,3,SEG).translate((h[0],h[1],2.9))
    for h in HOLES: p-=M.cylinder(20,SCREW_PILOT/2,SCREW_PILOT/2,SEG).translate((h[0],h[1],-1))
    # rear window gauge at the true shell position (x 86-88.4)
    p+=box(82,88.4,-4,60,0,3)+box(86,88.4,-4,60,0,8+PCB_T-2.6)+box(86,88.4,57,60,0,8+PCB_T+19)
    for x in (11.2,26,39.5,54): p-=poly([(x-1.5,-5),(x+1.5,-5),(x,-1.5)]).extrude(9).translate((0,0,-1))
    return p
def groove_gauge():
    w=SLED_T+2*FIT
    return box(0,8,0,w+4.8,0,15)-box(2.4,9,2.4,2.4+w,-1,16)
def latch_test(sh):       # slice of the slide lock with a hook, a guide post, the click and two wedge rails on each side. sh = shell with the slide lock. Returns the base and the clip
    x0,x1,H=5.4,68,42     # with 42 mm walls the clip bends as much as the wall of the full shell
    cut=box(x0,x1,-20,YIN+20,-5,60); win=lambda z0,z1: box(x0+12,x1-9,15,YIN-15,z0,z1)
    arrow=lambda z: (poly([(x0+1.5,YIN/2),(x0+7,YIN/2-5.5),(x0+7,YIN/2+5.5)])).extrude(2).translate((0,0,z))      # both arrows point to the front
    b=box(x0,x1,-3,YIN+3,0,ZF)-click_slot()-win(-1,ZF+1)+(slide_base((50,),H-6)^cut)-arrow(ZF-.6)
    m=(sh^box(x0,x1,-20,YIN+20,ZF,H))+box(x0,x1,-3,YIN+3,H,H+3)-win(H-1,H+4)-arrow(H+2.4)
    v=U([box(a,b,y,y+3,ZF+.01,H)-m for y in (-3,YIN) for a,b in ((x0,x0+1.2),(x1-2.4,x1))])      # the cuts go through vents: close these vents at both ends, because a part of an arch starts in the air
    return b,m+U([q for q in v.decompose() if q.bounding_box()[4]-q.bounding_box()[1]>2.9])
# ---------------- export ----------------
def tm(m):
    q=m.to_mesh(); return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
def onbed(m): 
    b=m.bounding_box(); return m.translate((-(b[0]+b[3])/2,-(b[1]+b[4])/2,-b[2]))
def hexrgb(h): return [((v+.055)/1.055)**2.4 if v>.04 else v/12.92 for v in (int(h[i:i+2],16)/255 for i in (1,3,5))]+[1.0]
def mount_parts(i,yp,mount,col):   # sled and fasteners for one board
    p=[(f'sled-{i+1}',sled(yp,mount),col)]
    for j,h in enumerate(HOLES):
        if mount=='screws': p.append((f'screw-{i+1}{j+1}',screwpart(h[0],yp,ZB+h[1],1),'#b9bcc0'))
        if mount=='rivets': b,q=rivet(h,yp); p+=[(f'rivet-body-{i+1}{j+1}',b,'#1d1e20'),(f'rivet-pin-{i+1}{j+1}',q,'#1d1e20')]
    if mount=='snap': p.append((f'cap-{i+1}',cap(yp),col))
    return p
def old_bases():      # first version, for the comparison in the viewer
    global REFINE
    REFINE=False; o={(h,lk,bay):[m for n,m,c in build({h:STYLES[h]},'screws',lk,bay)[h] if n=='base'][0] for h in ('A','A-117mm') for lk in LOCKS for bay in BAY_L}; REFINE=True; return o
def build(styles=None,mount='screws',lock='screws',bay=''):
    set_variant(lock,bay); out={}
    for k,(name,fn) in (styles or STYLES).items():
        set_raise(k); st=fn(); parts=[('shell',st['shell'],st['colors']['shell']),('base',chassis(st),st['colors']['base'])]
        for i,yp in enumerate(YP):
            parts+=mount_parts(i,yp,mount,st['colors']['sled'])
        for q,x in enumerate(shell_screws()): parts+=[(f'screw-case-{2*q+1}',screwpart(x,-1.5,SZ,1),'#b9bcc0'),(f'screw-case-{2*q+2}',screwpart(x,YIN+1.5,SZ,-1),'#b9bcc0')]
        for a in st['accents']: parts.append((a[0],a[1],a[3] if len(a)>3 else st['colors']['accent']))
        out[k]=parts
        if k=='A-117mm': AREA.update({k+q:AREA.pop('A'+q) for q in ('_roof','_up','_low')})
    set_raise('A'); set_variant(); return out
# compact geometry for the viewer, three.js axes (x, z, -y): 16 bit positions in the bounding box, sorted, stored as differences, deflated
import base64, zlib
def pk(m):
    q=m.to_mesh(); v=q.vert_properties[:,:3][:,[0,2,1]]*np.array([1,1,-1]); lo=v.min(0); sc=(v.max(0)-lo)/65535; v=np.round((v-lo)/sc).astype(int)
    o=np.lexsort(v.T); inv=np.empty(len(o),int); inv[o]=np.arange(len(o)); t=inv[q.tri_verts]; t=t[np.argsort(t.min(1),kind='stable')]
    a=np.diff(v[o],axis=0,prepend=0).astype('<i2').T.tobytes(); b=np.diff(t.ravel(),prepend=0).astype('<i4').reshape(-1,3).T.tobytes()
    return dict(z=base64.b64encode(zlib.compress(a+bytes(-len(a)%4)+b,9)).decode(),n=len(v),t=len(t),o=[round(float(x),6) for x in lo],s=[float('%.8g'%x) for x in sc],cm3=round(m.volume()/1000,1))
if __name__=='__main__':
    os.makedirs('models',exist_ok=True)
    allp=build(); BC=dict(pcb='#1f6b3a',metal='#c3c7cb',dark='#1b1b1d',chips='#3a3a3e',sinks='#4a4d52')
    for k,parts in allp.items():
        set_raise(k); d=f'print/style-{k}'; os.makedirs(d,exist_ok=True)
        for n,m,c in parts:
            if n.startswith(('screw','switch')) or n in('sled-1','sled-2'): continue
            if n.startswith('label'):
                tm(m.translate((-39,3.8,-66)).rotate((90,0,0))).export(f'{d}/{n}.stl'); continue
            if n=='shell': p=m.rotate((180,0,0))
            elif n=='base': p=m
            elif n=='wood-panel': p=m.rotate((0,90,0))
            else: p=m.rotate((0,-90,0))    # face discs down
            tm(onbed(p)).export(f"{d}/{n}.stl")
        sc=trimesh.Scene()
        def add(n,m,c,metal=0.0,rough=.75):
            t=tm(m); t.unmerge_vertices()
            t.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=n,baseColorFactor=hexrgb(c),metallicFactor=metal,roughnessFactor=rough))
            t.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2,[1,0,0])); t.apply_scale(.001)
            sc.add_geometry(t,node_name=n,geom_name=n)
        for n,m,c in parts: add(n,m,c)
        for i,yp in enumerate(YP):
            for n,m in board(yp).items():
                if n in BC: add(f'pi{i+1}-{n}',m,BC[n])
        sc.export(f'models/style-{k}.glb')
        tm(U([m for n,m,c in parts])).export(f'models/style-{k}-assembled.stl')
    set_raise('A'); keep=dict(AREA); look=style_A(False)['accents'][0][1]; AREA.clear(); AREA.update(keep)
    tm(onbed(look.rotate((0,-90,0)))).export('print/style-A/accent-button-look-only.stl')
    if 'A-117mm' in allp: tm(onbed(look.rotate((0,-90,0)))).export('print/style-A-117mm/accent-button-look-only.stl')
    os.makedirs('print/shared',exist_ok=True)      # the sleds fit every style and both heights
    for mt in MOUNTS: tm(onbed(sled(YA,mt).rotate((-90,0,0)))).export(f'print/shared/sled-{mt}-2x.stl')
    tm(onbed(cap(YA).rotate((90,0,0)))).export('print/shared/cap-for-snap-sled-2x.stl')
    # shell lock and cable bay variants: shells, bases, cable exits
    keep=dict(AREA); combos={}
    for h in ('A','A-117mm'):
        for lk in LOCKS:
            for bay in BAY_L:
                AREA.clear(); ps=build({h:STYLES[h]},'screws',lk,bay)[h]; combos[h,lk,bay]={n:m for n,m,c in ps}
                if bay and lk=='screws': keep.update({k.replace(h,h+'+'+bay):v for k,v in AREA.items()})
                sfx={'':'','short':'-shortbay','full':'-bay'}[bay]+'-slide'*(lk=='slide')
                for n in ('shell','base') if sfx else (): tm(onbed(combos[h,lk,bay][n].rotate((180 if n=='shell' else 0,0,0)))).export(f'print/style-{h}/{n}{sfx}.stl')
    AREA.clear(); AREA.update(keep); set_variant('screws','full'); gates={k:gate(k) for k in GATES}; set_variant()
    for k,n in (('server','server'),('all','everything')): tm(onbed(gates[k].rotate((0,-90,0)))).export(f'print/shared/cable-exit-{n}.stl')
    g={n:pk(m) for n,m in combos['A','screws','full'].items() if n not in('switch','shell','base') and not n.startswith('sled') and not re.match(r'screw-\d',n)}; g['accent-button-look-only']=pk(look)
    mt={k:{n:pk(m) for i,yp in enumerate(YP) for n,m,c in mount_parts(i,yp,k,'')} for k in MOUNTS}
    hull={('tall' if h=='A' else 'low')+'-'+lk+('-'+bay if bay else ''):{n:pk(ps[n].simplify(.005)) for n in ('shell','base')} for (h,lk,bay),ps in combos.items()}
    keep=dict(AREA)
    for (h,lk,bay),m in old_bases().items(): hull[('tall' if h=='A' else 'low')+'-'+lk+('-'+bay if bay else '')]['base0']=pk(m)
    AREA.clear(); AREA.update(keep)
    set_variant('slide','full'); lb,lc=latch_test(combos['A','slide','full']['shell']); set_variant()
    json.dump(dict(parts=g,mount=mt,hull=hull,gate={k:pk(m) for k,m in gates.items()},test=dict(board=pk(onbed(coupon())),gauge=pk(onbed(groove_gauge())),latch0=pk(onbed(lb)),latch1=pk(onbed(lc.rotate((180,0,0)))))),open('web/geom.json','w'))
    os.makedirs('print/test-print',exist_ok=True)
    tp=onbed(coupon())+onbed(groove_gauge()).translate((25,42,0))
    tm(tp).export('print/test-print/fit-and-port-test.stl')
    tm(onbed(lb)).export('print/test-print/latch-test-base.stl')
    tm(onbed(lc.rotate((180,0,0)))).export('print/test-print/latch-test-clip.stl')
    json.dump(AREA,open('models/vent_area_mm2.json','w'))
    for k,parts in allp.items():
        for n,m,c in parts:
            if n[:3] in('she','bas','sle','cap','woo','dis','acc'): print(k,n,'vol cm3 %.1f'%(m.volume()/1000),'pieces',len(m.decompose()),[round(b,1) for b in m.bounding_box()])
    for (h,lk,bay),ps in combos.items(): print(h,lk,bay or 'open',*[f"{n} {ps[n].volume()/1000:.1f} cm3, pieces {len(ps[n].decompose())}, size {[round(ps[n].bounding_box()[i+3]-ps[n].bounding_box()[i],1) for i in range(3)]}" for n in ('shell','base')])
    print(AREA)
