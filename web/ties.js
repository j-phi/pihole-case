// Cable ties on the page: a 2.5 mm strap round the cables where they cross a plane, plus its head. The same shapes as ties.py.
import * as THREE from 'three';
const TW=2.5, TT=1.1, A=4.6, B=4.6, H=3.2;   // strap width and thickness, size of the head (across the strap, along it, height)
function hull(p){ p.sort((a,b)=>a[0]-b[0]||a[1]-b[1]); const cross=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]);
  const half=q=>{const h=[];for(const x of q){while(h.length>1&&cross(h.at(-2),h.at(-1),x)<=0)h.pop();h.push(x)}h.pop();return h}; return [...half(p),...half([...p].reverse())] }
// circles [u,v,radius] -> convex outline. With a larger radius it is the same outline with an offset
const round=(c,add)=>hull(c.flatMap(([u,v,r])=>Array.from({length:40},(_,i)=>[u+(r+add)*Math.cos(i/40*2*Math.PI),v+(r+add)*Math.sin(i/40*2*Math.PI)])));
// point of a path (case coordinates) where the coordinate k has the value v
function cut(P,k,v){ for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i]; if((a[k]-v)*(b[k]-v)<=0&&a[k]!=b[k]&&a[0]<200){const t=(v-a[k])/(b[k]-a[k]);return a.map((x,j)=>x+(b[j]-x)*t)}} }
const box=(x,y,z,w,h,d)=>new THREE.BoxGeometry(w,h,d).translate(x+w/2,y+h/2,z+d/2);   // corner and size
// One tie from ties() in cables.js. J: the cables that are in place, {id, r, path: case coordinates}. Returns a list of geometries in three.js coordinates, or null
export function tieShapes(J,q){ const c=J.filter(c=>q.ids.includes(c.id)); if(!c.length)return null;
  const low=q.ax=='x', ax=low?0:2, uv=low?[1,2]:[0,1], circles=[];
  for(const k of c)for(const e of [-TW/2,0,TW/2]){const p=cut(k.path,ax,q.at+e); if(p)circles.push([p[uv[0]],p[uv[1]],k.r+.08])}
  if(!circles.length)return null;
  if(low&&q.bar!=null)for(const u of [-.95,.95])for(const v of [6.8,8.7])circles.push([q.bar+u,v,0]);      // the tie also goes round the top bar of a guide
  const inner=round(circles,0), outer=round(circles,TT), xs=outer.map(p=>p[0]), ys=outer.map(p=>p[1]), x0=Math.min(...xs), x1=Math.max(...xs), y0=Math.min(...ys), y1=Math.max(...ys);
  const s=new THREE.Shape(outer.map(p=>new THREE.Vector2(...p))); s.holes.push(new THREE.Path([...inner].reverse().map(p=>new THREE.Vector2(...p))));
  const g=[new THREE.ExtrudeGeometry(s,{depth:TW,bevelEnabled:false}).translate(0,0,-TW/2)];
  if(low){const h=q.bar??(x0+x1)/2; g.push(box(h-B/2,y1-.3,-A/2,B,H,A),box(h+B/2-.1,y1+.4,-TW/2,1.6,TT,TW))}
  else {const h=(y0+y1)/2; g.push(box(x0-H+.3,h-B/2,-A/2,H,B,A),box(x0-1.5,h+B/2-.1,-TW/2,TT,1.6,TW))}
  // drawing plane -> case coordinates -> three.js coordinates
  const M=new THREE.Matrix4().makeRotationX(-Math.PI/2).multiply(low?new THREE.Matrix4().set(0,0,1,q.at, 1,0,0,0, 0,1,0,0, 0,0,0,1):new THREE.Matrix4().makeTranslation(0,0,q.at));
  return g.map(o=>o.applyMatrix4(M)) }
