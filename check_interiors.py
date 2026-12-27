"""Checks every variant of the new interiors: the model checks in interior.py (fit, closing motion, hooks, ties, print rules) and the cable routes in check_cables.py.
Use: .venv/bin/python check_interiors.py            all 48 bases, all cable exits
     .venv/bin/python check_interiors.py aqueduct tall     only variants with these words"""
import os,subprocess,sys,itertools,time
from concurrent.futures import ThreadPoolExecutor
OUT=os.environ.get('OUT','/tmp/lk')+'/v'; os.makedirs(OUT,exist_ok=True)
subprocess.run(['node','web/dump.mjs'],check=True)
V=[v for v in itertools.product(('soft','aqueduct','bridge','brutalist'),('tall','low'),('slide','screws'),('open','short','full')) if all(w in v for w in sys.argv[1:])]
def run(a):
    (s,h,l,r),x=a; e={**os.environ,'STYLE':s,'HEIGHT':h,'LOCK':l,'REAR':r}; c=[sys.executable,'interior.py'] if x=='model' else [sys.executable,'design/mockups/cables_mockup.py',x]
    p=subprocess.run(c,env=e,capture_output=True,text=True); o=p.stdout+p.stderr[-1500:]; n='-'.join((s,h,l,r)); open(f'{OUT}/{n}.{x}.txt','w').write(o); return n,x,p.returncode,[l.strip() for l in o.splitlines() if 'FAIL' in l or 'Error' in l]
models=[(v,'model') for v in V]; models.sort(key=lambda a:a[0][0]!='soft')      # soft first: it makes the covers
cables=[(v,x) for v in V for x in (('all','server','bundle') if v[3]!='open' else ('open',))]
t=time.time(); bad=0
with ThreadPoolExecutor(5) as ex:
    for group in (models,cables):      # the cable checks use the saved shapes
        for n,x,c,f in ex.map(run,group): bad+=c!=0; print(n,x,'ok' if c==0 else 'FAIL '+' | '.join(f[:5]),flush=True)
print(len(models),'models,',len(cables),'cable checks, failures',bad,f'({time.time()-t:.0f} s)'); sys.exit(bad>0)
