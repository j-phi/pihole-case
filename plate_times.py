"""Makes one print-ready Bambu Studio file for every plate that the viewer can show, in print/plates/.
Then slices each file and writes the time (s) and filament (g) to web/times.json.
Uses the settings and plate layouts of make_project.py. Needs Bambu Studio on macOS.
The four new interiors take their shapes from build/interiors/ (export_interiors.py). Their all-parts plates are only sliced, not kept.

Use: .venv/bin/python plate_times.py [--missing] [what ...]
  nothing      all plates
  a plate key  only that plate
  new          all plates of the new interiors and the corner lock test
  original     all plates of the Original interior
  other text   all plates with this text in the key (bridge, one-, base-low)
  --missing    only the plates that have no time in web/times.json
web/times.json is written after each plate, so you can stop and continue with --missing."""
import getpass, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
src=open('make_project.py').read(); a=src.index('plates=['); z=src.index('NF=max('); TMP=tempfile.mkdtemp(); DIR='print/plates'; os.makedirs(DIR,exist_ok=True)
P={'test':"{**plates[0],'objects':plates[0]['objects'][:2]}",'test-latch':'plates[0]',**{f'small-{m}-{b}':f"small('{m}','{n}')" for m in ('snap','screws','rivets') for b,n in (('cap','cap'),('look','look-only'))}}
for h,d in (('tall','A'),('low','A-117mm')):
    for lk in ('screws','slide'):
        for bay in ('','short','full'):
            f=f"'print/style-{d}/%s{ {'':'','short':'-shortbay','full':'-bay'}[bay] }{'-slide'*(lk=='slide')}.stl'"; k=f'{h}-{lk}'+('-'+bay if bay else '')
            P['shell-'+k]=f"plate('Shell',obj('shell',load({f%'shell'},90),[(128,128)]))"
            for g,n in ((('server','server'),('all','everything')) if bay else (('',''),)):
                e=f",obj('cable-exit-{n}',load('print/shared/cable-exit-{n}.stl'),[(56,128)])" if g else ''; sf={'':'','short':'-shortbay','full':'-bay'}[bay]+'-slide'*(lk=='slide'); q='-'+g if g else ''
                P['base-'+k+q]=f"plate('Base',obj('base',load({f%'base'},90),[(128,128)],**BRIM(5)){e})"
                P['one-'+k+q]=f"everything('print/style-{d}/',{sf!r},{n!r})"
# the new interiors: one base for each style, one slide cover for all styles, the original shell for screws
INT=os.environ.get('INTERIORS','build/interiors'); NEW={}; NEED={}
def new(k,code,*need): NEW[k]=code; NEED[k]=list(need)
C=[f'print/test-print/corner-lock-test-{n}.stl' for n in ('base','cover','exit')]      # made by design/mockups/corner_lock_test.py
new('test-corner',f"plate('Corner lock test',obj('base',load({C[0]!r}),[(75,95)],**BRIM(5)),obj('cover',load({C[1]!r}),[(185,95)]),obj('exit',load({C[2]!r}),[(75,184)]))",*C)
for h,d in (('tall','A'),('low','A-117mm')):
    D=f'print/style-{d}/'
    for bay in ('','short','full'):
        rear=bay or 'open'; B='-'+bay if bay else ''; cover=f'{INT}/cover-{h}-{rear}.stl'
        new(f'shell-{h}-slide{B}-push',f"plate('Shell',obj('shell',load({cover!r},90),[(128,128)]))",cover)
        for lk in ('screws','slide'):
            shell=cover if lk=='slide' else D+f"shell{ {'':'','short':'-shortbay','full':'-bay'}[bay] }.stl"
            for s in ('soft','aqueduct','bridge','brutalist'):
                base=f'{INT}/base-{s}-{h}-{lk}-{rear}.stl'
                for g in (('server','all','bundle') if bay else ('',)):
                    gate=f"{INT}/exit-{s if g=='bundle' else 'hard' if s=='brutalist' else 'round'}-{g}.stl" if g else None; q='-'+g if g else ''
                    ex=f",obj('cable-exit-{g}',load({gate!r}),[(56,128)])" if g else ''; more=[gate] if g else []
                    new(f'base-{h}-{lk}{B}{q}-{s}',f"plate('Base',obj('base',load({base!r},90),[(128,128)],**BRIM(5)){ex})",base,*more)
                    new(f'one-{h}-{lk}{B}{q}-{s}',f"everything({D!r},'',{g!r},base={base!r},shell={shell!r},gate={gate!r})",base,shell,*more)
P.update(sorted(NEW.items(),key=lambda a:a[0]=='test-corner'))
def name(k):      # file name for a plate. plateFile() in web/bed.js makes the same names
    for a,b in (('one-','one-plate-'),('tall','125mm'),('low','117mm'),('-short','-short-bay'),('-full','-full-bay'),('-server','-server-exit'),('-all','-everything-exit'),('-bundle','-bundle-exit'),('-push','-push-back-lock'),('-cap','-working-button'),('-look','-look-only-button')): k=k.replace(a,b)
    return 'pi-case-'+k+'.3mf'
assert len({name(k) for k in P})==len(P),'two plates have the same file name'
PRIVATE=[b'/Users/',getpass.getuser().encode()]
def pack(f,to):      # the same file with stronger compression. Stops if it contains a private path or the user name
    with zipfile.ZipFile(f) as a, zipfile.ZipFile(to+'.part','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for i in a.infolist():
            b=a.read(i); assert i.filename.endswith('.png') or not any(p in b for p in PRIVATE),f'private text in {i.filename}'
            z.writestr(i.filename,b,compresslevel=9)
    os.replace(to+'.part',to)
def sh(k,cmd,d,cwd=None):
    r=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'TMPDIR':d},cwd=cwd)      # temporary files go into d
    if r.returncode: raise RuntimeError(f'{k}: {(r.stdout+r.stderr)[-500:]}')
    return r.stdout+r.stderr
def run(k):
    d=f'{TMP}/{k}'; os.makedirs(d); f=f'{d}/{name(k)}'
    try:
        end=src.index(']\n',src.index('for i,(m,t) in enumerate'))+2
        code=src[:end]+f'plates=[{P[k]}]\n'+src[z:]; code=re.sub(r'^OUT=.*$',lambda m:f'OUT={f!r}',code,flags=re.M); open(d+'/gen.py','w').write(code)
        sh(k,[sys.executable,d+'/gen.py','open'],d)
        log=sh(k,['/Applications/BambuStudio.app/Contents/MacOS/BambuStudio','--datadir',d+'/data','--debug','2','--slice','0','--outputdir',d,'--export-3mf','o.3mf',f],d,d)
        c=zipfile.ZipFile(d+'/o.3mf').read('Metadata/slice_info.config').decode()
        w=re.findall(r'<warning[^>]*>',c)+sorted({'WARNING '+l.split('] ')[-1] for l in log.splitlines() if 'conflict' in l.lower() or 'slicing warnings' in l})      # with floating parts, for example
        v=[int(re.search(r'key="prediction" value="(\d+)"',c)[1]),round(float(re.search(r'key="weight" value="([\d.]+)"',c)[1]),1)]
        if not (k in NEW and k.startswith('one-')): pack(f,f'{DIR}/{name(k)}')      # all-parts plates of the new interiors: time and weight only, to keep the repo small
    finally: shutil.rmtree(d,ignore_errors=True)
    print(k,*v,*w,flush=True); return k,v
def select(args):
    if not args: return list(P)
    o=set()
    for a in args:
        m=[a] if a in P else [k for k in P if (k in NEW if a=='new' else k not in NEW if a=='original' else a in k)]
        if not m: sys.exit(f'no plate matches {a!r}')
        o.update(m)
    return [k for k in P if k in o]
def save(t):      # keeps all old entries, in the order of P
    t={**{k:t[k] for k in P if k in t},**t}
    with open('web/times.json.part','w') as f: json.dump(t,f,indent=0)
    os.replace('web/times.json.part','web/times.json')
if __name__=='__main__':
    out=json.load(open('web/times.json')) if os.path.exists('web/times.json') else {}
    keys=select([a for a in sys.argv[1:] if a!='--missing'])
    if '--missing' in sys.argv: keys=[k for k in keys if k not in out]
    gone={k:[f for f in NEED.get(k,[]) if not os.path.exists(f)] for k in keys}; gone={k:v for k,v in gone.items() if v}
    if gone: print(len(gone),'plates skipped, files are missing:',*sorted({f for v in gone.values() for f in v}),sep='\n  ')
    keys=[k for k in keys if k not in gone]; bad=list(gone); n=0; print(len(keys),'plates to make',flush=True)
    ex=ThreadPoolExecutor(6)
    try:
        jobs={ex.submit(run,k):k for k in keys}
        for j in as_completed(jobs):
            try: k,v=j.result()
            except Exception as e: print('FAIL',jobs[j],e,flush=True); bad.append(jobs[j]); continue
            out[k]=v; n+=1; save(out)
    finally: ex.shutdown(cancel_futures=True); shutil.rmtree(TMP,ignore_errors=True)
    print(n,'plates made,',len([k for k in P if k in out]),'of',len(P),'have a time'); sys.exit(f'failed or skipped: {" ".join(bad)}' if bad else 0)
