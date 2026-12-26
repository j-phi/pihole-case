"""Makes the Bambu Studio projects in print/style-A/: dual-pi4-case-125mm-full-bay.3mf (full cable bay with the Everything exit, the
default design), dual-pi4-case-125mm-cable-bay.3mf (short cable bay with the Server exit) and dual-pi4-case-125mm.3mf (open rear).
It also makes print/test-print/latch-test.3mf, a small test of the slide lock.
Run with "full", "bay", "open" or "latch" to make only one. Projects for the P1S (0.4 mm nozzle, PCTG).
The shell and base use the slide lock. Print plates 1 to 3, then only ONE of plates 4 to 6 (4 is the default).
Uses the 3D-Fuel PCTG Pro presets if Bambu Studio has them, else Generic PCTG. Needs Bambu Studio on macOS."""
import glob, json, os, subprocess, sys, tempfile, zipfile
import numpy as np, trimesh
APP='/Applications/BambuStudio.app/Contents'
BBL=APP+'/Resources/profiles/BBL'
USER=os.path.expanduser('~/Library/Application Support/BambuStudio/user')
if len(sys.argv)<2: sys.exit(any([p.wait() for p in [subprocess.Popen([sys.executable,__file__,k]) for k in ('full','bay','open','latch')]]))
KIND=sys.argv[1]; SFX={'full':'-bay-slide','bay':'-shortbay-slide','open':'-slide','latch':'-slide'}[KIND]; EXIT={'full':'everything','bay':'server'}.get(KIND)
OUT=os.path.abspath({'full':'print/style-A/dual-pi4-case-125mm-full-bay','bay':'print/style-A/dual-pi4-case-125mm-cable-bay','open':'print/style-A/dual-pi4-case-125mm','latch':'print/test-print/latch-test'}[KIND]+'.3mf')
PRINTER,PROCESS,GENERIC='Bambu Lab P1S 0.4 nozzle','0.20mm Standard @BBL X1C','Generic PCTG @BBL X1C'
VENDOR_FIL,VENDOR_PROC='3D-Fuel PCTG Pro @Bambu Lab P1S 0.4 nozzle','3DF PCTG Pro 0.20mm Standard @BBL X1C'

def system(kind,name):            # a system preset with all parents and templates merged
    d=json.load(open(f'{BBL}/{kind}/{name}.json')); m={}
    if d.get('inherits'): m.update(system(kind,d['inherits']))
    for i in d.get('include',[]): m.update({k:v for k,v in system(kind,i).items() if k not in('name','type','from','instantiation')})
    m.update(d); m.pop('include',None); return m
def user(kind,name):
    f=glob.glob(f'{USER}/*/{kind}/**/{glob.escape(name)}.json',recursive=True); return json.load(open(f[0])) if f else None
def over(base,d):                 # 'nil' keeps the parent value
    for k,v in d.items():
        if k in('name','from','inherits','version','print_settings_id','process_notes'): continue
        b=base.get(k)
        base[k]=[b[min(i,len(b)-1)] if x=='nil' else x for i,x in enumerate(v)] if isinstance(v,list) and isinstance(b,list) else v
    return base

machine=system('machine',PRINTER); proc=system('process',PROCESS); stock=dict(proc); fil=system('filament',GENERIC)
vf,vp=user('filament',VENDOR_FIL),user('process',VENDOR_PROC)
if vf and vp:
    proc=over(proc,vp); fil={**fil,**vf,'filament_notes':'','inherits':GENERIC}; print('filament preset:',VENDOR_FIL)
else: print('filament preset:',GENERIC)
proc.update(wall_loops='4',sparse_infill_density='25%',sparse_infill_pattern='gyroid',enable_support='0',
            brim_type='no_brim',seam_position='back',enable_prime_tower='0',curr_bed_type='Textured PEI Plate')
for d in (machine,proc,fil): d['from']='system'

tmp=tempfile.mkdtemp()
def stl(name,m): f=f'{tmp}/{name}.stl'; m.export(f); return f
def load(f,turn=0):
    m=trimesh.load(f); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(turn),[0,0,1]))
    b=m.bounds; m.apply_translation([-(b[0][0]+b[1][0])/2,-(b[0][1]+b[1][1])/2,-b[0][2]]); return m
def obj(name,m,xy,**params):
    return dict(path=stl(name,m),count=len(xy),filaments=[1],assemble_index=[0]*len(xy),subtype='normal',
                pos_x=[float(p[0]) for p in xy],pos_y=[float(p[1]) for p in xy],pos_z=[0.0]*len(xy),print_params=params)
def plate(name,*objs): return dict(plate_name=name,need_arrange=False,plate_params={},objects=list(objs))
BRIM=lambda w: dict(brim_type='outer_only',brim_width=str(w))
A='print/style-A/'
t=trimesh.load('print/test-print/fit-and-port-test.stl').split(only_watertight=False)
board,gauge=sorted(t,key=lambda m:-m.extents[0])
def part(m): m=m.copy(); b=m.bounds; m.apply_translation([-(b[0][0]+b[1][0])/2,-(b[0][1]+b[1][1])/2,-b[0][2]]); return m
T='print/test-print/latch-test-'
LATCH=lambda y: [obj('latch-base',load(T+'base.stl'),[(80,y)]),obj('latch-clip-1',load(T+'clip-1.stl'),[(128,y)]),obj('latch-clip-2-firm',load(T+'clip-2.stl'),[(176,y)])]
plates=[
  plate('1 Test print first',obj('test-plate',part(board),[(128,160)]),obj('groove-gauge',part(gauge),[(150,210)]),*LATCH(58)),
  plate('2 Shell with slide lock',obj('shell',load(A+'shell'+SFX+'.stl',90),[(128,128)])),
  plate('3 Base, look-only button'+(', cable exit' if EXIT else ''),obj('base',load(A+'base'+SFX+'.stl',90),[(128,128)],**BRIM(5)),obj('button-look-only',load(A+'accent-button-look-only.stl'),[(200,128)]),*([obj('cable-exit-'+EXIT,load(f'print/shared/cable-exit-{EXIT}.stl'),[(56,128)])] if EXIT else [])),
  *[plate(f'{4+i} Sleds for {t}',*[obj(f'sled-{m}-{j}',load(f'print/shared/sled-{m}-2x.stl'),[(128,y)]) for j,y in ((1,80),(2,160))],
          *([obj(f'cap-{j}',load('print/shared/cap-for-snap-sled-2x.stl'),[(128,y)],sparse_infill_density='100%') for j,y in ((1,215),(2,232))] if m=='snap' else []))
    for i,(m,t) in enumerate((('snap','snap caps'),('screws','screws'),('rivets','push rivets')))],
]
if KIND=='latch': plates=[plate('Latch test',*LATCH(128))]
for n,d in (('machine',machine),('process',proc),('filament',fil),('list',dict(plates=plates))): json.dump(d,open(f'{tmp}/{n}.json','w'),indent=1)
cmd=[APP+'/MacOS/BambuStudio','--datadir',tmp+'/data','--debug','2','--load-settings',f'{tmp}/machine.json;{tmp}/process.json','--load-filaments',f'{tmp}/filament.json',
     '--load-assemble-list',f'{tmp}/list.json','--arrange','0','--orient','0','--outputdir',tmp,'--export-3mf',os.path.basename(OUT)]
r=subprocess.run(cmd,capture_output=True,text=True)
if r.returncode: sys.exit((r.stdout+r.stderr)[-3000:])
# Record what differs from the stock presets. Without this, Bambu Studio can go back to the stock values.
NAME='Pi case PCTG 0.20mm'
SKIP={'name','from','inherits','print_settings_id','type','setting_id','instantiation','description','compatible_printers','version'}
diff=sorted(k for k,v in proc.items() if k not in SKIP and v!=stock.get(k))
z=zipfile.ZipFile(tmp+'/'+os.path.basename(OUT)); files=[(i,z.read(i)) for i in z.infolist()]; z.close()
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
    for i,b in files:
        if i.filename=='Metadata/project_settings.config':
            c=json.loads(b); c['print_settings_id']=NAME
            c['inherits_group']=[PROCESS,'',''] ; c['different_settings_to_system']=[';'.join(diff),'','']; b=json.dumps(c,indent=4).encode()
        z.writestr(i.filename,b)
print('changed from stock:',', '.join(diff)); print(OUT)
