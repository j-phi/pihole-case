"""Writes the shapes of the new interiors for the page and for the print files. Run check_interiors.py first: it checks every variant and saves the shapes in /tmp/lk/v. Then run design/mockups/corner_lock_test.py.
docs/shapes/<name>.js      one shape for the page, loaded when it is necessary: (window.SHAPES??={})['<name>']={...}
web/styles.json            the shapes that are inside the page: the default design (Aqueduct, 125 mm, slide lock, full cable bay) and all cable exits
build/interiors/<name>.stl for plate_times.py, in the print position. Not in git
Names: base-<style>-<tall|low>-<slide|screws>-<open|short|full>, cover-<tall|low>-<open|short|full> (slide lock, one cover for all styles),
exit-<round|hard>-<server|all>, exit-<style>-bundle. The full and the short cable bay use the same exit: move it by the difference in length."""
import glob,json,os,sys; import numpy as np,trimesh
from concurrent.futures import ProcessPoolExecutor
from manifold3d import Manifold,Mesh
from case import pk,tm,onbed
SRC=os.environ.get('OUT','/tmp/lk')+'/v'; STYLES=('soft','aqueduct','bridge','brutalist'); INSIDE=('base-aqueduct-tall-slide-full','cover-tall-full')
def one(f):
    n=os.path.basename(f)[:-4]; n='base-'+n if n.split('-')[0] in STYLES else n; q=np.load(f); m=Manifold(Mesh(q['v'],q['f'])); s=m.simplify(.005)
    p={'base':m,'cover':m.rotate((180,0,0)),'exit':m.rotate((0,-90,0))}[n.split('-')[0]].simplify(.02); t=tm(onbed(p)); assert t.is_watertight,n; t.export(f'build/interiors/{n}.stl')
    d=pk(s); d['cm3']=round(m.volume()/1000,1)
    if not n.startswith('exit'): open(f'docs/shapes/{n}.js','w').write(f"(window.SHAPES??={{}})['{n}']={json.dumps(d,separators=(',',':'))};\n")
    return n,d
if __name__=='__main__':
    os.makedirs('docs/shapes',exist_ok=True); os.makedirs('build/interiors',exist_ok=True)
    with ProcessPoolExecutor(6) as ex: D=dict(ex.map(one,sorted(glob.glob(SRC+'/*.npz'))))
    I={n:d for n,d in D.items() if n in INSIDE or n.startswith('exit')}
    for n,r in (('base',(0,0,0)),('cover',(180,0,0)),('exit',(0,90,0))):      # the corner lock test, turned back from the print position
        t=trimesh.load(f'print/test-print/corner-lock-test-{n}.stl'); I['test-corner-'+n]=pk(Manifold(Mesh(np.asarray(t.vertices,'<f4'),np.asarray(t.faces,'<u4'))).rotate(r).simplify(.01))
    json.dump(I,open('web/styles.json','w'),separators=(',',':'))
    # size of every shape, so that the page can show the weight before it loads the shape
    json.dump({n:d['cm3'] for n,d in sorted(D.items())},open('web/volumes.json','w'),indent=0)
    print(len(D),'shapes,',sum(os.path.getsize(f) for f in glob.glob('docs/shapes/*'))//2**20,'MB in docs/shapes')
