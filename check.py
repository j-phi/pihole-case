from case import *
P=build(); P['A look-only button']=build({'A':('',lambda:style_A(False))})['A']; P['A-117mm look-only button']=build({'A-117mm':('',lambda:style_A(False))})['A-117mm']
for q in ('rivets','snap'): P['A '+q]=build({'A':STYLES['A']},q)['A']; P['A-117mm '+q]=build({'A-117mm':STYLES['A-117mm']},q)['A-117mm']
eps=0.02; bad=0
def iv(a,b): return (a^b).volume()
def rep(label,v,lim=eps):
    global bad
    if v>lim: bad+=1; print('  FAIL',label,round(v,2))
for k,parts in P.items():
    d={n:m for n,m,_ in parts}; print('Style',k)
    set_raise(k); B=[board(y) for y in YP]; PL=[plugs(y) for y in YP]
    if k[0]!='A' and '--all' not in __import__('sys').argv: continue
    for n,m in d.items():
        if not n.startswith('rivet') and len(m.decompose())!=1 and n!='label-text': bad+=1; print('  FAIL loose pieces',n,len(m.decompose()))
        if m.status()!=manifold3d.Error.NoError: bad+=1;print('  FAIL status',n)
    names=list(d)
    for i,a in enumerate(names):
        for b in names[i+1:]:
            v=iv(d[a],d[b])
            if k!='A' and k[0]=='A' and a+b in('shellaccent-button-look-only','accent-button-look-onlyshell'): print(f'  look-only button press-fit ribs overlap the hole by {v:.2f} mm3 (intended)'); assert .1<v<3; continue
            if v>eps and not('screw' in a+b): rep(f'{a} x {b}',v)      # screws form threads
    case=[(n,m) for n,m in d.items()]
    fixed=U([d['shell'],d['base']]+[m for n,m,_ in parts if n[:3] in('dis','acc','woo','lab','swi')])
    for i in (0,1):
        for bn,bm in B[i].items():
            for n,m in case: rep(f'pi{i+1} {bn} x {n}',iv(bm,m))
        for pn,pm in PL[i].items():
            for n,m in case: rep(f'pi{i+1} plug {pn} x {n}',iv(pm,m))
            for pn2,pm2 in PL[i].items():
                if pn<pn2: rep(f'plugs {pn} x {pn2}',iv(pm,pm2))
            for bn,bm in B[1-i].items(): rep(f'plug {pn} x other pi {bn}',iv(pm,bm))
    # heat-sink air: grow reserve by SINK_AIR toward -Y
    for i in (0,1):
        g=B[i]['reserve']+B[i]['reserve'].translate((0,-SINK_AIR,0))
        for n,m in case: rep(f'sink+air{i+1} x {n}',iv(g,m))
        mins=min(B[i]['reserve'].min_gap(m,60) for n,m in case if n not in ('base',f'sled-{i+1}') and not n.startswith(('cap','rivet','screw')))
        print(f'  Pi{i+1} heat-sink reserve: nearest other part {mins:.1f} mm')
    # shell lift with rear AND bottom plugs fitted
    inner=U([d['base'],d['sled-1'],d['sled-2']]+[m for n,m in d.items() if n.startswith(('cap','rivet')) or (n.startswith('screw') and 'case' not in n)]+[x for b in B for n,x in b.items() if n!='tails']+[x for p in PL for x in p.values()])
    mv=U([d['shell']]+[m for n,m,_ in parts if n[:3] in('dis','acc','woo','lab','swi')])
    rep('shell lift',max(iv(mv.translate((0,0,z)),inner) for z in (.5,1,2,4,8,12,16,24,32,40,48,56,64,72,80,88,96,104,112)))
    # sled + board lift, shell off, own plugs removed, other Pi still fully cabled
    for i in (0,1):
        mv=U([d[f'sled-{i+1}']]+[x for n,x in B[i].items()]+[m for n,m in d.items() if re.match(rf'(cap|screw|rivet-body|rivet-pin)-{i+1}',n)])
        o=1-i; st=U([d['base'],d[f'sled-{o+1}']]+[x for x in B[o].values()]+[x for x in PL[o].values()])
        rep(f'sled {i+1} lift',max(iv(mv.translate((0,0,z)),st) for z in (.5,1,2,4,8,12,16,24,32,40,48,56,64)))
    bb=d['shell'].bounding_box(); b2=d['base'].bounding_box()
    print('  outer size',[round(max(bb[j+3],b2[j+3])-min(bb[j],b2[j]),1) for j in range(3)],'printed volume cm3',round(sum(m.volume() for n,m in d.items() if not n.startswith(('screw','rivet')) and n!='switch')/1000,1))
import glob
for f in sorted(glob.glob('print/**/*.stl',recursive=True)):
    t=trimesh.load(f); n=t.face_normals; z=t.triangles[:,:,2]
    o=(n[:,2]<-.72)&(z.min(1)>.05); cz=np.round(z[o].mean(1),1)
    bad+=not t.is_watertight
    big={}
    for h,a in zip(cz,t.area_faces[o]): big[h]=big.get(h,0)+a
    if 'style-A' in f or not t.is_watertight: print(f, 'watertight' if t.is_watertight else 'NOT WATERTIGHT',np.round(t.extents,1),'flat overhangs z:mm2',{float(k):round(float(v),1) for k,v in big.items() if v>6})
print('FAILURES',bad)
