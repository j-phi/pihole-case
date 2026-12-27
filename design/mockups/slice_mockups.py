"""Filament and time of each mock-up style, sliced in Bambu Studio with the settings of make_project.py. Needs /tmp/lk/<style>.json. Writes only to /tmp/lk."""
import sys,os,json,base64,numpy as np; sys.dont_write_bytecode=True; sys.path.insert(0,os.getcwd())
import trimesh, plate_times as pt
from manifold3d import Manifold,Mesh
from concurrent.futures import ThreadPoolExecutor
S=('soft','aqueduct','bridge','brutalist'); os.makedirs('/tmp/lk/stl',exist_ok=True); os.makedirs('/tmp/lk/plates',exist_ok=True); pt.DIR='/tmp/lk/plates'
def M(q): return Manifold(Mesh(np.frombuffer(base64.b64decode(q['v']),'<f4').reshape(-1,3).copy(),np.frombuffer(base64.b64decode(q['f']),'<u4').reshape(-1,3).copy()))
def out(m,n): q=m.to_mesh(); trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False).export(f'/tmp/lk/stl/{n}.stl')
for s in S:
    d=json.load(open(f'/tmp/lk/{s}.json')); out(M(d['base'])+M(d['mid']).translate((0,0,-1e-4)),'base-'+s); out(M(d['gate']),'exit-'+s)
    if s=='soft': out(M(d['shell']).rotate((180,0,0)),'shell')      # printed with the top on the bed
L=lambda n: f"load('/tmp/lk/stl/{n}.stl',90)"
pt.P={**{f'base-{s}':f"plate('Base',obj('base',{L('base-'+s)},[(128,128)],**BRIM(5)),obj('exit',{L('exit-'+s)},[(56,128)]))" for s in S},'shell':f"plate('Shell',obj('shell',{L('shell')},[(128,128)]))"}
with ThreadPoolExecutor(5) as ex: print(dict(ex.map(pt.run,pt.P)))
