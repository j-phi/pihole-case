"""Puts the mock-up styles into the main page: /tmp/lk/<style>.json -> web/styles.json. Run check_mockups.sh first, web/pack.py after.
The shapes are simplified by 0.005 mm. More than that folds small triangles on the rounded edges. All styles use the cover of 'soft': the brutalist cover differs only by 0.05 cm3 at the inside of the lock."""
import sys,os,json,base64,subprocess,numpy as np; sys.dont_write_bytecode=True; sys.path.insert(0,os.getcwd())
from manifold3d import Manifold,Mesh
if len(sys.argv)>1:      # the two cable exits of one style
    os.environ['STYLE']=sys.argv[1]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import corner_lock as L
    print(json.dumps({k:L.case.pk(L.gate(k).simplify(.005)) for k in ('all','server')})); sys.exit()
from case import pk
S=('soft','aqueduct','bridge','brutalist'); D={s:json.load(open(f'/tmp/lk/{s}.json')) for s in S}
def M(q): return Manifold(Mesh(np.frombuffer(base64.b64decode(q['v']),'<f4').reshape(-1,3).copy(),np.frombuffer(base64.b64decode(q['f']),'<u4').reshape(-1,3).copy()))
P={s:subprocess.Popen([sys.executable,__file__,s],stdout=subprocess.PIPE,text=True) for s in ('soft','brutalist')}
o=dict(base={s:pk((M(D[s]['base'])+M(D[s]['mid'])).simplify(.005)) for s in S},shell=pk(M(D['soft']['shell']).simplify(.005)),ties=pk(M(D['soft']['ties']).simplify(.005)))
G={s:json.loads(p.communicate()[0].splitlines()[-1]) for s,p in P.items()}; o['gate']={('hard' if s=='brutalist' else 'round')+'-'+k:v for s,g in G.items() for k,v in g.items()}
json.dump(o,open('web/styles.json','w')); print(os.path.getsize('web/styles.json')//1024,'KB',{s:v['cm3'] for s,v in o['base'].items()})
