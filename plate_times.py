"""Makes one print-ready Bambu Studio file for every plate that the viewer can show, in print/plates/.
Then slices each file and writes the time (s) and filament (g) to web/times.json.
Uses the settings and plate layouts of make_project.py. Needs Bambu Studio on macOS. Takes a few minutes."""
import json, os, re, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor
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
def name(k):      # file name for a plate. plateFile() in web/bed.js makes the same names
    for a,b in (('one-','one-plate-'),('tall','125mm'),('low','117mm'),('-short','-short-bay'),('-full','-full-bay'),('-server','-server-exit'),('-all','-everything-exit'),('-cap','-working-button'),('-look','-look-only-button')): k=k.replace(a,b)
    return 'pi-case-'+k+'.3mf'
def run(k):
    d=f'{TMP}/{k}'; os.makedirs(d); f=f'{d}/{name(k)}'; end=src.index(']\n',src.index('for i,(m,t) in enumerate'))+2
    code=src[:end]+f'plates=[{P[k]}]\n'+src[z:]; code=re.sub(r'^OUT=.*$',f'OUT={f!r}',code,flags=re.M); open(d+'/gen.py','w').write(code)
    r=subprocess.run([sys.executable,d+'/gen.py','open'],capture_output=True,text=True)
    if r.returncode: sys.exit(f'{k}: {(r.stdout+r.stderr)[-500:]}')
    r=subprocess.run(['/Applications/BambuStudio.app/Contents/MacOS/BambuStudio','--datadir',d+'/data','--debug','2','--slice','0','--outputdir',d,'--export-3mf','o.3mf',f],capture_output=True,text=True)
    if r.returncode: sys.exit(f'{k}: {(r.stdout+r.stderr)[-500:]}')
    c=zipfile.ZipFile(d+'/o.3mf').read('Metadata/slice_info.config').decode(); w=re.findall(r'<warning[^>]*>',c); shutil.copy(f,DIR)
    v=[int(re.search(r'key="prediction" value="(\d+)"',c)[1]),round(float(re.search(r'key="weight" value="([\d.]+)"',c)[1]),1)]; print(k,*v,*w,flush=True); return k,v
if __name__=='__main__':
    out=json.load(open('web/times.json')) if sys.argv[1:] else {}      # with names as arguments: make only these plates
    with ThreadPoolExecutor(6) as ex: out.update(ex.map(run,sys.argv[1:] or P))
    out={k:out[k] for k in P if k in out}; json.dump(out,open('web/times.json','w'),indent=0); print(len(out),'plates of',len(P))
