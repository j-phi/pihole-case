"""Runs check_cables.py on one variant of a new interior. Use: STYLE=bridge HEIGHT=low REAR=short LOCK=slide .venv/bin/python design/mockups/cables_mockup.py all|server"""
import sys,os,runpy; sys.path[:0]=[os.getcwd()]; sys.dont_write_bytecode=True
g=sys.argv[1]; import interior as L; os.environ['ROUTES']='-g'*bool(L.BY)
import numpy as np; from manifold3d import Manifold,Mesh; q=np.load(f'{L.OUT}/v/{L.NAME}.npz'); b=Manifold(Mesh(q['v'],q['f'])); L.case.chassis=lambda st: b      # the shape that interior.py saved
sys.argv=['check_cables.py',L.HEIGHT,g+'-'+L.REAR if L.BY else 'open',L.LK]; runpy.run_path('check_cables.py',run_name='__main__')
