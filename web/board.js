// Raspberry Pi 4 Model B, local frame: x along 85 mm, y along 56 mm, z = height above component face. mm.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import COMP from './components.json';
const P2=Math.PI/2;
export function kit(){ // collects geometry per material and merges it
  const bag={}; const add=(m,g,mx)=>{ if(mx)g.applyMatrix4(mx); g=g.index?g.toNonIndexed():g; for(const k of Object.keys(g.attributes)) if(!['position','normal','uv'].includes(k)) g.deleteAttribute(k); (bag[m]??=[]).push(g); return g};
  const T=(x,y,z)=>new THREE.Matrix4().makeTranslation(x,y,z);
  const box=(m,x0,x1,y0,y1,z0,z1)=>add(m,new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0),T((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));
  const rr=(w,h,r)=>{const s=new THREE.Shape(),a=w/2,b=h/2;r=Math.min(r,a-1e-3,b-1e-3);s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.absarc(a-r,-b+r,r,-P2,0);s.lineTo(a,b-r);s.absarc(a-r,b-r,r,0,P2);s.lineTo(-a+r,b);s.absarc(-a+r,b-r,r,P2,Math.PI);s.lineTo(-a,-b+r);s.absarc(-a+r,-b+r,r,Math.PI,1.5*Math.PI);return s};
  const poly=p=>{const s=new THREE.Shape();p.forEach((q,i)=>i?s.lineTo(...q):s.moveTo(...q));s.closePath();return s};
  const ex=(shape,d,bv=0,seg=8)=>{const g=new THREE.ExtrudeGeometry(shape,{depth:d-2*bv,bevelEnabled:bv>0,bevelSize:bv,bevelThickness:bv,bevelOffset:-bv,bevelSegments:2,curveSegments:seg});g.translate(0,0,bv);return g};
  // rounded chip with bevel
  const chip=(m,x0,x1,y0,y1,z0,z1,r=.2,bv=.08)=>add(m,ex(rr(x1-x0,y1-y0,r),z1-z0,bv,4),T((x0+x1)/2,(y0+y1)/2,z0));
  // section (u,v) -> placed so that u->y, v->z, extruded along +x  /  u->x, v->z extruded along +y
  const alongX=(m,shape,x0,d,y,z,bv=0,seg=8)=>add(m,ex(shape,d,bv,seg),new THREE.Matrix4().set(0,0,1,x0, 1,0,0,y, 0,1,0,z, 0,0,0,1));
  const alongY=(m,shape,y0,d,x,z,bv=0,seg=8)=>add(m,ex(shape,d,bv,seg),new THREE.Matrix4().set(-1,0,0,x, 0,0,1,y0, 0,1,0,z, 0,0,0,1));
  const cyl=(m,r0,r1,h,mx,seg=20)=>add(m,new THREE.CylinderGeometry(r1,r0,h,seg),mx);
  return {bag,add,T,box,rr,poly,ex,chip,alongX,alongY,cyl};
}
export function finish(bag,mats,name){
  const g=new THREE.Group(); g.name=name;
  for(const [m,l] of Object.entries(bag)){ const o=new THREE.Mesh(mergeGeometries(l),mats[m]); if(!mats[m])throw Error('no material '+m); o.castShadow=o.receiveShadow=true; o.name=name+':'+m; g.add(o)} return g;
}
const hole=(s,h)=>{s.holes.push(h);return s};
// ---------- PCB artwork ----------
function rng(s){return()=>(s=Math.imul(s^s>>>15,1|s)+0x6D2B79F5|0,((s^s>>>14)>>>0)/4294967296)}
export function pcbTexture(back=false,S=44){
  const c=document.createElement('canvas'); c.width=85*S;c.height=56*S; const g=c.getContext('2d'); const r=rng(back?9:4);
  g.fillStyle='#0c4a30';g.fillRect(0,0,c.width,c.height); g.setTransform(S,0,0,-S,0,56*S);
  // copper pours
  g.fillStyle='#115a3b'; for(const q of [[0,0,85,3],[0,53,7,3],[58,43,9,13],[63,0,8,12],[16,1,6,20],[1,24,6,28],[24,7,20,5],[30,41,24,3]]) g.fillRect(...q);
  const tr=(p,w,col)=>{g.strokeStyle=col;g.lineWidth=w;g.lineJoin='round';g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.stroke()};
  const bus=(a,b,n,p,horiz,w=.13)=>{for(let i=0;i<n;i++){const o=(i-(n-1)/2)*p,A=horiz?[a[0],a[1]+o]:[a[0]+o,a[1]],B=horiz?[b[0],b[1]+o]:[b[0]+o,b[1]];const dx=B[0]-A[0],dy=B[1]-A[1],k=Math.min(Math.abs(dx),Math.abs(dy)),sx=Math.sign(dx),sy=Math.sign(dy);
    const f=horiz?[A[0]+sx*((Math.abs(dx)-k)/2+o*.4*sx*sy*-1),A[1]]:[A[0],A[1]+sy*((Math.abs(dy)-k)/2-o*.4*sx*sy)];const h=[f[0]+sx*k,f[1]+sy*k]; tr([A,f,h,B],w,i%5==2?'#1f7a52':'#1a6b48');
    if(i%2){g.fillStyle='#237d56';g.beginPath();g.arc(B[0],B[1],.24,0,7);g.fill();g.fillStyle='#0a3a26';g.beginPath();g.arc(B[0],B[1],.11,0,7);g.fill()}}};
  if(!back){
    bus([37,32.5],[39,32.5],26,.5,true); bus([26,40],[20,50],14,.42,false); bus([32,40],[36,50],16,.42,false); bus([44,40],[49,49.8],14,.4,false); bus([22,35],[17.5,43],10,.42,true); bus([22,29],[5.8,29],16,.55,true);
    bus([26,25],[26,6.8],10,.42,false); bus([31,25],[39.5,6.8],10,.42,false); bus([35,25],[45,12],14,.42,false); bus([50.6,33],[55.5,38],14,.36,true); bus([50.6,28],[55.5,24],16,.36,true);
    bus([61.5,38],[67,45],10,.45,true); bus([63.5,24],[70.5,27],14,.38,true); bus([63.5,21],[70.5,9],8,.5,true); bus([52,17],[56,20],8,.4,false); bus([12.5,12],[22,22],9,.5,true); bus([48,44],[60,46],6,.5,true); bus([20,24],[21,21],8,.4,false);
  } else { bus([20,30],[60,36],22,.5,true); bus([30,8],[34,50],20,.55,false); bus([60,30],[72,30],22,.6,true); bus([14,28],[28,34],14,.5,true); bus([40,14],[46,48],14,.5,false); bus([54,8],[50,46],12,.5,false)}
  for(let i=0;i<900;i++){const x=r()*85,y=r()*56;g.fillStyle='#1d6f4b';g.beginPath();g.arc(x,y,.23,0,7);g.fill();g.fillStyle='#08301f';g.beginPath();g.arc(x,y,.1,0,7);g.fill()}
  // mounting lands (mask-free laminate)
  for(const [x,y] of [[3.5,3.5],[61.5,3.5],[3.5,52.5],[61.5,52.5]]){g.fillStyle='#a79a3a';g.beginPath();g.arc(x,y,3.05,0,7);g.fill();g.fillStyle='#8c8433';g.beginPath();g.arc(x,y,1.65,0,7);g.fill()}
  const W='#e9efe8'; const tx=(s,x,y,h,rot=0,al='left')=>{g.save();g.translate(x,y);g.rotate(rot);g.scale(1,-1);g.fillStyle=W;g.font=`500 ${h*1.35}px "Avenir Next","DIN Alternate",Arial,sans-serif`;g.textAlign=al;g.fillText(back?s:s,0,0);g.restore()};
  const ol=(x,y,w,h,lw=.12)=>{g.strokeStyle=W;g.lineWidth=lw;g.strokeRect(x,y,w,h)};
  if(!back){
    ol(6.9,49.7,51.3,5.6);ol(58.9,43.7,5.2,5.3);ol(21.4,24.6,15.8,15.8);ol(38.7,24.6,12.3,15.8);ol(8,19.4,8,2.2);ol(20,46.6,4.2,2);
    tx('GPIO',20.4,47.1,1);tx('Raspberry Pi 4 Model B',29.4,47,1.15);tx('© Raspberry Pi 2018',28.8,44.3,.92);tx('FCC ID: 2ABCB-RPI4B',20.3,20.7,.95);tx('IC: 20953-RPI4B',21.1,16,.95);tx('Made in the UK',29.4,13.8,.95);
    tx('RUN',8.3,22.4,.9);tx('GLOBAL_EN',11.6,22.4,.8);tx('J2',16.3,20,.8);tx('PoE',58.4,45,.85,P2);tx('DISPLAY',8.1,25,.95,P2);tx('CAMERA',42.6,9.6,.95,P2);tx('POWER IN',17.2,.6,.95,P2);tx('HDMI0',21.4,.6,.95,P2);tx('HDMI1',35,.6,.95,P2);tx('A/V',49.7,.5,.9,P2);
    tx('ACT',1.3,13,.8,P2);tx('PWR',4,6.9,.8);tx('USB3',80,18,.8);tx('USB2',80,.6,.8);tx('ETHERNET',74,54.3,.8);tx('J14',63.6,49.3,.7);tx('J8',5.3,50.1,.7);
    for(const x of [9.5,12,14.5]){g.fillStyle='#c98a55';if(x>14)g.fillRect(x-.8,19.7,1.6,1.6);else{g.beginPath();g.arc(x,20.5,.85,0,7);g.fill()}g.fillStyle='#14100c';g.beginPath();g.arc(x,20.5,.5,0,7);g.fill()}
  } else { g.save(); g.translate(85,0);g.scale(-1,1); g.fillStyle='#e8ebe6';g.fillRect(60,12,8,8);g.fillStyle='#111';for(let i=0;i<12;i++)for(let j=0;j<12;j++)if(r()>.5)g.fillRect(61+i*.5,13+j*.5,.5,.5); g.restore() }
  g.setTransform(1,0,0,1,0,0);
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=8; return t;
}
export function boardMaterials(){
  const s=(c,r,m=0,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m,...o});
  return {
    pcbTop:new THREE.MeshPhysicalMaterial({map:pcbTexture(false),roughness:.42,clearcoat:.35,clearcoatRoughness:.3}), pcbBot:new THREE.MeshPhysicalMaterial({map:pcbTexture(true),roughness:.42,clearcoat:.35,clearcoatRoughness:.3}),
    pcbEdge:s('#7f8a3c',.8), nickel:s('#c9c5bb',.3,1), nickelIn:s('#77746d',.45,1), brushed:s('#c4c6c6',.42,1), lid:s('#c2bfb6',.36,1), gold:s('#dcae55',.28,1), solder:s('#c3c6c8',.38,1), tin:s('#d2d2cc',.35,1),
    black:s('#141517',.55), chip:s('#1b1c1f',.62), chipText:s('#5d6064',.7), cavity:s('#08090a',.9), usbBlue:s('#0f6fc4',.42), cream:s('#d8cfb2',.6), latch:s('#26262b',.6), kapton:new THREE.MeshPhysicalMaterial({color:'#d07a14',roughness:.25,clearcoat:.6,transparent:true,opacity:.93}),
    mlcc:s('#a58a68',.6), grayPart:s('#5d656d',.6), ledG:s('#48d06a',.35,0,{emissive:'#1fa648',emissiveIntensity:.7}), ledR:s('#e2574a',.35,0,{emissive:'#c02a20',emissiveIntensity:.8}), lensG:s('#77b987',.3), lensY:s('#d9b63c',.3),
    anod:s('#17181a',.42,.75), tape:s('#d9d9d4',.8), sd:s('#1a1b1e',.5), white:s('#e6e6e0',.6), alum:s('#9fa3a6',.35,1)
  };
}
export function makeBoard(mats,name){
  const k=kit(), {box,chip,alongX,alongY,cyl,T,rr,poly,add,ex}=k; const rot=(ax,a,m)=>new THREE.Matrix4()['makeRotation'+ax](a).premultiply(m);
  // PCB
  const o=new THREE.Shape(); {const s=rr(85,56,3); o.curves=s.curves;} [[3.5,3.5],[61.5,3.5],[3.5,52.5],[61.5,52.5]].forEach(([x,y])=>{const h=new THREE.Path();h.absarc(x-42.5,y-28,1.35,0,Math.PI*2,true);o.holes.push(h)});
  const cap=(z,flip,m)=>{const g=new THREE.ShapeGeometry(o,24);const p=g.attributes.position,u=g.attributes.uv,n=g.attributes.normal;for(let i=0;i<p.count;i++){u.setXY(i,(p.getX(i)+42.5)/85,(p.getY(i)+28)/56);if(flip)n.setZ(i,-1)}if(flip){const a=g.index.array;for(let i=0;i<a.length;i+=3){const t=a[i];a[i]=a[i+1];a[i+1]=t}}add(m,g,T(42.5,28,z))};
  cap(0,false,'pcbTop');cap(-1.4,true,'pcbBot');
  {const g=new THREE.ExtrudeGeometry(o,{depth:1.4,bevelEnabled:false,curveSegments:24});const n=g.attributes.normal,p=g.attributes.position,keep=[];for(let i=0;i<p.count;i+=3)if(Math.abs(n.getZ(i))<.5)keep.push(i);const q=new Float32Array(keep.length*9),m=new Float32Array(keep.length*9);keep.forEach((i,j)=>{for(let a=0;a<9;a++){q[j*9+a]=p.array[i*3+a];m[j*9+a]=n.array[i*3+a]}});const e=new THREE.BufferGeometry();e.setAttribute('position',new THREE.BufferAttribute(q,3));e.setAttribute('normal',new THREE.BufferAttribute(m,3));e.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(keep.length*6),2));add('pcbEdge',e,T(42.5,28,-1.4))}
  // ---- USB-A double stacks
  const usb=(yc,blue)=>{ const w=13.2,H=16; const s=poly([[-w/2,0],[w/2,0],[w/2,H],[-w/2,H]]); const oh=[4.15,11.85],ow=12.5,ot=5.3;
    oh.forEach(z=>{const h=new THREE.Path();h.moveTo(-ow/2,z-ot/2);h.lineTo(-ow/2,z+ot/2);h.lineTo(ow/2,z+ot/2);h.lineTo(ow/2,z-ot/2);h.closePath();s.holes.push(h)});
    alongX('nickel',s,70.5,17.2,yc,0);
    // rolled lip at the mouth
    const lip=poly([[-w/2-.45,-.05],[w/2+.45,-.05],[w/2+.45,H+.4],[-w/2-.45,H+.4]]); const hh=new THREE.Path();hh.moveTo(-w/2+.3,.5);hh.lineTo(-w/2+.3,H-.3);hh.lineTo(w/2-.3,H-.3);hh.lineTo(w/2-.3,.5);hh.closePath();lip.holes.push(hh);alongX('nickel',lip,87.55,.45,yc,0,.1);
    oh.forEach(z=>{ box('cavity',70.9,78.4,yc-ow/2,yc+ow/2,z-ot/2,z+ot/2); // back of the opening
      const m=blue?'usbBlue':'black'; box(m,77.5,87.1,yc-5.55,yc+5.55,z+.35,z+2.2); box(m,78.3,79.2,yc-ow/2,yc+ow/2,z-ot/2,z+ot/2);
      for(let i=0;i<4;i++){const y=yc+(i-1.5)*2.33;box('gold',79.2,86.6,y-.5,y+.5,z+.2,z+.36)} if(blue)for(let i=0;i<5;i++){const y=yc+(i-2)*2;box('gold',84.4,86.9,y-.28,y+.28,z+.12,z+.3)}
      for(const y of [-3.2,3.2]) box('nickelIn',80,86.5,yc+y-.9,yc+y+.9,z-ot/2,z-ot/2+.35); });
    // spring cut-outs in the shell: top and both sides
    const v=(m,x0,x1,a,b,mk)=>{const s=poly([[x0,a-.35],[x1-1.4,a-.7],[x1,a-1.3],[x1,b+1.3],[x1-1.4,b+.7],[x0,b+.35]]);add(m,new THREE.ShapeGeometry(s),mk)};
    for(const y of [-3.4,3.4]){ v('cavity',81.2,86.9,y-.1,y+.1,T(0,yc,H+.02)); v('nickel',82,85.6,y-.0,y+.0,T(0,yc,H+.06)); }
    for(const [sg] of [[1],[-1]]) oh.forEach(z=>{const mk=new THREE.Matrix4().set(1,0,0,0, 0,0,sg,yc+sg*(w/2+.02), 0,sg<0?1:-1,0,z, 0,0,0,1);v('cavity',81.2,86.9,-.1,.1,mk);v('nickel',82,85.6,0,0,mk.clone().setPosition(0,yc+sg*(w/2+.06),z))});
    for(const x of [73.2,77.6]) for(const sg of [-1,1]) cyl('solder',1.05,.5,.9,rot('X',P2,T(x,yc+sg*(w/2+.6),.35)),14);
  }; usb(9,false); usb(27,true);
  // ---- RJ45
  { const w=15.5,H=13.5,yc=45.73; const s=poly([[-w/2,0],[w/2,0],[w/2,H],[-w/2,H]]); const h=new THREE.Path([[-5.95,4.3],[-5.95,11.9],[5.95,11.9],[5.95,4.3],[3.1,4.3],[3.1,2.7],[1.65,2.7],[1.65,1.4],[-1.65,1.4],[-1.65,2.7],[-3.1,2.7],[-3.1,4.3]].map(p=>new THREE.Vector2(...p)));
    const g=poly([[-w/2+.2,.05],[w/2-.2,.05],[w/2-.2,H-.2],[-w/2+.2,H-.2]]);g.holes.push(h);alongX('black',g,74,13.62,yc,0); 
    const f=poly([[-w/2,0],[w/2,0],[w/2,H],[-w/2,H]]);f.holes.push(new THREE.Path([[-6.9,.7],[-6.9,12.5],[6.9,12.5],[6.9,.7]].map(p=>new THREE.Vector2(...p))));alongX('brushed',f,87.6,.4,yc,0,.08);
    box('brushed',66.7,87.7,yc-w/2,yc-w/2+.3,0,H);box('brushed',66.7,87.7,yc+w/2-.3,yc+w/2,0,H);box('brushed',66.7,87.7,yc-w/2,yc+w/2,H-.3,H);box('brushed',66.7,67,yc-w/2,yc+w/2,0,H);
    box('cavity',73.8,74.4,yc-6,yc+6,1.4,12);
    for(let i=0;i<8;i++){const y=yc+(i-3.5)*1.02;const c=new THREE.BoxGeometry(9.6,.42,.2);add('gold',c,rot('Y',.38,T(80.6,y,9.6)))}
    box('lensG',86.9,87.75,yc+3.5,yc+6.4,1.2,3.4);box('lensY',86.9,87.75,yc-6.4,yc-3.5,1.2,3.4);
    for(const sg of [-1,1])box('nickelIn',78,86,yc+sg*(w/2+.02)-.05,yc+sg*(w/2+.02)+.05,5,8.2);}
  // ---- USB-C
  { const s=hole(rr(8.94,3.2,1.58),rr(8.3,2.56,1.27)); alongY('nickel',s,-1.2,7.4,11.2,1.62,0,14); alongY('cavity',rr(8.3,2.56,1.27),4.4,.5,11.2,1.62); alongY('black',rr(6.7,.72,.2),-.6,5.2,11.2,1.62);
    for(let i=0;i<12;i++)for(const sg of [-1,1])box('gold',11.2+(i-5.5)*.5-.13,11.2+(i-5.5)*.5+.13,-.3,2.6,1.62+sg*.36-.04,1.62+sg*.36+.04);
    for(const x of [6.6,15.8])for(const y of [1,5])cyl('solder',.8,.4,.7,rot('X',P2,T(x,y,.3)),12); box('cavity',8.9,10.3,4.6,5.6,3.2,3.24);box('cavity',12.1,13.5,4.6,5.6,3.2,3.24);
    for(let i=0;i<12;i++)box('solder',11.2+(i-5.5)*.5-.12,11.2+(i-5.5)*.5+.12,6.2,7.3,0,.2); }
  // ---- micro-HDMI x2
  for(const x of [26,39.5]){ const D=(w,h,c)=>poly([[-w/2+c,-h/2],[w/2-c,-h/2],[w/2,-h/2+c],[w/2,h/2],[-w/2,h/2],[-w/2,-h/2+c]]); const H=new THREE.Path(D(6.25,2.65,.75).getPoints());
    const s=D(6.8,3.2,.9);s.holes.push(H);alongY('nickel',s,-1.2,7.7,x,1.62); const l=D(7.3,3.5,.9);l.holes.push(new THREE.Path(D(6.5,2.9,.8).getPoints()));alongY('nickel',l,-1.4,.3,x,1.64);
    alongY('cavity',D(6.25,2.65,.75),3.6,.4,x,1.62);alongY('black',rr(4.9,.7,.15),-.7,4.5,x,1.75);for(let i=0;i<9;i++)box('gold',x+(i-4)*.5-.12,x+(i-4)*.5+.12,-.4,2,1.33,1.4);
    box('kapton',x-3.1,x+3.1,-.7,3.6,3.22,3.3); for(const d of [-1.2,1.2])box('nickelIn',x+d-.35,x+d+.35,.3,3,3.3,3.36); for(const d of [-1.2,1.2])box('cavity',x+d-.7,x+d+.7,4.3,5.2,3.22,3.27);
    for(const sg of [-1,1])for(const y of [.6,4.8])cyl('solder',.65,.35,.7,rot('X',P2,T(x+sg*3.7,y,.3)),12); for(let i=0;i<10;i++)box('solder',x+(i-4.5)*.4-.1,x+(i-4.5)*.4+.1,6.4,7.4,0,.18); }
  // ---- A/V jack
  { const c=new THREE.Shape();c.absarc(0,0,3,0,Math.PI*2);const h=new THREE.Path();h.absarc(0,0,1.82,0,Math.PI*2,true);c.holes.push(h);alongY('black',c,-2.5,3,54,3,.12,28);
    const r=new THREE.Shape();r.absarc(0,0,2.05,0,Math.PI*2);const h2=new THREE.Path();h2.absarc(0,0,1.8,0,Math.PI*2,true);r.holes.push(h2);alongY('nickel',r,-2.56,1.2,54,3,0,28);
    const d=new THREE.Shape();d.absarc(0,0,1.9,0,7);alongY('cavity',d,.4,.2,54,3); chip('black',50.6,57.4,0.4,12.4,0,5.7,.3,.15);
    box('nickel',51.6,56.4,.6,6.2,5.7,5.95);box('nickel',52.9,55.1,6.2,9.6,5.7,5.9);box('nickel',50.45,50.62,1,5,1,5.8);box('nickel',57.38,57.55,1,5,1,5.8);box('nickel',51,52.2,9.4,12,5.7,5.86);box('nickel',55.8,57,9.4,12,5.7,5.86)}
  // ---- FFC connectors: display and camera
  const ffc=(x0,y0,flip)=>{ const L=22.4; const X=(a,b)=>flip?[x0+4-b,x0+4-a]:[x0+a,x0+b]; box('cream',...X(1.5,3.9),y0+.8,y0+L-.8,0,5); box('latch',...X(0,1.7),y0,y0+L,1.2,5.5); box('latch',...X(0,2.6),y0,y0+1.7,.4,5.5);box('latch',...X(0,2.6),y0+L-1.7,y0+L,.4,5.5);
    for(let i=0;i<15;i++){const y=y0+L/2+(i-7)*1;box('tin',...X(3.9,5.1),y-.2,y+.2,0,.3);box('tin',...X(2.2,3.9),y-.17,y+.17,5,5.06)} }; ffc(1.6,16.8,false); ffc(45,.3,true);
  // ---- headers
  const hdr=(x,y)=>{chip('black',x-1.24,x+1.24,y-1.24,y+1.24,0,2.54,.62,.1);box('gold',x-.32,x+.32,y-.32,y+.32,2.4,8.35);add('gold',new THREE.ConeGeometry(.44,.35,4,1),rot('X',P2,T(x,y,8.5)).multiply(new THREE.Matrix4().makeRotationY(Math.PI/4)));cyl('solder',.75,.25,1.1,rot('X',-P2,T(x,y,-1.9)),10)};
  for(let i=0;i<20;i++){const x=8.37+i*2.54;hdr(x,51.23);hdr(x,53.77)} for(const a of [-1.27,1.27])for(const b of [-1.27,1.27])hdr(61.5+a,46.36+b);
  // ---- processor, RAM, controllers, Wi-Fi can
  box('chip',21.8,36.8,25,40,0,.7); chip('lid',22.1,36.5,25.3,39.7,.7,1.9,1.2,.25); chip('lid',23.6,35,26.8,38.2,1.8,2.4,1,.2);
  chip('chip',39.2,50.5,25.1,39.9,.15,1.15,.15,.05); chip('chip',55.6,61.4,35.1,40.9,.1,.95,.1); chip('chip',55.6,63.4,20.1,27.9,.1,1,.1);
  for(const [cx,cy,h,n] of [[58.5,38,2.9,10],[59.5,24,3.9,17]])for(let i=0;i<n;i++){const o=(i-(n-1)/2)*(h*1.8/(n-1));for(const s of [-1,1]){box('tin',cx+s*(h+.25)-.3,cx+s*(h+.25)+.3,cy+o-.1,cy+o+.1,0,.2);box('tin',cx+o-.1,cx+o+.1,cy+s*(h+.25)-.3,cy+s*(h+.25)+.3,0,.2)}}
  chip('brushed',6.7,17.3,36.2,49,0,1.7,.4,.12); chip('chip',7.5,12.3,9.8,14.6,.1,.95,.1); chip('grayPart',12.9,16.9,14.1,18.1,0,2.4,.9,.2);
  // heat sinks (Seeed 110991328 footprints, 8 mm reserve)
  const sink=(cx,cy,w,d,b)=>{ box('tape',cx-w/2+.2,cx+w/2-.2,cy-d/2+.2,cy+d/2-.2,b,b+.25); box('anod',cx-w/2,cx+w/2,cy-d/2,cy+d/2,b+.25,b+1.7); const n=Math.max(4,Math.round(w/2.1)); for(let i=0;i<n;i++){const x=cx-w/2+.4+(w-.8)*i/(n-1);const s=poly([[-.42,0],[.42,0],[.3,8-b-1.6],[-.3,8-b-1.6]]);add('anod',ex(s,d,0),new THREE.Matrix4().set(1,0,0,x, 0,0,-1,cy+d/2, 0,1,0,b+1.6, 0,0,0,1))} };
  sink(29.25,32.5,14,14,2.4); sink(44.75,32.5,10,14,1.15); sink(58.5,38,9,9,.95); sink(59.5,24,9,9,1);
  // ---- small parts at the positions drawn on the official mechanical drawing
  const no=[[66.5,37,89,57],[70,1,89,17],[70,19,89,35],[6.6,-2,15.8,6.5],[22,-2,30,7.4],[35.7,-2,43.3,7.4],[50,-3,58,12.6],[1.4,16.5,6.8,39.5],[44,0,49.2,23],[6.6,49.5,58.2,56],[58.9,43.7,64.1,49.1],[21.6,24.8,37,40.2],[39,24.8,50.7,40.2],[55,34.6,62,41.4],[55,19.6,64,28.4],[6.5,36,17.6,49.2],[7,9.4,12.8,15],[12.8,14,17,18.2],[0,49,7,56],[0,0,7,7],[58,0,65,7],[58,49,65,56],[8,19.3,16,21.7]];
  const used=[]; for(const [x0,y0,x1,y1] of COMP){ const w=x1-x0,h=y1-y0,cx=(x0+x1)/2,cy=(y0+y1)/2,S=Math.max(w,h),s=Math.min(w,h); if(S>7.5||s<.45||S/s>3.2||no.some(n=>cx>n[0]&&cx<n[2]&&cy>n[1]&&cy<n[3])||(Math.abs(s-1.2)<.16&&S>3.8)) continue; if(used.some(u=>Math.abs(u[0]-cx)<.7&&Math.abs(u[1]-cy)<.7)) continue; used.push([cx,cy]);
    if(x0<1.6&&y0>7&&y0<9){box('ledR',x0,x1,y0+.2,y1-.2,0,.7);continue} if(x0<1.6&&y0>10&&y0<13){box('ledG',x0,x1,y0+.2,y1-.2,0,.7);continue}
    if(S<2.2){const cap=(S>1.3);const z=cap?Math.min(1.25,s*.9):.4;const hz=w>h,e=S*.22;box(cap?'mlcc':'black',x0+(hz?e:.03),x1-(hz?e:.03),y0+(hz?.03:e),y1-(hz?.03:e),.02,z);if(hz){box('tin',x0,x0+e,y0,y1,0,z+.03);box('tin',x1-e,x1,y0,y1,0,z+.03)}else{box('tin',x0,x1,y0,y0+e,0,z+.03);box('tin',x0,x1,y1-e,y1,0,z+.03)}}
    else if(cx>59&&cx<64&&cy>15.5&&cy<19){chip('lid',x0,x1,y0,y1,0,.8,.3)} else {chip(S>4?'black':'chip',x0+.25,x1-.25,y0+.15,y1-.15,.05,S>4?2.1:1,.15);const hz=w>h;if(hz){box('tin',x0,x0+.5,cy-.8,cy+.8,0,.35);box('tin',x1-.5,x1,cy-.8,cy+.8,0,.35)}else{box('tin',cx-.6,cx+.6,y0,y0+.5,0,.35);box('tin',cx-.6,cx+.6,y1-.5,y1,0,.35)}} }
  // ---- underside: card slot, card, solder tails
  chip('brushed',1.6,15.4,21.8,34.6,-3,-1.4,.3,.08); chip('sd',-2.4,12,22.8,33.8,-2.75,-1.95,.6,.08); box('gold',-2.3,-1.9,23.5,33,-2.8,-2.74);
  const tail=(x,y,r=.7)=>cyl('solder',r,.25,1.5,rot('X',-P2,T(x,y,-2.1)),10);
  for(const yc of [9,27]){for(const x of [73.2,77.6])for(const s of [-1,1])tail(x,yc+s*6.6,1.1);for(let i=0;i<4;i++)for(const x of [71.5,74])tail(x,yc+(i-1.5)*2.4,.6)} for(let i=0;i<8;i++)tail(70+(i%2)*2.5,45.7+(i-3.5)*1.27,.55); for(const s of [-1,1])tail(78,45.7+s*7.7,1.1);
  chip('chip',30,35,18,23,-2.3,-1.4,.1); for(let i=0;i<26;i++){const x=24+(i%9)*2.1,y=27+Math.floor(i/9)*3.2;box('mlcc',x,x+1,y,y+.55,-1.9,-1.4)}
  return finish(k.bag,mats,name);
}
