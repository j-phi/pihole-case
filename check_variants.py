"""Shell lock, cable bay and board mount: every combination against both boards, all plugs, and the closing motion."""
from case import *
import case
import sys, subprocess, itertools
ALL=[(h,l,b,m) for h in ('A','A-117mm') for l in LOCKS for b in ('open',)+tuple(g+'-'+d for d in ('short','full') for g in GATES) for m in MOUNTS]
if len(sys.argv)<2:
    from concurrent.futures import ThreadPoolExecutor
    run=lambda a: subprocess.run([sys.executable,__file__,*a],capture_output=True,text=True)
    with ThreadPoolExecutor(6) as ex: R=list(ex.map(run,ALL))
    for a,r in zip(ALL,R): print(*a,'ok' if r.returncode==0 else 'FAIL\n'+r.stdout+r.stderr[-900:])
    n=sum(r.returncode!=0 for r in R); print('VARIANT FAILURES',n,'of',len(ALL)); sys.exit(n>0)
CK=both(box(RIB_X-6,RIB_X+6,-1,5,2,20))      # the click: the tongue bends here, so contact is correct
h,lock,bay,mt=sys.argv[1:]; gk,dp=(None,'') if bay=='open' else bay.split('-'); bad=0
def rep(l,v,lim=.02):
    global bad
    if v>lim: bad+=1; print('  FAIL',l,round(v,3))
ps=build({h:STYLES[h]},mt,lock,dp)[h]; lk=build({h:('',lambda:style_A(False))},mt,lock,dp)[h]
set_variant(lock,dp); set_raise(h); d={n:m for n,m,_ in ps}
if gk: d['gate']=gate(gk)
B=[board(y) for y in YP]; hard=[('pcb','metal','dark','chips','sinks','reserve','tails')]
for n in ('shell','base')+(('gate',) if gk else ()): rep('loose pieces '+n,len(d[n].decompose())-1)
if gk:      # the exit goes in from above, and it fits one way only
    g=d['gate']; G=case.XR-6.7; k=g.bounding_box(); rep('exit does not go in',max((g.translate((0,0,float(z)))^d['base']).volume() for z in range(0,45,3)))
    for n,a in (('turned',(0,0,180)),('upside down',(180,0,0)),('both',(0,180,0))):
        w=g.translate((-G-1.15,-36,0)).rotate(a).translate((G+1.15,36,0)); w=w.translate((0,0,k[2]-w.bounding_box()[2])); z=next((float(z) for z in np.arange(45,0,-.25) if (w.translate((0,0,float(z)))^d['base']).volume()>.05),0); rep(f'exit goes in {n}',8-z)
for a,b in itertools.combinations(d,2):
    if 'screw' not in a+b and not (a.startswith('rivet') and b.startswith('rivet')): rep(f'{a} x {b}',((d[a]^d[b])-CK if {a,b}=={'shell','base'} and lock=='slide' else d[a]^d[b]).volume())
for i in (0,1):
    pl=plugs(YP[i])
    if dp=='short': pl={k:v^box(-50,112,-50,200,-50,200) for k,v in pl.items() if k[:3]!='usb' or k=='usbc'}      # slim Ethernet plug, no USB
    if dp=='full': pl={k:v^box(-50,121,-50,200,-50,200) for k,v in pl.items()}      # real bodies are 30 to 33 long, see cables.js
    for n,m in d.items():
        for k,q in {**B[i],**pl}.items():
            if not (n=='gate' and k in('tails',)): rep(f'pi{i+1} {k} x {n}',(q^m).volume())
for x in shell_screws():
    for y in (-.5,YIN-8): rep(f'shell screw hole at x {x} blocked',(d['base']^cylY(x,SZ,y,y+8.5,SCREW_PILOT-.05)).volume())
# closing motion: everything that moves with the shell, for both buttons
fixed=U([m for n,m in d.items() if n not in('shell','accent-button-cap','switch') and 'case' not in n]+[v for b in B for k,v in b.items() if k!='tails'])
duponts=U([box(px-1.25,px+1.25,YP[0]-16.7,YP[0]-2.7,case.ZB+50,case.ZB+52.5) for px in (13.45,18.53)])
for name,mv,st in (('working button',U([d['shell'],d['switch'],d['accent-button-cap']]),fixed+duponts),('look-only button',U([d['shell']]+[m for n,m,_ in lk if n.startswith('accent')]),fixed)):
    dx=SLIDE if lock=='slide' else 0
    for z in (0,.3,1,2,4,6,8,10,12,16,20,28,40,56,64,72,80,88,96,104,112,120): rep(f'{name}: shell {z} up',(mv.translate((dx,0,z+(.01 if z==0 else 0)))^st).volume())
    if dx:
        for x in np.arange(0,SLIDE+.01,.25):
            o=mv.translate((float(x),0,.01))^st; w=o^CK
            rep(f'{name}: slide {x}',(o-CK).volume())
            if x==SLIDE: rep('click free when lowered',w.volume())
            if x==0:      # locked: the tongue stays bent a little and holds the shell forward
                f=(mv.translate((0,0,.01))^st^CK).volume(); g=(mv.translate((HOLD/OPEN+.02,0,0))^st^CK).volume(); bad+=not 0<f<g
        if name[0]=='w':
            side=d['shell']^(box(5,X1,-5,9,2,9))      # wedge rails: play of the near wall, and the funnel for a wall that is too far out
            side-=CK; play=lambda x,q: next((float(v) for v in np.arange(0,.6,.01) if (side.translate((x,q*v,.01))^d['base']).volume()>.01),9.)
            o0,o1,i0=play(0,-1),play(SLIDE,-1),play(0,1); print(f'  wall play: out {o0:.2f} locked, out {o1:.2f} lowered, in {i0:.2f}'); bad+=o0>.06 or not .2<o1<.4 or i0>.25
            for a in rail_x():
                tip=(d['base']^box(a+.1,a+RAIL_L-.1,-2,2,7.6,9)).bounding_box()[1]; mouth=(d['shell']^box(a+.1,a+RAIL_L-.1,.1,4,3,3.32)).bounding_box()[1]; print(f'  rail at {a}: catches a wall {mouth-tip:.1f} mm out'); bad+=mouth-tip<2
            # lowering: the posts stop a cover that is too far forward, and a cover that rests against them goes all the way down
            sb=lambda x,z: (mv.translate((float(x),0,z+.01))^st).volume(); H=case.GUIDE_H-3.3
            front={z:next(float(x) for x in np.arange(3.6,-1,-.1) if sb(x,z)>.02) for z in (30,24,18,12,9,6,3,1)}; print('  guide posts stop the cover at',{z:round(x,1) for z,x in front.items()}); bad+=min(front.values())<2.95
            for z in np.arange(0,H+4,1): rep(f'lowered against the posts, {z} up',sb(3.2,float(z)))
            tip=next(float(x) for x in np.arange(3.6,-3,-.1) if sb(x,H-.2)>.02); print(f'  post top catches a cover from {tip:.1f} mm'); bad+=tip>.5
            lim=lambda z: next(float(x) for x in np.arange(3.5,8,.05) if sb(x,z)>.02)-.05
            print(f'  too far back: free to {lim(9):.2f} above the hooks, {lim(7.8):.2f} on the slope, {lim(2):.2f} down'); bad+=lim(7.8)<lim(9)-.06
            # landing line at the front edge: all of it shows when the cover is in the correct position. A cover that is too far forward, or locked, hides it
            fr=d['shell'].bounding_box()[0]; gr=(box(-13.5,-9.5,.5,case.LAND_L-.5,2.6,2.9)-d['base']).bounding_box(); gap=YIN/2-case.ENG['lock'].bounds()[2]-case.LAND_L
            print(f'  landing line {gr[0]:.1f} to {gr[3]:.1f}, front of the cover {fr+3.1:.1f} to {fr+lim(2):.1f}, locked {fr:.1f}, {gap:.1f} to the text'); bad+=not fr+2.9<gr[3]<fr+3.11 or gr[0]<fr or gap<2
            pk=max((mv.translate((float(x),0,.01))^st^box(RIB_X-6,RIB_X+6,-1,3,2,20)).bounding_box()[4]-0 if (mv.translate((float(x),0,.01))^st^box(RIB_X-6,RIB_X+6,-1,3,2,20)).volume()>1e-4 else 0 for x in np.arange(.5,1.6,.1)); print('  click contact seen' if pk else '  NO CLICK'); bad+=not pk
            up=(mv.translate((0,0,.8))^st).volume(); print(f'  lift .8 mm when locked: hooks hold, contact {up:.1f} mm3'); bad+=up<5
            up=(mv.translate((-.8,0,0))^st).volume(); print(f'  push .8 mm too far: stops hold, contact {up:.1f} mm3'); bad+=up<1
sys.exit(bad>0)
