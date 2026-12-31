"""Test print for the corner lock: a short case, made from the real front end and the real rear end of the aqueduct style.
The middle is cut out, and the cover is 46 mm high, 3 mm more than the corner posts. The locking parts are the same in every style.
Tests: lowering position, push to the rear, click, four corner hooks, cable exit, cable guides with their tie openings.
Does not test: the two hooks on the long sides, and the long side walls between the hooks.
Writes print/test-print/corner-lock-test-{base,cover,exit}.stl. Then plate_times.py test-corner makes print/plates/pi-case-test-corner.3mf."""
import os,sys; os.environ['STYLE']='aqueduct'; sys.dont_write_bytecode=True
sys.path[:0]=[os.getcwd(),os.path.dirname(os.path.abspath(__file__))]
import json, base64, numpy as np, interior as L
from manifold3d import Mesh
from case import *
XA,H=43,46; D=13*6.6; XB=XA+D; bad=0      # D = 13 vent columns, so that the vents fit together
def rep(l,v,lim=.03):
    global bad
    if v>lim: bad+=1; print('   FAIL',l,round(float(v),2))
def read(*n):      # the shapes that interior.py made and checked: run check_interiors.py first
    q=json.load(open('/tmp/lk/aqueduct.json')); return U([M(Mesh(np.frombuffer(base64.b64decode(q[k]['v']),'<f4').reshape(-1,3).copy(),np.frombuffer(base64.b64decode(q[k]['f']),'<u4').reshape(-1,3).copy())) for k in n]).simplify(.003)
b,sh,gate=read('base','mid'),read('shell'),read('gate')
gate=gate.translate((-D,0,0)); ALL=(-20,90,-5,150); y0,y1,z0,z1=ALL
join=lambda m: (m^box(-20,XA,y0,y1,z0,z1))+(m^box(XB-.01,200,y0,y1,z0,z1)).translate((-D,0,0))
# base: the sled towers end just above the floor, and the floor is closed where the letters and the logo are cut
tray=join(b)-box(-20,XA+1,12.5,33.5,8,150)-box(-20,XA+1,46,72.5,8,150)-box(-20,17,12.5,72.5,8,150)+box(28.5,XA+.01,12,66,0,.6)
top=box(14,XA+.01,12,34,2,3)+box(14,XA+.01,46,66,2,3); tray=tray+top; tray+=both(L.post(L.F0,30))-join(L.SEATS)      # the second tower and its corner post are one body: the post goes back in
c=join(sh)^box(-20,200,y0,y1,0,H); o=CS.hull_points(np.array([p for q in c.slice(20).to_polygons() for p in q]))
cover=c+(o-o.offset(-9,L.JoinType.Miter)).extrude(2.4).translate((0,0,H-.01))      # a frame in place of the top keeps the walls as stiff as in the full case
# ---------------- checks
rep('foot seat not empty',(tray^join(L.SEATS^box(-20,200,-5,90,0,.38))).volume()); rep('corner posts',4-len([p for p in (tray^box(-20,90,-5,90,25,26)).decompose() if p.volume()>10]),0); rep('base pieces',len(tray.decompose())-1,0); rep('cover pieces',len(cover.decompose())-1,0)
CK=both(box(L.C-7,L.C+7,-1,5.5,2,20)); fx=tray+gate; rest=fx-CK; S=SLIDE
rep('exit in base',(gate^tray).volume()); rep('exit goes in',max((gate.translate((0,0,z))^tray).volume() for z in range(0,45,3)))
k=gate.bounding_box()
for n,a in (('turned',(0,0,180)),('upside down',(180,0,0)),('both',(0,180,0))):      # the exit fits one way only
    w=gate.translate((-k[0]-1.15,-36,0)).rotate(a).translate((k[0]+1.15,36,0)); w=w.translate((0,0,k[2]-w.bounding_box()[2])); z=next((float(z) for z in np.arange(45,0,-.25) if (w.translate((0,0,float(z)))^tray).volume()>.05),0); print(f'exit {n}: {z:.1f} mm too high'); rep(f'exit goes in {n}',8-z,0)
for z in (0,.5,1,2,4,6,8,10,14,20,28,36,44): rep(f'drop at {z} up',(cover.translate((-S,0,z+.01))^rest).volume())
for s in np.arange(-S,.01,.25): rep(f'slide {s}',(cover.translate((float(s),0,.01))^rest).volume())
rep('click clear at drop',(cover.translate((-S,0,.01))^tray^CK).volume())
rep('no click',not any((cover.translate((-float(q),0,.01))^tray^CK).volume()>1e-3 for q in np.arange(.5,1.7,.1)),0)
rep('no rear stop',(cover.translate((.6,0,0))^rest).volume()<1,0)
hooks=lambda x,z: len([p for p in (cover.translate((x,0,z))^rest).decompose() if p.volume()>.05])
for u in (.8,2.5): n=(hooks(0,u),hooks(-u,u)); print(f'lift {u}: {n[0]} hooks hold; if it also moves {u} forward: {n[1]}'); rep('lift',4-min(n),0)
rep('lifts out when unlocked',(cover.translate((-S,0,2.5))^rest).volume())
def air(m):      # material that starts in mid-air: each new layer must touch the layer below
    k=m.bounding_box(); w=0
    for z in np.arange(k[2]+.3,k[5],.2):
        a=m.slice(float(z)); u=m.slice(float(z-.2))
        w=max([w]+[p.area() for p in a.decompose() if (p^u).area()<1e-3])
    return w
P=dict(base=onbed(tray),cover=onbed(cover.rotate((180,0,0))),exit=onbed(gate.rotate((0,-90,0))))
for n,m in P.items():
    rep(f'{n} starts in mid-air',air(m)); k=m.bounding_box(); print(n,'%.0f x %.0f x %.0f mm, %.1f cm3'%(k[3]-k[0],k[4]-k[1],k[5]-k[2],m.volume()/1e3)); q=tm(m); rep(f'{n} not closed',not q.is_watertight,0); q.export(f'print/test-print/corner-lock-test-{n}.stl')
print('problems',bad)
if bad: sys.exit(1)
print('Next: .venv/bin/python plate_times.py test-corner')
