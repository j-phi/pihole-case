"""Slices every print plate that the viewer can show, and writes the time (s) and filament (g) to web/times.json.
Uses the settings and plate layouts of make_project.py. Needs Bambu Studio on macOS. Takes a few minutes."""
import json, os, re, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor
src=open('make_project.py').read(); a=src.index('plates=['); z=src.index("for n,d in (('machine'"); TMP=tempfile.mkdtemp()
P={'test':"{**plates[0],'objects':plates[0]['objects'][:2]}",'test-latch':'plates[0]',**{f'sled-{m}':f'plates[{3+i}]' for i,m in enumerate(('snap','screws','rivets'))}}
for h,d in (('tall','A'),('low','A-117mm')):
    for lk in ('screws','slide'):
        for bay in ('','short','full'):
            f=f"'print/style-{d}/%s{ {'':'','short':'-shortbay','full':'-bay'}[bay] }{'-slide'*(lk=='slide')}.stl'"; k=f'{h}-{lk}'+('-'+bay if bay else '')
            P['shell-'+k]=f"plate('s',obj('shell',load({f%'shell'},90),[(128,128)]))"
            for g,n in ((('server','server'),('all','everything')) if bay else (('',''),)):
                P['base-'+k+('-'+g if g else '')]=f"plate('b',obj('base',load({f%'base'},90),[(128,128)],**BRIM(5)),obj('button',load('print/style-A/accent-button-look-only.stl'),[(200,128)])"+(f",obj('exit',load('print/shared/cable-exit-{n}.stl'),[(56,128)])" if g else '')+')'
def run(k):
    d=f'{TMP}/{k}'; os.makedirs(d); f=d+'/p.3mf'; end=src.index(']\n',src.index('for i,(m,t) in enumerate'))+2
    code=src[:end]+f'plates=[{P[k]}]\n'+src[z:]; code=re.sub(r'^OUT=.*$',f'OUT={f!r}',code,flags=re.M); open(d+'/gen.py','w').write(code)
    r=subprocess.run([sys.executable,d+'/gen.py','open'],capture_output=True,text=True)
    if r.returncode: sys.exit(f'{k}: {(r.stdout+r.stderr)[-500:]}')
    r=subprocess.run(['/Applications/BambuStudio.app/Contents/MacOS/BambuStudio','--datadir',d+'/data','--debug','2','--slice','0','--outputdir',d,'--export-3mf','o.3mf',f],capture_output=True,text=True)
    if r.returncode: sys.exit(f'{k}: {(r.stdout+r.stderr)[-500:]}')
    c=zipfile.ZipFile(d+'/o.3mf').read('Metadata/slice_info.config').decode(); w=re.findall(r'<warning[^>]*>',c)
    v=[int(re.search(r'key="prediction" value="(\d+)"',c)[1]),round(float(re.search(r'key="weight" value="([\d.]+)"',c)[1]),1)]; print(k,*v,*w,flush=True); return k,v
out=json.load(open('web/times.json')) if sys.argv[1:] else {}      # with names as arguments: slice only these plates
with ThreadPoolExecutor(4) as ex: out.update(ex.map(run,sys.argv[1:] or P))
json.dump(out,open('web/times.json','w'),indent=0); print(len(out),'plates')
