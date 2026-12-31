"""Slices every plate that the viewer can make, and writes the time (s) and filament (g) to web/times.json.
web/make-plates.mjs makes the files, with the same code as the page. So each time is for the file that the user downloads.
Run web/pack.py first after a change in make_project.py: it writes the settings to web/print.json. Needs node, and Bambu Studio on macOS.

Use: .venv/bin/python plate_times.py [--missing] [what ...]
  nothing      all plates
  a plate key  only that plate
  other text   all plates with this text in the key (bridge, one-, base-low)
  --missing    only the plates that have no time in web/times.json
web/times.json is written after each plate, so you can stop and continue with --missing."""
import json, os, re, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
TMP=tempfile.mkdtemp(); T='web/times.json'; NODE=['node','web/make-plates.mjs']
def sh(k,cmd,d=None,cwd=None):
    r=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,**({'TMPDIR':d} if d else {})},cwd=cwd)      # temporary files go into d
    if r.returncode: raise RuntimeError(f'{k}: {(r.stdout+r.stderr)[-500:]}')
    return r.stdout+r.stderr
def run(k):
    d=f'{TMP}/{k}'; os.makedirs(d)
    try:
        sh(k,[*NODE,'make',d,k])
        log=sh(k,['/Applications/BambuStudio.app/Contents/MacOS/BambuStudio','--datadir',d+'/data','--debug','2','--slice','0','--outputdir',d,'--export-3mf','o.3mf',f'{d}/{k}.3mf'],d,d)
        c=zipfile.ZipFile(d+'/o.3mf').read('Metadata/slice_info.config').decode()
        w=re.findall(r'<warning[^>]*>',c)+sorted({'WARNING '+l.split('] ')[-1] for l in log.splitlines() if 'conflict' in l.lower() or 'slicing warnings' in l})      # with floating parts, for example
        return k,[int(re.search(r'key="prediction" value="(\d+)"',c)[1]),round(float(re.search(r'key="weight" value="([\d.]+)"',c)[1]),1)],w
    finally: shutil.rmtree(d,ignore_errors=True)
def select(args,P):
    o=set()
    for a in args or ['']:
        m=[a] if a in P else [k for k in P if a in k]
        if not m: sys.exit(f'no plate matches {a!r}')
        o.update(m)
    return [k for k in P if k in o]
if __name__=='__main__':
    P=sh('list',[*NODE,'list']).split(); out=json.load(open(T)) if os.path.exists(T) else {}; bad=[]; n=warn=0
    keys=select([a for a in sys.argv[1:] if a!='--missing'],P)
    if '--missing' in sys.argv: keys=[k for k in keys if k not in out]
    print(len(keys),'plates to slice',flush=True); ex=ThreadPoolExecutor(6)
    try:
        jobs={ex.submit(run,k):k for k in keys}
        for j in as_completed(jobs):
            try: k,v,w=j.result()
            except Exception as e: print('FAIL',jobs[j],e,flush=True); bad.append(jobs[j]); continue
            print(k,*v,*w,flush=True); out[k]=v; n+=1; warn+=bool(w)
            with open(T+'.part','w') as f: json.dump({k:out[k] for k in P if k in out},f,indent=0)
            os.replace(T+'.part',T)
    finally: ex.shutdown(cancel_futures=True); shutil.rmtree(TMP,ignore_errors=True)
    print(n,'plates sliced,',warn,'with a warning.',len([k for k in P if k in out]),'of',len(P),'have a time'); sys.exit(f'failed: {" ".join(bad)}' if bad else 0)
