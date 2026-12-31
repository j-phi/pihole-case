"""The four new interiors with the corner lock. The cover drops in 3.5 mm in front of its final position, then a push to the rear locks it.
Not used by case.py: "original" is the first interior. Set the variant with the environment, then run it to check that variant:
STYLE=soft HEIGHT=tall REAR=full LOCK=slide .venv/bin/python interior.py      (HEIGHT tall|low, REAR open|short|full, LOCK slide|screws)

STYLE changes only the look. The lock, the guides, the slots and the sled grooves are the same in all of them:
soft       pill shapes, round tops, curved feet
aqueduct   the soft shapes with rows of equal arches, in line with the vents. The corner posts are buttresses with the curve and the window of the sled supports
bridge     swept supports with vertical hangers, humped lane dividers
brutalist  flat faces, cut corners, sloped feet, shadow lines at the heights of the windows
LOCK=screws uses the original screw cover: no hooks, but guide posts at the front, a lip and screw bosses."""
import sys, os, json, base64, inspect
sys.dont_write_bytecode=True; sys.path.insert(0,os.getcwd())
import case; from case import *
import ties as T
from manifold3d import JoinType
OUT=os.environ.get('OUT','/tmp/lk'); STYLE=os.environ.get('STYLE','soft'); HARD=STYLE=='brutalist'; E0=M()
HEIGHT,REAR,LK=[os.environ.get(k,d) for k,d in (('HEIGHT','tall'),('REAR','full'),('LOCK','slide'))]; assert HEIGHT in('tall','low') and REAR in('open','short','full') and LK in LOCKS
SL=LK=='slide'; S=SLIDE if SL else 0; BY='' if REAR=='open' else REAR; HK_='A' if HEIGHT=='tall' else 'A-117mm'; BUT=STYLE=='aqueduct'; NAME=f'{STYLE}-{HEIGHT}-{LK}-{REAR}'      # BUT: the corner posts are buttresses
COLUMN=bool(os.environ.get('COLUMN'))      # the old strap column. Not needed: the guides hold the cable ties
SRC={}
def redo(f,*ps):      # a changed copy of a function in case.py
    s=SRC.get(f) or inspect.getsource(getattr(case,f))
    for a,b in ps: assert a in s,(f,a); s=s.replace(a,b)
    SRC[f]=s; exec(s,case.__dict__)
case.SHO=17.5; redo('gate',('XR-6.7','XR-10.0'),('return top_mark(p,g)','return p'))      # the cable exit moves 3.3 mm to the front, so the rear wall can drop in front of its final position
if HARD:      # openings of the cable exit with cut corners, not smaller than the round ones
    redo('gate',('+cylX(y,h-CHAN_W/2,g-1,XR+1,CHAN_W)','+yz([(y-CHAN_W/2,h-CHAN_W/2-.01),(y+CHAN_W/2,h-CHAN_W/2-.01),(y+CHAN_W/2,h-1.82),(y+1.29,h),(y-1.29,h),(y-CHAN_W/2,h-1.82)],g-1,XR+1)'))
if HARD: redo('poly_cone',('[(x,y+(w+e)*math.cos(t),h-w+(w+e)*math.sin(t)) for x,e in ((x0,e0),(x1,e1)) for t in np.linspace(0,math.pi,13)]','[(x,y+q*(u+k*e),v+j*e) for x,e in ((x0,e0),(x1,e1)) for q in (-1,1) for u,k,v,j in ((w,1,h-1.82,.41),(1.29,.41,h,1))]'))
redo('details',('if sl: cut','if 0: cut'),('cylZ(x,y,-1,.8,10.4)','cylZ(x,y,-1,.4,10.4)'),('card=box(20,35,36.4,43.6,1,10)','card=card_body()'),
     ('y+.65,ZF,11)','y+.65,8,20)'),('(y-1.15,10.01),(y+1.15,10.01),(y+.65,9.4),(y-.65,9.4)','(y-1.15,15.01),(y+1.15,15.01),(y+.65,14.4),(y-.65,14.4)'),
     ("ENG['card'].translate((27.5,6.5))","ENG['card'].translate((27.5,9.6))"),("mirror((1,0)).translate((27.5,6.5))","mirror((1,0)).translate((27.5,9.6))"))      # 5 mm taller: the icon is on the flat face, clear of the foot and of the top edge
redo('chassis',('b+=yz([(g0-4.6,0),(g0-2.3,0),(g0-2.3,7.6),(g0-2.4,7.6),(g0-4.6,3)],x0,x1)','pass'),('if yp==YP[0]: b+=yz','if 0: b+=yz'),
     ('b+=onY(poly([(85.6,0),(85.6,104+DZ),(72,104+DZ),(45,0)]),g1,g1+2.4)','b+=fin(g1,1)'),('b+=onY(poly([(fx,0),(fx,64+DZ),(-2,64+DZ),(14,0)]),g1,g1+2.4)','b+=fin(g1,0)'))
def corbel(yp,q,zb):      # the lip grows out of the tower in one arc, never flatter than 45 degrees
    if HARD: return yz([(yp-1,zb-9.1),(q,zb-9.1),(q,zb-7),(yp-1,zb-1)],82,88)+onY(poly([(85.8,zb-9.1),(88,zb-9.1),(88,zb-4),(85.8,zb-6.2)]),yp-1,q)
    a=np.linspace(0,np.pi/4,17); arc=lambda w: [(w*(1-math.cos(t))/(1-math.cos(np.pi/4)),w/(1-math.cos(np.pi/4))*math.sin(t)) for t in a]
    return yz([(yp-.2,zb-9.2),(q,zb-9.2)]+[(q-u,zb-9.1+v) for u,v in arc(q-yp+.2)],82,88)+onY(poly([(88,zb-9.2),(88,zb-9.1+arc(2.4)[-1][1])]+[(85.6+u,zb-9.1+v) for u,v in arc(2.4)[::-1]]+[(85.6,zb-9.2)]),yp-1,q)
case.corbel=corbel
redo('chassis',('r-=yz([(yp-1,zb-9.1),(q,zb-9.1),(q,zb-7),(yp-1,zb-1)],82,88)+onY(poly([(85.8,zb-9.1),(88,zb-9.1),(88,zb-4),(85.8,zb-6.2)]),yp-1,q)','r-=corbel(yp,q,zb)'))
redo('chassis',("fx=-8.4 if sl else -9","fx=-8.4"),("lip^=box(X1-2.5,X1+1,4,YIN-4,-1,20)","lip=M()"),("b+=lip","b+=lip_soft(lip)"),("b+=both(box(x-5,x+5,.25,10,0,SZ+5))","pass"),("b-=both(cylY(x,SZ,-1,9,SCREW_PILOT))","pass"),
     ("elif sl: b+=box(85.5,XR,YP[0]+2.9,YP[1]-19.3,0,ZB+56.7)","elif sl: pass"),("if REFINE: b-=click_slot()","b-=click_slot()"),("if BAY: b-=recesses()","pass"))
# open rear with the slide lock: the rear wall behind the towers is on the base (rear_wall). The recess for the front posts goes away, because the cover now moves away from them
redo('shell',("YP[1]+2.6,-1,ZB+57)\n    else","YIN,-1,REAR_Z+.3+DZ)\n    else"),("s-=onY(poly([(X0+.1,2)","_=onY(poly([(X0+.1,2)"))
redo('close_marks',("'close' if","'push' if"),("else 'close2'","else 'push2'"))
case.REAR_Z=107.7      # top of the rear wall on the base, above the sleds
set_variant(LK,BY); set_raise(HK_); RI,XR=case.X1,case.XR; G=XR-10.0; TOP=64+case.DZ
rect=lambda x0,x1,y0,y1: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
cs=lambda p: CS([[tuple(map(float,q)) for q in p]]); one=lambda c: c.to_polygons()[0]
# ---------------- the shared shape
def pill(L,R,n=16):      # round ends, or cut corners in the brutalist version
    if HARD: h,k=L/2,R*.45; return np.array([(h,-R+k),(h,R-k),(h-k,R),(-h+k,R),(-h,R-k),(-h,-R+k),(-h+k,-R),(h-k,-R)])
    h=max(L/2-R,0); a=np.linspace(-np.pi/2,np.pi/2,n); return np.r_[np.c_[h+R*np.cos(a),R*np.sin(a)],np.c_[-h-R*np.cos(a),-R*np.sin(a)]]
def at(p,x,y,t=0): c,q=math.cos(t),math.sin(t); return p@np.array([[c,q],[-q,c]])+[x,y]
def loft(rings): return U([M.hull_points(np.array([(x,y,z) for z,p in (a,b) for x,y in p])) for a,b in zip(rings,rings[1:])])
def dome(L,R,z0,z1,l,r,n=9):
    if HARD: return [(z0,pill(L,R)),(z1,pill(l,r))]
    return [(z0+(z1-z0)*math.sin(t),pill(l+(L-l)*math.cos(t),r+(R-r)*math.cos(t))) for t in np.linspace(0,np.pi/2,n)]
def rounded(p,rr): return one(cs(p).offset(-rr,JoinType.Miter).offset(rr,JoinType.Square if HARD else JoinType.Round,2.0,32))
# one set of heights for all openings. It starts from the top of the cable channels in the exit: 22.2
WH,WB=14.0,4.4; WZ=[22.2-WH+k*(WH+WB) for k in range(3)]; LINES=[WZ[1]-WB/2,WZ[2]-WB/2]; STEP=(WH+WB)/3      # windows 14 high, 4.4 apart: 8.2-22.2, 26.6-40.6, 45-59. LINES = middle of the bars between them
def shadow(a,b): return [LINES[0]+STEP*k for k in range(-3,20) if a<=LINES[0]+STEP*k<=b]
FW,FH=2.2,4.6      # foot of a tall part: a quarter ellipse, higher than it is wide. Small parts use a smaller copy (k)
def foot(p,k=1):      # p = outline, or a function that gives the outline at a height
    o=[]
    for t in np.linspace(0,1,10):
        z=FH*k*t*t; d=FW*k*((1-t*t) if HARD else 1-math.sqrt(max(0,1-(1-t*t)**2))); c=cs(p(z) if callable(p) else p); o.append((ZF-.01+z,one(c.offset(d,JoinType.Square if HARD else JoinType.Round,2.0,48) if d>1e-4 else c)))
    return loft(o)
def ring(ps,z,d=.45):      # a V groove all the way round a part, so that it looks the same from every side. ps = outlines at that height, each without a hollow
    c=[cs(p) for p in ps]; k=[[one(q) for q in (w.offset(.02,JoinType.Miter),w.offset(-d,JoinType.Miter))] for w in c]
    return U([w.offset(1.5,JoinType.Miter).extrude(2*d).translate((0,0,z-d)) for w in c])-U([loft([(z-d-.01,o),(z,i),(z+d+.01,o)]) for o,i in k])
def soften(m,r=.55):      # rounds every outside edge with radius r (brutalist: bevels it). It only removes material, so no fit becomes tighter
    e=M.sphere(r,4 if HARD else 16); return m.minkowski_difference(e).minkowski_sum(e)^m
def top_only(m,z,r): return m.trim_by_plane((0,0,-1),-z)+soften(m,r).trim_by_plane((0,0,1),z-.001)
# ---------------- corner posts: guide, hook at the foot
def plan_post():      # the cut corners of the brutalist version are larger at the corner of the cover
    if HARD: h=PL/2; return np.array([(h,-PR+2.3),(h,PR-.8),(h-.8,PR),(-h+.8,PR),(-h,PR-.8),(-h,-PR+.8),(-h+.8,-PR),(h-2.3,-PR)])
    return pill(PL,PR)
PL,PR,PY=9.9,2.275,2.625      # the round end lies in the round corner of the cover, with an even gap
P1=RI-S-.3; P0=P1-PL; F0=-8.4      # rear posts; front posts, level with the front of the sled towers
HK=[(-1,6),(3.1,6),(3.1,6.25),(.35,9),(-1,9)]; LG=[(-.5,3.3),(2.7,3.3),(2.7,6.3),(0,9),(-.5,9)]
BH,BS,BW,BX=LINES[1],3.5,1.2,2.2      # buttress: height (the bar between the second and the third row of windows), radius of the shoulder, x of the front window (the vent column of the window in the sled support), half of its width
def buttress(x):      # the outer end and the wall side are those of the plain post, so the cover comes down on the same faces. The inner edge is the curve of the front sled support, turned round at the rear
    rear=x>20; sg=-1 if rear else 1; X=P1 if rear else F0; hole=lambda c: onY(poly([(c+u,WZ[0]+v) for u,v in arch(4.4,WH)]),-1,9)
    wx=P0-.3-BX if rear and SL else BW; toe_=lambda z: toe(0,z)-F0; more=max(0,max(abs(wx-X)+u+(2.8 if rear else BORDER)-toe_(WZ[0]+v) for u,v in arch(4.4,WH)))      # the rear window is beside the pocket for the hook, so the rear buttress is a little longer above the foot. At the floor it is not: the end of the tie channel stays open
    def plan(z):
        u=math.asin(min(1,max(0,(z-BH+11)/11))); r=.8+(PR-.8)*math.cos(u); o=3.65*(1-math.cos(u)); v=min(1,max(0,(z-BH+BS)/BS)); w=min(1,max(0,(z-3)/9)); e=toe_(z)+more*w*w*(3-2*w)-BS*(1-math.sqrt(1-v*v))
        return at(pill(e-o,r,24),X+sg*(o+e)/2,PY)
    p=loft([(z,plan(z)) for z in [*np.linspace(0,BH-11,24)]+[BH-11+11*math.sin(t) for t in np.linspace(.08,np.pi/2,24)]]); f=foot(lambda z: plan(z+ZF))
    if rear and SL: k=box(x-60,x,-1,3.1,-1,99); p-=k; f-=k      # the hook and the wall pad of the cover come down here
    return soften(p-hole(wx),.45),f
def post(x,H):
    c=x+PL/2;
    if BUT: p=buttress(x)[0]; return p-box(x-.1,x+3.25,-1,3.0,2.99,6.3)-yz(HK,x-.1,x+3.25) if SL else p
    p=loft([(0,at(plan_post(),c,PY))]+[(z,at(q,c,PY)) for z,q in dome(PL,PR,H-11,H,2.6,.8)])
    if HARD: p=p^loft([(z,at(plan_post(),c,PY)) for z in (0,H)])
    if HARD: p-=U([ring([at(plan_post(),c,PY)],z) for z in shadow(12,H-11.5)])
    return p-box(x-.1,x+3.25,-1,3.0,2.99,6.3)-yz(HK,x-.1,x+3.25) if SL else p
JAMB=rounded([(P0+2.5,2.6),(P1,2.6),(P1,7.2),(G-1.7,7.2),(P0+2.5,4.6)],1.0)      # holds the cable exit, ends level with its top. The wall behind the groove is lower: the shoulder of the exit rests on it
jamb=soften(loft([(0,JAMB),(26.7,JAMB),(27.5,one(cs(JAMB).offset(-.6,JoinType.Miter)))])-box(G-.1,G+2.4,5,8,2.99,60)-box(G+2.3,G+4.1,4.95,8,case.SHO-.1,60),.4)-(box(P0-.1,P0+3.25,-1,3.0,2.99,6.3)+yz(HK,P0-.1,P0+3.25) if SL else E0)      # same space for the hook as in the post
def ledge(x): return yz(LG,x+.1,x+3.2)
# ---------------- click: the proven spring, turned round, two vent columns to the front so that it is clear of the sled fins
C=RIB_X-13.2; TT,CH=1.63,11.6; turn=lambda m: m.translate((-RIB_X,0,0)).mirror((1,0,0)).translate((C,0,0))      # lower and thicker than now: same force
SR=C+RIB_X-SPR_X      # root of the spring
ROOT=rounded([(SR-.4,3),(SR+5.4,3),(SR+5.4,6),(SR-.4,6)],1.2)
def click_b(): return top_only(turn(box(SPR_X-1.6,RIB_X+4.8,3,3+TT,0,CH)+poly([(TIP-TF-2.45/OPEN,3.1),(TIP-TF,.65),(TIP+TF,.65),(TIP+TF+2.45/SHUT,3.1)]).extrude(CH)+poly([(SPR_X-1.6,3),(SPR_X+1.6,3),(SPR_X+1.6,3+TT),(SPR_X+.2,6),(SPR_X-1.6,6)]).extrude(CH))+loft([(0,ROOT),(CH,ROOT)]),CH-1,.4)
def click_s(): return turn(poly([(RIB_X-TF-(CLICK_H+.05)/SHUT,-.05),(RIB_X+TF+(CLICK_H+.05)/OPEN,-.05),(RIB_X+TF,CLICK_H),(RIB_X-TF,CLICK_H)]).extrude(CH-2).translate((0,0,3.3)))
case.click_slot=lambda: both(turn(cs(rounded(rect(SPR_X+.4,RIB_X+5.9,-.3,5.8),1.1)).extrude(ZF+1.01).translate((0,0,-1))))
# ---------------- ribs: they keep the side walls straight
MX=92.0      # hook on the long side: the first place behind the sled supports, because the SECONDARY support is in the way at the middle
def side_hook(MX=MX):      # a low block with the same pocket as the corner posts
    c=MX+PL/2; p=loft([(0,at(pill(PL,PR),c,PY))]+[(z,at(q,c,PY)) for z,q in dome(PL,PR,10.5,14.5,PL-3.4,.9)]); return p-box(MX-.1,MX+3.25,-1,3.0,2.99,6.3)-yz(HK,MX-.1,MX+3.25)
RIBS=((SR+1.1,MX-S-3.7),(MX+PL+S+1,P0-6)) if BY else ((SR+1.1,P0-S-3.7),)      # not in front of the spring: the front wall keeps that corner straight
def rib(a,b): return soften(M.hull_points(np.array([(x,y,z) for x in (a,b) for y,z in ((-1.55,2.9),(.6,2.9),(.6,6.5),(-.55,7.65),(-1.2,7.65),(-1.55,7.3))]))^loft([(z,at(pill(b-a,1.075),(a+b)/2,-.475)) for z in (0,20)]),.5)
def pad(a,b): return yz([(-.5,3.3),(1.7,3.3),(2.6,4.2),(2.6,6.8),(0,9.4),(-.5,9.4)],a,b)
def groove(a,b): return yz([(-1.75,2),(2.9,2),(2.0,3.3),(.7,4.9),(.7,7.0),(-.4,8.0),(-1.75,8)],a,b)
# ---------------- sled towers: one foot goes round the tower and its fin, round front corners
G0=[y+PCB_T+STANDOFF-FIT for y in YP]; G1=[y+PCB_T+STANDOFF+SLED_T+FIT for y in YP]
BEND=0 if HARD else .75 if STYLE=='bridge' else .6      # sweep of the sloped edge: 0 = straight
def toe(rear,z):      # x of the sloped edge
    a,b,H=(45,72,TOP+40) if rear else (14,-2,TOP); t=min(1,max(0,z/H)); return a+(b-a)*((1-BEND)*t+BEND*(1-(1-t)**2))
def fin_plan(g,rear,z,end=0):      # a full round edge at the toe, square where it joins the tower
    x=toe(rear,z); y=g+1.2; back=85.6-end if rear else F0+end; sg=1 if rear else -1
    if HARD: e=[(x+sg*.7,g),(x,g+.7),(x,g+1.7),(x+sg*.7,g+2.4)]
    else: e=[(x+sg*1.2-sg*1.2*math.cos(a),y+1.2*math.sin(a)) for a in np.linspace(-np.pi/2,np.pi/2,17)]
    return one(cs((e+[(back,g+2.4),(back,g)])[::-sg]))
def fin(g,rear):
    H=TOP+40 if rear else TOP; p=loft([(z,fin_plan(g,rear,z)) for z in np.linspace(0,H,2 if HARD else 29)]); q=5 if rear else 3.5; sg=1 if rear else -1      # q = radius of the shoulder at the top
    e=[(toe(rear,z),z) for z in np.linspace(-20,H,60)]+[(toe(rear,H)+sg*40,H),(toe(rear,H)+sg*40,-20)]; e=cs(e[::-sg]); e=e.offset(-q,JoinType.Miter).offset(q,JoinType.Square if HARD else JoinType.Round,2.0,96)
    return (p^onY(e,g-1,g+4))-fin_cuts(g,rear)
arch=lambda w,h,n=17: [(-w/2,0),(w/2,0)]+[(w/2*math.cos(a),h-w/2+w/2*math.sin(a)) for a in np.linspace(0,np.pi,n)]      # opening with a round head
COLS=[37.5+6.6*(i+.5) for i in range(-9,10)]      # the vent columns
blind=lambda g,rear,x: rear and g==G1[1] and (abs(x-SX)<7.7 if not SL else not BY and x+2.6>P0-1)      # the far hook of the open rear, or a screw boss, stands against the support
BORDER=3.4      # solid edge round the openings
def fin_cuts(g,rear):
    c=E0; sg=1 if rear else -1; inner=79.4 if rear else -4.6; ok=lambda x,z,m: (x-toe(rear,z))*sg>m and (inner-x)*sg>0
    if STYLE=='aqueduct':
        for z0 in WZ:
            for x in COLS:
                if (inner-x)*sg<1.5 or blind(g,rear,x) and z0==WZ[0]: continue      # the hook closes this one
                room=lambda q: min((x+u-toe(rear,z0+v))*sg for u,v in arch(4.4,q))      # to the sloped edge, along the whole arch
                q=WH if room(WH)>=BORDER else 0      # full height or no arch, so that all arches are equal
                if q: c+=onY(poly([(x+u,z0+v) for u,v in arch(4.4,q)]),g-1,g+4)
    if STYLE=='bridge':
        for x in COLS:      # between the hangers. The top follows the sweep of the edge
            u=np.linspace(x-2.5,x+2.5,9)
            if min((inner-q)*sg for q in u)<0: continue
            zs=np.linspace(WZ[0],WZ[1]+WH,130); top=[max([z for z in zs if (q-toe(rear,z))*sg>3.6],default=0) for q in u]; top=[min(t,WZ[1]+WH-((q-x)/2.5)**2*2.2) for t,q in zip(top,u)]
            z0=17.5 if blind(g,rear,x) else WZ[0]
            if min(top)<z0+6: continue
            c+=onY(poly([(x-2.5,z0),(x+2.5,z0)]+[(q,t) for q,t in zip(u[::-1],top[::-1])]),g-1,g+4)
    return c
name_zone=lambda a,g: box(F0-3,F0+.9,a-1.6,g+1.6,LBL[0]-LBL[1],LBL[0]+LBL[1])+box(84.7,88,a-1.6,g+1.6,LBL[0]-LBL[1],LBL[0]+LBL[1])      # the shadow lines do not cross the names
def tower_feet():      # tower and fin use the same outline for the foot, so it goes round without a break
    f=E0
    for a,g in zip(G0,G1):
        f+=foot(rounded(rect(F0,-3.6,a-2.4,g+2.4),1.0))+foot(rounded(rect(80.6,85.6,a-2.4,g+2.4),1.0))
        for rear in (0,1): f+=foot(lambda z: fin_plan(g,rear,z+ZF,1.0))
    return f
def tower_lines(ch):      # brutalist: each line goes round the tower and its support as one outline, but not inside a joint with another part
    if not HARD: return E0
    c=j=o=E0
    for a,g in zip(G0,G1):
        for rear,(x0,x1,t) in enumerate(((F0,-3.6,TOP-4),(80.6,85.6,TOP+36))):
            c+=U([ring([rounded(rect(x0,x1,a-2.4,g+2.4),1.0),fin_plan(g,rear,z,1.0)],z) for z in shadow(12,t)])-name_zone(a,g)
            o+=ch^(box(-14 if not rear else 40,24 if not rear else x1+9,a-9,g+9,12,150)-box(x0,x1,a-2.4,g+2.4,0,200)-box(x0-1 if not rear else 40,24 if not rear else x1,g-.05,g+2.45,0,200))
    o=U([o.translate((x,y,0)) for x in (-.6,0,.6) for y in (-.6,0,.6)])
    return c-o
def soft():
    c=E0
    for a,g in zip(G0,G1):
        for x,y,sx,sy,h in ((F0,a-2.4,1,1,90),(-3.6,a-2.4,-1,1,90),(F0,g+2.4,1,-1,90),(80.6,a-2.4,1,1,130),(85.6,a-2.4,-1,1,case.ZB-9.2),(85.6,g+2.4,-1,-1,130)):
            x0,x1=sorted((x-sx*.1,x+sx)); y0,y1=sorted((y-sy*.1,y+sy)); c+=(cs(rect(x0,x1,y0,y1))-(cs([(x+sx,y),(x+sx+sx,y+sy),(x+sx,y+sy+sy),(x,y+sy)][::sx*sy]) if HARD else CS.circle(1.0,32).translate((x+sx,y+sy)))).extrude(h).translate((0,0,ZF))
    return c
# ---------------- cable bay: lane dividers, strap stand, card holder
ROW={'short':109.6,'full':136}.get(REAR,81); LANES=[10,18,26]+[36]*(not COLUMN)+[46,54,62] if BY else [y-13.4 for y in YP]      # one row, square to the cable exit. Each divider is in line with a wall between two cable channels
GR,GL=.93 if STYLE=='aqueduct' else .85,11 if BY else 8; TX=(0,); GW=4.4; ZC=1.7      # guide: half thickness, length; tie opening: position, width; floor of the tie channel
def lanes():      # guides between the cables. Each has an opening for a 2.5 mm cable tie, down to a channel in the floor, so that the tie goes below the cables
    p=E0; h=7.0-ZC; w=GW/2
    o={'soft':one(cs(rect(-w,w,0,h)).offset(-1.2,JoinType.Miter).offset(1.2,JoinType.Round,2.0,32)+cs(rect(-w,w,0,2))),'brutalist':[(-w,0),(w,0),(w,h-1.3),(w-1.3,h),(-w+1.3,h),(-w,h-1.3)]}.get(STYLE) if STYLE in('soft','brutalist') else arch(GW,h)
    for y in LANES:
        q=loft([(z,pill(GL,GR)) for z in (0,8.6)])+foot(pill(GL,GR),.4) if STYLE=='bridge' else loft([(0,pill(GL,GR))]+(dome(GL,GR,7.6,8.6,GL-1.6,.45) if HARD else dome(GL,GR,7.2,8.6,GL-2,.35,6)))+foot(pill(GL,GR),.4)
        if STYLE=='bridge': q=q^onY(poly([(-8,0),(8,0)]+[(8*math.cos(a),5.4+3.2*math.sin(a)) for a in np.linspace(0,np.pi,25)]),-3,3)      # a humped bridge
        p+=soften((q.translate((0,0,0))+cs(one(q.slice(.01))).extrude(2).translate((0,0,-1.99)))-(U([onY(poly([(t+u,ZC+v) for u,v in o]),-3,3) for t in TX])^box(-9,9,-3,3,ZF-3,9)),.35).trim_by_plane((0,0,1),ZF-.6).translate((ROW,y,0))
    return p
def channel():      # open rear: one short channel for each board
    return channel1() if BY else channel1(12,YP[0]-7.4)+channel1(12,YP[1]-7.4)
def channel1(END=32.2,Y0=36):      # boat shape: round ends that sweep up to the floor, so that the tip of a tie comes up by itself. Brutalist: cut corners and a straight ramp
    D=ZF-ZC; RAMP=3.4; R=(RAMP**2+D**2)/(2*D); e=.7; o=[]      # half length at the floor, length of the sweep, radius of the bottom edges
    for d in np.linspace(0,D,14):
        u=RAMP*d/D if HARD else math.sqrt(R*R-(R-d)**2); w=GW/2-e+(min(d,e) if HARD else math.sqrt(e*e-(e-min(d,e))**2)); o.append((ZC+d,pill(2*(END-RAMP+u),w,24)[:,::-1]))
    o.append((ZF+.03,o[-1][1])); q=loft(o); return U([q.translate((ROW+t,Y0,0)) for t in TX])
def stand():      # 18 mm wide, round top, three windows for the straps
    X,Y,W,H=ROW,36,18,64; zc=H-W/2; r=lambda z: 1.4+1.2*max(0,(36-z)/36)
    if STYLE!='soft': return stand2(X,Y,W,H,r)
    R=[(z,pill(W,r(z))) for z in np.linspace(0,36,7)]+[(zc+W/2*math.sin(t),pill(max(W*math.cos(t),2.4),max(.5,1.4-.9*max(0,(t-1)/.5)))) for t in np.linspace(0,1.5,18)]
    p=loft([(z,at(o,X,Y)) for z,o in R])+foot(lambda z: at(pill(W,r(z+3)),X,Y))
    for z0 in WZ:
        for y0,y1,w0,w1 in ((-6,-.6,2.2,0),(-.7,.7,0,0),(.6,6,0,2.2)): p-=M.hull_points(np.array([(X+b,Y+y,z0+WH/2+a) for y,w in ((y0,w0),(y1,w1)) for a,b in pill(WH+2*w,3.1+w)]))
    return p
def stand2(X,Y,W,H,r):      # the same three windows, with the shape of the cable channels
    w=(lambda z: 18+3.4*(1-z/H)**2) if STYLE=='bridge' else (lambda z: 22 if STYLE=='aqueduct' else 18)
    if STYLE=='aqueduct': r0=r; r=lambda z: r0(z)+.4
    R=[(z,pill(w(z),r(z))) for z in np.linspace(0,H-1,16)]+[(H,pill(w(H)-1.4,.8))]; p=loft([(z,at(o,X,Y)) for z,o in R])+foot(lambda z: at(pill(w(z+3),r(z+3)),X,Y))
    def slot(x,z,o): 
        q=E0; o=np.array(o); m=o.mean(0); big=m+(o-m)*np.array([1.3,1.16])
        for y0,y1,a,b in ((-3.2,-.5,big,o),(-.6,.6,o,o),(.5,3.2,o,big)): q+=M.hull_points(np.array([(x+u,Y+y,z+v) for y,k in ((y0,a),(y1,b)) for u,v in k]))
        return q
    for z in WZ:
        if STYLE=='aqueduct': p-=slot(X,z,arch(4.4,WH))+slot(X-6.6,z,arch(4.4,WH))+slot(X+6.6,z,arch(4.4,WH))
        if STYLE=='bridge': p-=slot(X,z,arch(CHAN_W,WH))
        if HARD: p-=slot(X,z,[(-3.1,0),(3.1,0),(3.1,WH-1.82),(1.29,WH),(-1.29,WH),(-3.1,WH-1.82)])
    if STYLE!='bridge': p-=U([yz([(Y+k*(r(z)-.45),z),(Y+k*(r(z)+1),z-1.45),(Y+k*(r(z)+1),z+1.45)][::k],X-13,X+13) for z in LINES for k in (-1,1)])      # a line in the middle of each bar, 0.45 deep, on both faces
    return p
def spool(): o=lambda L,R: at(pill(L,R),27.5,40); return loft([(1,o(17,3.6)),(14.3,o(17,3.6)),(15,o(15.8,3.0))])+foot(o(17,3.6),.35)      # two spare cards, 8 mm of each stays free to hold
def cards(): return U([onY(poly([(22.3,8.05),(32.7,8.05),(33.0,8.4),(33.0,22.7),(32.7,23.05),(23.3,23.05),(23.3,17.2),(22.0,15.8),(22.0,8.4)][::1]),y-.4,y+.4) for y in (38.6,41.4)])      # microSD, 15 x 11 x 0.8 mm
# ---------------- put together
def post_foot(x): return buttress(x)[1] if BUT else foot(at(plan_post(),x+PL/2,PY))
def side_feet():      # not where the cover, the cable exit or the spring moves. The cover stays below y 2.7
    f=post_foot(F0)+(foot(JAMB) if BY else E0)
    if SL: f+=(foot(at(pill(PL,PR),MX+PL/2,PY),.6) if BY else E0)+foot(ROOT,.6)
    if SL and BY: f+=post_foot(P0)
    f=f^box(-10.7,P1,3.0,20,0,20)
    if BY: f-=box(G-.1,P1+5,5,20,2.99,60)
    return f-box(C-6,SR+.1,-1,9,0,20) if SL else f
def boss(x): o=rounded(rect(x-5,x+5,.25,10),1.6); return soften(loft([(0,o),(SZ+5,o)]),.8)+(foot(o,.6)^box(x-9,x+9,.25,13,0,20))      # for a side screw
def rear_wall():      # open rear, slide lock: the parts of the rear wall between and beside the ports. The towers hold them
    w=E0
    for y0,y1 in ((YP[0]+2.9,YP[1]-19.3),(YP[1]+2.9,YIN-.3)): w+=soften(box(85.5,XR,y0,y1,0,case.REAR_Z+case.DZ),.6)+box(85.5,XR-.6,y0+.6,y1-.6,0,ZF)
    return w
LIP=[E0]
def lip_soft(l):      # open rear: the towers are the stop at the rear, so the lip has only its sides and front there
    if not BY: l=l-box(80,90,2.26,YIN-2.26,0,20)
    LIP[0]=soften(l,.5) if l.volume()>1 else E0; return E0      # chassis() adds it last: towers_soft() would round it where its region ends
case.lip_soft=lip_soft
if SL:
    lock=both(post(F0,30)+click_b()+U([rib(*q) for q in RIBS])+side_feet())
    if BY: lock+=both(side_hook()+post(P0,40)); HOOKS=[F0,MX,P0]
    else:
        far=side_hook(P0); near=post(P0,40)+(post_foot(P0)^box(P0-(40 if BUT else 5),P1,3.0,20,0,20)); lock+=near+mir(far)+rear_wall(); HOOKS=[F0,P0]
    ss=both(U([ledge(x) for x in HOOKS])+click_s()+U([pad(a,b+S) for a,b in RIBS])); sc=both(U([groove(a-1,b+S+1) for a,b in RIBS]))
else: lock=both(post(F0,30)+U([boss(x) for x in shell_screws()])+side_feet()); ss=sc=E0; HOOKS=[]
DRILL=U([both(cylY(x,SZ,-1,9,SCREW_PILOT)) for x in shell_screws()]) if not SL else E0
sb=lock; case.slide_base=lambda *a,**k: E0; case.bay_base=lambda: lanes()+(stand() if COLUMN else E0)+both(jamb); case.card_body=spool; case.fin=fin
case.slide_shell=lambda *a,**k: ss; case.slide_cut=lambda: sc
_ch=case.chassis; 
def towers_soft(c):      # each tower with its support: all edges, before the feet and the locking parts are added
    for x0,x1 in ((-11,17),(40,89)):
        for y0,y1 in ((21,38),(56,70)):
            w=box(x0,x1,y0,y1,ZF,200); m=c^w; m=m+m.slice(ZF+.05).extrude(4.06).translate((0,0,-1)); c=(c-w)+(soften(m)^w)
    return c
def rim(b,z0,z1,r=.5):      # base plate: soft top edge, small bevel at the bottom
    o=CS.hull_points(np.array([p for q in b.slice(1.5).to_polygons() for p in q])); k=[(z0,o.offset(-r,JoinType.Miter)),(z0+r,o)]+[(z1-r+r*math.sin(t),o.offset(-r*(1-math.cos(t))-1e-4,JoinType.Miter)) for t in ([np.pi/2] if HARD else np.linspace(.01,np.pi/2,6))]
    k.append((z1+.02,k[-1][1])); return b-(o.offset(3,JoinType.Miter).extrude(z1-z0+1.004).translate((0,0,z0-1))-loft([(z0-1.1,one(k[0][1]))]+[(z,one(q)) for z,q in k]))
def cover_rim(sh,o,r=.5):      # the bottom edge of the cover, where the fingers push
    k=[(ZF-.1,o.offset(-r,JoinType.Miter)),(ZF,o.offset(-r,JoinType.Miter))]+[(ZF+r*(1-math.cos(t)),o.offset(-r*(1-math.sin(t))-1e-4,JoinType.Miter)) for t in np.linspace(.2,np.pi/2,6)]+[(ZF+r+.1,o)]
    return sh-(o.offset(3,JoinType.Miter).extrude(r+.1).translate((0,0,ZF-.05))-loft([(z,one(q)) for z,q in k]))
def cards_soft(c): w=box(17.5,37.5,35,45,13.7,16); return (c-w)+(soften(c^box(17.5,37.5,35,45,9,16),.35)^w)
LBL=(WZ[1]+7,24)      # names on the supports: centre at the middle window, half of the free height
def upright(k,x,y,d,rear): return ENG[k].extrude(2*d).transform(np.array([[0,0,1,x-d],[0,-1 if rear else 1,0,y],[1,0,0,LBL[0]]],float) if not rear else np.array([[0,0,-1,x+d],[0,-1,0,y],[1,0,0,LBL[0]]],float))
def marks(d=.5):      # names on the front of the front supports and on the back of the rear supports (open rear, slide lock: on the rear wall). Mark on the floor of the cable bay
    m=E0; wall=not BY and SL
    for k,a,g,yw in zip(('primary','secondary'),G0,G1,((YP[0]+2.9+YP[1]-19.3)/2,(YP[1]+2.9+YIN-.3)/2)): m+=upright(k,F0,(a+g)/2,d,0)+upright(k,XR if wall else 85.6,yw if wall else (a+g)/2,d,1)
    if BY: m+=on_floor('stack' if REAR=='full' else 'stack_s',109 if REAR=='full' else 95.8,36)
    return m
SEATS=U([cylZ(x,y,-1,.4,10.4) for x in (-5,XR-9) for y in (6,66)])      # for 10 mm stick-on feet
def chassis(st): c=rim(cards_soft(towers_soft(_ch(st)-soft())),0,ZF)-channel(); c=c+(E0 if BY else lanes())+LIP[0]; return (c-tower_lines(c))+sb+(tower_feet()^box(-10.7,P1 if BY else 85.6,2.9,69.1,0,20))-SEATS-DRILL-marks()-(case.recesses() if BY else E0)      # last, because the corner posts start at the bottom of the floor
_gate=case.gate; GATE={}; FEET=case.feet() if BY else None; case.feet=lambda: FEET      # the outline before the edges are round
def one_exit():      # one opening for all cables in one bundle. Each style has its own arch, with a line round it on the outside
    w,h=17,22.2; a=np.linspace(0,np.pi,49)
    o={'soft':[(9*math.cos(t)+(8 if t<np.pi/2 else -8),h-9+9*math.sin(t)) for t in a],'aqueduct':[(w*math.cos(t),h-w+w*math.sin(t)) for t in a],
       'bridge':[(20*np.sign(math.cos(t))*abs(math.cos(t))**.8,5+(h-5)*math.sin(t)**.8) for t in a],'brutalist':[(w,h-8),(w-8,h),(8-w,h),(-w,h-8)]}[STYLE]; W=max(q[0] for q in o); o=np.array([(-W,-3),(W,-3)]+[(float(x),float(z)) for x,z in o])+[36,0]
    c=cs(o); J=JoinType.Miter if HARD else JoinType.Round; off=lambda e: one(c.offset(e,J,2.0,96)) if e else one(c); X0,X1=G-.01,XR-.1
    along=lambda q,x0,x1: onX(cs(q) if isinstance(q,list) else CS([q]),x0,x1)
    p=box(G+2.2,X1,36-26.7,36+26.7,3.1,25.3)+box(G,G+2.3,36-30.8,36+30.8,3.1,27.5)+case.shoulders(G)+(FEET-cs(rect(0,300,12,60))).extrude(1.0).translate((0,0,ZF-case.FOOT+.1)); p-=along(off(0),G-1,XR+1)
    for k in range(4): e=.8*(1-k/4); t=.2; p-=along(off(e),G-1,G+t*(k+1))+along(off(e),X1-t*(k+1),XR+1)      # wide mouths, so that no sharp edge touches a cable
    ln=(CS([off(2.0)])-CS([off(1.3)]))^CS([rect(0,72,-2,40)]); return p-onX(ln,X1-.5,XR+1)      # no line on the inside: that face is on the print bed, and the thin rim would start in the air
def gate(k):
    if k not in GATE:      # the inside face is on the print bed: it stays flat, so that the bars between the channels touch the bed
        g=one_exit() if k=='bundle' else _gate(k); e=g.rotate((0,-90,0)).slice(G+.01).extrude(2).rotate((0,90,0)).translate((G-1.99,0,0))
        GATE[k]=case.top_mark(soften(g+e,.45).trim_by_plane((1,0,0),G),G,1)
    return GATE[k]
case.gate=gate
case.chassis=chassis
if __name__=='__main__':
    d={n:m for n,m,_ in case.build({HK_:STYLES[HK_]},'snap',LK,BY)[HK_] if 'case' not in n}; set_variant(LK,BY); set_raise(HK_); print('==',NAME); KEY=HEIGHT+('all'+'-short'*(REAR=='short')+'-g' if BY else '')
    if BY: d['gate']=case.gate('all')
    b=d['base']=U([p for p in d['base'].decompose() if p.volume()>1e-6]); sh=d['shell']      # rounding can leave a piece with no volume
    if SL and HARD and os.path.exists(f'{OUT}/v/cover-{HEIGHT}-{REAR}.npz'): q=np.load(f'{OUT}/v/cover-{HEIGHT}-{REAR}.npz'); d['shell']=M(manifold3d.Mesh(q['v'],q['f'])); assert d['shell'].volume()>1e4      # all styles use the cover of soft
    elif SL: d['shell']=cover_rim(d['shell'],CS.hull_points(np.array([p for q in b.slice(1.5).to_polygons() for p in q]))); sh=d['shell']
    CK=both(box(C-7,C+7,-1,5.5,2,20)); bad=0
    def rep(l,v,lim=.03):
        global bad
        if v>lim: bad+=1; print('   FAIL',l,round(v,2))
    rep('foot seat not empty',(U([cylZ(x,y,0,.38,10.3) for x in (-5,XR-9) for y in (6,66)])^b).volume())
    rep('base pieces',len(b.decompose())-1); rep('shell pieces',len(sh.decompose())-1)
    fx={n:m for n,m in d.items() if n not in('shell','switch','accent-button-cap')}; B=[board(y) for y in YP]
    for i in (0,1):
        for n in fx:
            if n.startswith(('sled','cap')) and i==0: rep(f'{n} x base',(fx[n]^b).volume()); rep(f'{n} lowered',max((fx[n].translate((0,0,float(z)))^b).volume() for z in (2,10,30,60)) if n.startswith('sled') else 0)
        pl={k:v^box(-50,{'open':200,'short':112,'full':121}[REAR],-50,200,-50,200) for k,v in plugs(YP[i]).items() if REAR!='short' or k[:3]!='usb' or k=='usbc'}      # as in check_variants.py
        for k,v in {**B[i],**pl}.items(): rep(f'pi{i+1} {k} x base',(v^b).volume()); rep(f'pi{i+1} {k} x shell',(v^sh).volume())
        fx.update({f'pi{i+1}-{k}':v for k,v in B[i].items() if k!='tails'})
    fx['cards']=cards(); rep('cards x base',(cards()^b).volume()); rep('cards x other parts',max((cards()^m).volume() for n,m in fx.items() if n not in('cards','base'))); rep('cards x plugs',max((cards()^v).volume() for y in YP for v in plugs(y).values()))
    J=json.load(open('web/routes.json')); rep('cards x cables',max((cards()^U([M.sphere(c['r'],10).translate(tuple(p)) for p in c['path'] if 0<p[0]<60])).volume() for c in J[KEY] if c['where']=='bottom')) if BY else 0
    if BY: rep('cable exit x base, lowered',max((d['gate'].translate((0,0,float(z)))^b).volume() for z in range(0,45,3)))
    if BY:
        rb=b^box(G-14,XR+3,-5,80,-1,60)
        for ex in GATES+('bundle',):      # the exit fits one way only. Only the rear end of the base can touch it
            g=case.gate(ex); k=g.bounding_box(); rep(f'exit {ex} pieces',len(g.decompose())-1); rep(f'exit {ex} x base',(g^rb).volume()); rep(f'exit {ex} x cover',max((sh.translate((-S*i,0,z))^g).volume() for i,z in ((0,0),(1,0),(1,3),(1,10),(1,25)))); rep(f'exit {ex} does not go in',max((g.translate((0,0,float(z)))^rb).volume() for z in range(1,45,3))); o={}
            for n,a in (('turned',(0,0,180)),('upside down',(180,0,0)),('both',(0,180,0))):
                w=g.translate((-G-1.15,-36,0)).rotate(a).translate((G+1.15,36,0)); w=w.translate((0,0,k[2]-w.bounding_box()[2])); o[n]=next((round(float(z),1) for z in np.arange(45,0,-.25) if (w.translate((0,0,float(z)))^rb).volume()>.05),0); rep(f'exit {ex} goes in {n}',8-o[n],0)
            print(f'exit {ex}: a wrong position is too high by',o)
    mv=U([sh,d['switch'],d['accent-button-cap']]); allf=U(list(fx.values()))-(CK if SL else E0)
    rep('cover x fixed parts, closed',(mv.translate((0,0,.01))^allf).volume())
    for z in (0,.5,1,2,4,6,8,10,12,16,20,25,30,40,55,70,85,100,115): rep(f'drop at {z} up',(mv.translate((-S,0,z+.01))^allf).volume())
    for s in np.arange(-S,.01,.25) if SL else (): rep(f'slide {s}',(mv.translate((float(s),0,.01))^allf).volume())
    if SL:
        rep('click clear at drop',(sh.translate((-S,0,.01))^b^CK).volume()); bk=b-CK
        def win(z):
            ok=lambda s: (sh.translate((float(s),0,z+.01))^bk).volume()<.03
            a=c=-S
            if not ok(a): return None
            while a>-9 and ok(a-.1): a-=.1
            while c<2 and ok(c+.1): c+=.1
            return round(-c,1),round(-a,1)
        print('landing window, mm in front of locked:',{z:win(z) for z in (38,34,30,24,20,10,2)})
        hooks=lambda x,z: [k for k in (p.bounding_box() for p in (sh.translate((x,0,z))^bk).decompose() if p.volume()>.05)]
        for u in (.8,2.5): q=hooks(-u,u); w=hooks(0,u); print(f'lift {u}: {len(w)} hooks hold; if it also moves {u} forward: {len(q)}'); rep('lift',2*len(HOOKS)-min(len(q),len(w)),0)
        rep('no rear stop',(sh.translate((.6,0,0))^bk).volume()<5,0); rep('no click',not any((sh.translate((-float(q),0,.01))^b^CK).volume()>1e-3 for q in np.arange(.5,1.7,.1)),0)
    else:
        side=sh^box(-20,XR+5,-5,YIN+5,2,8); bk=b; o=[next((float(v) for v in np.arange(0,2,.02) if (side.translate((x*v,y*v,.01))^b).volume()>.02),9.) for x,y in ((1,0),(-1,0),(0,1),(0,-1))]; print('play of the cover before the screws, mm: rear %.2f front %.2f sides %.2f %.2f'%tuple(o)); rep('cover not located',max(o),.5)
        for x in shell_screws():
            for y in (-.5,YIN-8): rep(f'screw hole at x {x} blocked',(b^cylY(x,SZ,y,y+8.5,SCREW_PILOT-.05)).volume())
    # strength: 10 N sideways at the top of each part
    def section(m,z):
        t=(m.trim_by_plane((0,0,1),float(z)).trim_by_plane((0,0,-1),-float(z)-.02)).to_mesh(); v=t.vert_properties[:,:3].astype(float); f=t.tri_verts
        if not len(f): return None
        P=v[f]; vol=np.einsum('ij,ij->i',P[:,0],np.cross(P[:,1],P[:,2]))/6; V=vol.sum(); r=[]
        for ax in (0,1): u=P[:,:,ax]; m1=(vol*u.sum(1)/4).sum()/V; I=((vol*((u**2).sum(1)+u.sum(1)**2)/20).sum()/V-m1**2)*V/.02; r.append(I/max(v[:,ax].max()-m1,m1-v[:,ax].min()))
        return r
    for p in sorted((b^box(-20,200,-5,80,3.02,200)).decompose(),key=lambda p:p.bounding_box()[0]):
        q=p.bounding_box(); H=q[5]; w=(0,0)
        if p.volume()<2 or q[1]>40: continue
        for z in np.arange(3.1,max(3.3,H*.75),.5 if H>12 else .25):
            k=section(p,z)
            if k: w=max(w,(10*(H-z)/min(k),round(float(z),1)))
        print(f'   x {q[0]:.0f}-{q[3]:.0f} y {q[1]:.0f}-{q[4]:.0f} height {H-3:.0f}: {w[0]:.0f} MPa at {w[1]-3:.1f} above the floor')
    # each opening in a sled support keeps 3 mm of solid edge on the sloped side
    if STYLE in('aqueduct','bridge'):
        for rear in (0,1):
            sg=1 if rear else -1; v=fin_cuts(G1[0],rear).refine_to_length(1.0).to_mesh().vert_properties; e=min((q[0]-toe(rear,q[2]))*sg for q in v); n=len(fin_cuts(G1[0],rear).decompose())
            print(f'{"rear" if rear else "front"} support: {n} openings, {e:.1f} mm of solid edge'); rep('opening breaks the edge',3-e,0)
    if COLUMN:
        # the windows of the stand, measured in the middle, and the top of the cable channels
        k=sorted((q.bounding_box()[2],q.bounding_box()[5]) for q in (b^box(ROW-.05,ROW+.05,35.95,36.05,2,80)).decompose()); w=[(round(p[1],1),round(q[0],1)) for p,q in zip(k,k[1:])]; g=(d['gate']^box(G+3,G+3.1,13.95,14.05,0,40)).bounding_box()[2]
        print(f'windows of the stand {w}, top of the cable channels {g:.1f}'); rep('windows not on the lines',len(w)!=3 or abs(w[0][1]-g)>.06 or any(abs(a-z)>.06 or abs(c-a-WH)>.11 for (a,c),z in zip(w,WZ)),0)
    # the row: every guide centred on its line, the stand in the middle
    if BY: o=[[round(float(v),2) for v in ((k[0]+k[3])/2,(k[1]+k[4])/2)] for k in ((b^box(ROW-5.4,ROW+5.4,y-.5,y+.5,8,10)).bounding_box() for y in (10,18,26,36,46,54,62))]; print('row, centre of each part:',sorted(o,key=lambda q:q[1])); rep('row not in line',sorted(q[1] for q in o)!=[10,18,26,36,46,54,62] or any(abs(q[0]-ROW)>.02 for q in o),0)
    # nothing over a hole, nothing too steep to print
    air=(b^box(-20,200,-5,80,3.02,3.06)).translate((0,0,-.3))-(b^box(-20,200,-5,80,2.5,2.9)); o=[[round(q,1) for q in p.bounding_box()] for p in air.decompose() if p.volume()>.004]; print('over a hole in the floor, apart from the spring:',[k for k in o if not C-6<k[0]<SR] or 'none')
    t=b.to_mesh(); v=t.vert_properties[:,:3].astype(float); f=t.tri_verts; n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); A=np.linalg.norm(n,axis=1)/2; nz=n[:,2]/(2*A+1e-12); c=v[f].mean(1); k=(nz<-.75)&(c[:,2]>.9)&(A>.02); o={}
    for q,a in zip(c[k],A[k]): e=tuple(int(round(h/8)*8) for h in q); o[e]=o.get(e,0)+a
    print('steeper than 45 degrees, near x y z: mm2',{e:round(float(a),1) for e,a in o.items() if a>1.5})
    print('base %.1f cm3, cover %.1f cm3, problems %d'%(b.volume()/1e3,sh.volume()/1e3,bad))
    hx=dict(usbc=(6,3.33),hdmi0=(6,3.9),hdmi1=(6,3.9),audio=(4.2,4.2),usb2a=(7.8,3.6),usb2b=(7.8,3.6),usb3a=(7.8,3.6),usb3b=(7.8,3.6),eth=(5.9,4.6)); keepc=None      # plug sizes as in check_cables.py
    for ex in (('all','server','bundle') if BY else ('',)):
        sfx=ex+'-short'*(REAR=='short'); CB=[c for c in J[HEIGHT+sfx+'-g'*bool(BY)] if (REAR!='short' or c['kind'][:4] not in('usb2','usb3')) and (ex!='server' or c['kind'] in('usbc','eth','hdmi0'))]; cb=[]; pg=[]
        for c in CB:
            P=[p for p in c['path'] if p[0]<XR+27 and p[2]>2]; q=M.sphere(c['r'],14); q=[q.translate(tuple(p)) for p in P]; cb.append(U([M.batch_hull(k) for k in zip(q,q[1:])])); m=c['mouth']; u,v=hx[c['kind']]; L=c['body']
            pg.append(box(m[0]-u,m[0]+u,m[1]-v,m[1]+v,m[2]-L,m[2]) if c['where']=='bottom' else box(m[0],m[0]+L,m[1]-v,m[1]+v,m[2]-u,m[2]+u))
        tl=[k for k in (T.one(CB,q) for q in J['ties']['new'+sfx]) if k]; ti=U(tl); n=f'ties, {ex or "open"}:'; g=case.gate(ex) if BY else E0
        rep(n+' x base',(ti^b).volume()); rep(n+' x exit',(ti^g).volume()); rep(n+' x other parts',max((ti^m).volume() for k,m in fx.items() if k not in('base','gate'))); rep(n+' x cover',max((sh.translate((x,0,z))^ti).volume() for x,z in ((-S,0),(-S,10),(-S,30),(0,0)))); rep(n+' x plugs',(ti^U(pg)).volume()); rep(n+' x cables',(ti^U(cb)).volume()); rep(n+' x each other',sum(k.volume() for k in tl)-ti.volume())
        print(n,'length round',[round(float((k.volume()-T.HEAD[0]*T.HEAD[1]*T.HEAD[2])/T.TW/T.TT)) for k in tl],'mm; gap to base',round(float(ti.min_gap(b,5)),2),'mm; to cables',round(float(ti.min_gap(U(cb),5)),2))
        e=sorted((round(float((q.min_gap(b^box(ROW-9,ROW+9,5,67,3.5,12),6))),1),c['id']) for c,q in zip(CB,cb)); print('   gap between guides and cables, mm:',e[:3]); rep(ex+' guide too near a cable',(.2 if ex=='bundle' else .3)-e[0][0],0)
        if ex=='all': keepc=(U(cb),U(pg),ti)
    under=(box(ROW-5,ROW+5,5,69,.45,ZC)-b).volume() if BY else 0; print('missing floor below the tie channel, mm3:',round(under,1)); rep('floor below the tie channel',under)
    # result for the page and the print files
    os.makedirs(OUT+'/v',exist_ok=True)
    def keep(n,m): q=m.to_mesh(); np.savez_compressed(f'{OUT}/v/{n}.npz',v=np.asarray(q.vert_properties[:,:3],'<f4'),f=np.asarray(q.tri_verts,'<u4'))
    keep(NAME,b)
    if SL and STYLE=='soft': keep(f'cover-{HEIGHT}-{REAR}',sh)
    if NAME==f'{STYLE}-tall-slide-full':
        for g in GATES+('bundle',): keep(f"exit-{STYLE if g=='bundle' else 'hard' if HARD else 'round'}-{g}",case.gate(g))
        def raw(m): q=m.to_mesh(); return dict(v=base64.b64encode(np.asarray(q.vert_properties[:,:3],'<f4').tobytes()).decode(),f=base64.b64encode(np.asarray(q.tri_verts,'<u4').tobytes()).decode())
        bd=U([v for i in (0,1) for k,v in B[i].items() if k in('pcb','metal','dark','chips','sinks')]); sl=U([m for n,m in d.items() if n.startswith(('sled','cap'))]); MID=box(ROW-9,ROW+9,33,39,ZF,90)      # own part, so that the mock-up page can show the old column in its place
        json.dump({k:raw(m) for k,m in dict(base=b-MID,mid=b^MID,tower=stand().trim_by_plane((0,0,1),ZF),cables=keepc[0],plugs=keepc[1],ties=keepc[2],shell=sh,gate=d['gate'],boards=bd,sleds=sl,cards=cards()).items()},open(f'{OUT}/{STYLE}.json','w'))
    sys.exit(bad>0)
