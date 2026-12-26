import * as THREE from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {unzlibSync} from 'three/examples/jsm/libs/fflate.module.js';
import {routes,leads,YP,ZB,ZLOW,BTN,XBAY} from './cables.js';
import {boardMaterials,makeBoard,kit,finish} from './board.js';
import GEOM from './geom.json';
import TIMES from './times.json';
import {makeBed,plateItems,plateKey,plateFile,plateURL,openURL,partsList,hm} from './bed.js';
import {LEVELS,heatCSS,barCSS,uHeat,uT,uFlow,setLevel,PRINT_FN,PRINT_MIX,printU,heatBoard,boardAt,partAt,airFlow} from './heat.js';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const v3=([x,y,z])=>new THREE.Vector3(x,z,-y), clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const smooth=x=>{x=clamp(x);return x*x*x*(x*(6*x-15)+10)}, sub=(e,a,b)=>smooth((e-a)/(b-a));
import {SETS,getSet,REF} from './sets.js';
const TOUCH=matchMedia('(pointer: coarse)').matches, REDUCED=matchMedia('(prefers-reduced-motion: reduce)').matches;
// ---------------- renderer, light ----------------
const stage=$('#stage'), BG='#d6d6d1';
const R=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'}); stage.prepend(R.domElement);
R.toneMapping=THREE.ACESFilmicToneMapping; R.toneMappingExposure=1.02; R.shadowMap.type=THREE.PCFShadowMap;
const scene=new THREE.Scene(); scene.background=new THREE.Color(BG);
const envTex=(()=>{ // studio: soft overhead panel, two side strips
  const W=512,H=256,d=new Float32Array(W*H*4); for(let j=0;j<H;j++)for(let i=0;i<W;i++){const v=j/H,u=i/W; const up=v; let L=.28+.5*smooth((up-.25)/.6); // j=0 is the bottom
    const pan=(u0,u1,v0,v1,k)=>{const e=.02;L+=k*smooth((u-u0)/e)*smooth((u1-u)/e)*smooth((v-v0)/e)*smooth((v1-v)/e)};
    pan(.05,.95,.86,1.1,3.2);pan(.1,.24,.5,.8,5);pan(.56,.66,.45,.82,3.2);pan(.8,.9,.55,.74,2.2); const o=(j*W+i)*4;d[o]=L*1.01;d[o+1]=L;d[o+2]=L*.985;d[o+3]=1}
  const t=new THREE.DataTexture(d,W,H,THREE.RGBAFormat,THREE.FloatType);t.mapping=THREE.EquirectangularReflectionMapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.wrapS=THREE.RepeatWrapping;t.needsUpdate=true;return t})();
const pmrem=new THREE.PMREMGenerator(R).fromEquirectangular(envTex).texture; scene.environment=pmrem; scene.environmentIntensity=.5;
const key=new THREE.DirectionalLight('#fff6ea',3.1); key.position.set(-190,330,250); key.target.position.set(40,60,-36); scene.add(key,key.target); key.castShadow=true;
Object.assign(key.shadow.camera,{left:-260,right:260,top:260,bottom:-260,near:50,far:900}); key.shadow.bias=-.0003; key.shadow.normalBias=.35;
const floor=new THREE.Mesh(new THREE.PlaneGeometry(3000,3000),new THREE.ShadowMaterial({opacity:.3})); floor.rotation.x=-Math.PI/2; floor.position.y=-.05; floor.receiveShadow=true; scene.add(floor);
const dome=new THREE.DirectionalLight('#eef2f6',0); dome.target.position.set(40,50,-36); dome.castShadow=true; dome.visible=false; Object.assign(dome.shadow.camera,{left:-230,right:230,top:230,bottom:-230,near:50,far:900}); dome.shadow.mapSize.set(2048,2048); dome.shadow.bias=-.0004; dome.shadow.normalBias=.45; scene.add(dome,dome.target);
const cam=new THREE.PerspectiveCamera(27,1,6,9000); const ctl=new OrbitControls(cam,R.domElement); ctl.enableDamping=true; ctl.dampingFactor=.09; ctl.minDistance=60; ctl.maxDistance=1300; ctl.maxPolarAngle=1.72;
// ---------------- filaments ----------------
const FIL={
  pctg:{name:'PCTG',rho:1.23,soft:'64–76 °C',warm:true,p:{roughness:.36,clearcoat:.18,clearcoatRoughness:.35}},
  pctgT:{name:'PCTG translucent',rho:1.23,soft:'64–76 °C',warm:true,p:{roughness:.22,clearcoat:.4,clearcoatRoughness:.2,opacity:.52}},
  plaM:{name:'PLA matte',rho:1.32,soft:'about 57 °C',p:{roughness:.93}},
  pla:{name:'PLA',rho:1.24,soft:'about 57 °C',p:{roughness:.5}},
  silk:{name:'PLA silk',rho:1.24,soft:'about 57 °C',p:{roughness:.27,metalness:.42}},
  wood:{name:'PLA wood',rho:1.2,soft:'about 57 °C',wood:1,p:{roughness:.88}}};
const PARTS={shell:{n:'Shell',k:/^shell/,ax:[0,1,0]},base:{n:'Base',k:/^(base|gate)/,ax:[0,1,0]},sled:{n:'Sleds',k:/^sled/,ax:[0,0,1]},cap:{n:'Board caps',k:/^cap/,ax:[0,0,1]},accent:{n:'Button',k:/^accent/,ax:[1,0,0]}};
const COL=[['Off-white','#e9e6dc'],['Light gray','#c9c6bc'],['Mid gray','#85878a'],['Graphite','#3a3d41'],['Black','#19191b'],['Sand','#cdb893'],['Walnut','#7a4e30'],['Olive','#6b7350'],['Green','#4f7a52'],['Blue','#2f5c8f'],['Signal orange','#ef5a24'],['Red','#b8352c'],['Mustard','#d6a02a'],['Clear','#dfe7ea']];
const PRE={'Original':{shell:['pctg','#e9e6dc'],base:['pctg','#c9c6bc'],sled:['pctg','#d8d5cb'],cap:['pctg','#4f7a52'],accent:['pctg','#4f7a52']},
 'Graphite':{shell:['pctg','#3a3d41'],base:['pctg','#19191b'],sled:['pctg','#85878a'],cap:['pctg','#ef5a24'],accent:['pctg','#ef5a24']},
 'Two-tone gray':{shell:['pctg','#c9c6bc'],base:['pctg','#3a3d41'],sled:['pctg','#3a3d41'],cap:['pctg','#d6a02a'],accent:['pctg','#d6a02a']},
 'Smoke':{shell:['pctgT','#4b5256'],base:['pctg','#19191b'],sled:['pctg','#e9e6dc'],cap:['pctg','#b8352c'],accent:['pctg','#b8352c']},
 'Olive':{shell:['pctg','#6b7350'],base:['pctg','#3a3d41'],sled:['pctg','#cdb893'],cap:['pctg','#e9e6dc'],accent:['pctg','#e9e6dc']},
 'Dark Forest':{shell:['pctg','#19191b'],base:['pctg','#19191b'],sled:['pctg','#6b7350'],cap:['pctg','#ef5a24'],accent:['pctg','#6b7350']},
 'Clear':{shell:['pctgT','#dfe7ea'],base:['pctg','#e9e6dc'],sled:['pctg','#e9e6dc'],cap:['pctg','#2f5c8f'],accent:['pctg','#2f5c8f']}};
const uLayer={value:1};
function printMat(ax){ const m=new THREE.MeshPhysicalMaterial(); m.userData.u={uAx:{value:new THREE.Vector3(...ax)},uLayer,uWood:{value:0},uGhost:{value:0},uText:{value:0},uHi:{value:0},uHiC:{value:new THREE.Color('#fff')},...printU()};
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,m.userData.u);
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec3 uAx;varying vec3 vObj;varying vec3 vAxV;').replace('#include <begin_vertex>','#include <begin_vertex>\nvObj=position;vAxV=normalize(normalMatrix*uAx);');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
uniform vec3 uAx,uHiC;uniform float uLayer,uWood,uGhost,uText,uHi;varying vec3 vObj;varying vec3 vAxV;${PRINT_FN}
float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}`)
    .replace('#include <color_fragment>',`#include <color_fragment>
{float along=dot(vObj,uAx);vec3 o=vObj-uAx*along;float w=n2(vec2(along*2.6,(o.x+o.y+o.z)*.09))*.6+n2(vec2(along*7.,(o.x-o.z)*.3))*.4;diffuseColor.rgb*=mix(1.,.62+.62*w,uWood);
float L=n2(vec2(along/.2,3.));float fw0=fwidth(along/.2);diffuseColor.rgb*=1.+(L-.5)*.035*uLayer*(1.-smoothstep(.4,1.2,fw0));
if(uText>.5&&abs(dot(normalize(vNormal),normalize(vAxV)))>.95&&(abs(vObj.y-2.5)<.03||abs(vObj.y-.4)<.03))diffuseColor.rgb=dot(diffuseColor.rgb,vec3(.33))<.08?diffuseColor.rgb+.07:diffuseColor.rgb*.5;}`)
    .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
{float p=dot(vObj,uAx)/.2;float f=uLayer*(1.-smoothstep(.12,.34,fwidth(p)));vec3 a=normalize(vAxV);normal=normalize(normal+a*sin(6.2832*p)*.3*f*(1.-abs(dot(normal,a))));}`)
    .replace('#include <opaque_fragment>',`{float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.2);diffuseColor.a*=mix(1.,.075+.34*fr+.1*uHeat+.1*uHi,uGhost);${PRINT_MIX}outgoingLight+=uHiC*uHi*(.008+.13*fr);}\ngl_FragColor=vec4(outgoingLight,diffuseColor.a);`)};
  m.customProgramCacheKey=()=>'print'; return m}
const PM={}; for(const k in PARTS)PM[k]=printMat(PARTS[k].ax); PM.base.userData.u.uText.value=1; /* tint the recessed text, so that it stays readable on each color */
const steel=new THREE.MeshStandardMaterial({color:'#b9bcc0',metalness:1,roughness:.3});
// right-hand 60 degree thread along +z, from z0 to z1, crest radius R, pitch p
function thread(R0,R,p,z0,z1,seg=30){ const rows=Math.ceil((z1-z0)/p*9),P=[],N=[],U=[],I=[]; const rad=(a,z)=>{const f=((z/p-a/6.28318)%1+1)%1, t=Math.min(1,Math.max(0,(1-Math.abs(2*f-1))*1.25-.1)), e=Math.min(1,(z-z0)/(p*1.2)+.15,(z1-z)/(p*.8)+.1); return R0+(R-R0)*t*e-(1-Math.min(1,(z-z0)/(p*1.2)+.4))*.3};
  for(let i=0;i<=rows;i++)for(let j=0;j<=seg;j++){const z=z0+(z1-z0)*i/rows,a=j/seg*6.28318,r=rad(a,z),h=.012,ra=(rad(a+h,z)-rad(a-h,z))/(2*h)/r,rz=(rad(a,z+h)-rad(a,z-h))/(2*h),c=Math.cos(a),s=Math.sin(a),l=Math.hypot(1,ra,rz);P.push(c*r,s*r,z);N.push((c+s*ra)/l,(s-c*ra)/l,-rz/l);U.push(0,0);if(i<rows&&j<seg){const q=i*(seg+1)+j,w=q+seg+1;I.push(q,q+1,w,q+1,w+1,w)}}
  const c0=P.length/3; for(const [z,n] of [[z0,-1]]){P.push(0,0,z);N.push(0,0,n);U.push(0,0);for(let j=0;j<=seg;j++){const a=j/seg*6.28318,r=rad(a,z);P.push(Math.cos(a)*r,Math.sin(a)*r,z);N.push(0,0,n);U.push(0,0);if(j<seg)I.push(c0,c0+j+2,c0+j+1)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);return g }
// ---------------- case parts ----------------
const dec=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer; const root=new THREE.Group(); root.position.set(-37,0,36); scene.add(root);
const M={}, G={}; const grp=n=>{const g=new THREE.Group();g.name=n;root.add(g);return G[n]=g}; ['shell','cap','switch','base','gate','sled1','sled2','pi1','pi2','fix1','fix2'].forEach(grp);
const AIR=airFlow(); root.add(AIR);
const SCR=[]; const load=o=>{ // see pk() in case.py
  const n=o.n,t=o.t,u=unzlibSync(new Uint8Array(dec(o.z))).slice().buffer,a=new Uint16Array(u,0,n*3),b=new Int32Array(u,Math.ceil(n*6/4)*4,t*3),P=new Float32Array(n*3),I=new Uint32Array(t*3);
  for(let k=0;k<3;k++)for(let i=0,c=0;i<n;i++){c=(c+a[k*n+i])&65535;P[i*3+k]=o.o[k]+c*o.s[k]} for(let i=0,c=0;i<t;i++)for(let k=0;k<3;k++)I[i*3+k]=c+=b[k*t+i];
  let g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(P,3)); g.setIndex(new THREE.BufferAttribute(I,1)); g=toCreasedNormals(g,.55);
  g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(g.attributes.position.count*2),2)); return g };
// shell and base: one pair for each height, shell lock and rear. Unpacked when first shown
const HULL={}, hullKey=(tall,lock,bay)=>`${tall?'tall':'low'}-${lock}${bay?'-'+bay:''}`, hull=(k,n)=>{ let g=HULL[k+n]; if(!g){g=HULL[k+n]=load(GEOM.hull[k][n]);g.userData={b:g.attributes.position.array.slice(),s:'0,0'}} return g };
for(const n of ['shell','base']){const m=M[n]=new THREE.Mesh(new THREE.BufferGeometry(),PM[n]);m.name=n;m.castShadow=m.receiveShadow=true;m.frustumCulled=false;G[n].add(m)}
const GATE={}; for(const k in GEOM.gate){const m=GATE[k]=new THREE.Mesh(load(GEOM.gate[k]),PM.base);m.name='gate-'+k;m.castShadow=m.receiveShadow=true;G.gate.add(m)}
const shankG=thread(1.02,1.24,.45,-8,0);
const MT=['screws','rivets','snap'], RIV=[], CAPS=[], ARMS=[], MTO={screws:[],rivets:[],snap:[]}; const nylon=new THREE.MeshStandardMaterial({color:'#1b1c1f',roughness:.45});
for(const [n,o,mt] of [...Object.entries(GEOM.parts),...MT.flatMap(t=>Object.entries(GEOM.mount[t]).map(([n,o])=>[n,o,t]))]){ const g=load(o);
  if(/^screw/.test(n)){ // head from the CAD model, modeled M2.5 x 0.45 thread; +z of the inner group points out of the head
    g.computeBoundingBox(); const b=g.boundingBox,d=/case-[24]$/.test(n)?-1:1,c=b.getCenter(new THREE.Vector3()),z0=d>0?b.max.z-1.7:b.min.z+1.7,p=g.attributes.position.array,q=g.attributes.normal.array,P=[],N=[];
    for(let i=0;i<p.length;i+=9)if([2,5,8].every(k=>d*(p[i+k]-z0)>-.01))for(let k=0;k<9;k+=3){P.push(d*(p[i+k]-c.x),p[i+k+1]-c.y,d*(p[i+k+2]-z0));N.push(d*q[i+k],q[i+k+1],d*q[i+k+2])}
    const h=new THREE.BufferGeometry();h.setAttribute('position',new THREE.Float32BufferAttribute(P,3));h.setAttribute('normal',new THREE.Float32BufferAttribute(N,3)); const out=new THREE.Group(),spin=new THREE.Group(); for(const q of [h,shankG]){const m=new THREE.Mesh(q,steel);m.castShadow=m.receiveShadow=true;spin.add(m)} out.add(spin); out.position.set(c.x,c.y,z0); if(d<0)out.rotation.y=Math.PI;
    const cs=/case/.test(n); (cs?root:G['fix'+n[6]]).add(out); SCR.push({out,spin,cs,y:c.y,x:c.x,bay:/case-[34]/.test(n)}); if(mt)MTO[mt].push(out); continue }
  const p=Object.keys(PARTS).find(k=>PARTS[k].k.test(n)); const m=new THREE.Mesh(g,p?PM[p]:mt?nylon:steel); m.name=n; m.castShadow=m.receiveShadow=true; M[mt?mt+':'+n:n]=m; const i=/-?(\d)\d?$/.exec(n)?.[1]; if(mt)MTO[mt].push(m); if(/^rivet/.test(n))RIV.push({m,pin:/pin/.test(n)}); if(/^cap/.test(n))CAPS.push(m);
  if(mt=='snap'&&/^sled/.test(n)){ // the two spring arms bend outward while the cap passes: list their vertices with a cantilever weight
    const a=g.attributes.position,y0=-(YP[i-1]+6.4),l=[]; for(let v=0;v<a.count;v++){const x=a.getX(v),u=(a.getZ(v)-y0)/9.55; if(u>.02&&a.getY(v)>ZB+56.4&&((x>17.9&&x<26.1)||(x>43.9&&x<52.1)))l.push([v,a.getY(v),u*u*(3-u)/2])} ARMS.push({a,l}) }
  (/^accent/.test(n)?G.cap:/^sled/.test(n)?G['sled'+i]:G['fix'+i]).add(m) }
const LED=[]; const glowTex=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(.18,'rgba(255,255,255,.55)');q.addColorStop(.5,'rgba(255,255,255,.12)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
function halo(b,col,name){const m=b.children.find(o=>o.name.endsWith(':'+name));m.geometry.computeBoundingBox();const s=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:col,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false}));m.geometry.boundingBox.getCenter(s.position);s.position.z+=.9;s.scale.setScalar(9);s.renderOrder=5;b.add(s);return s}
const BRD=[], BM=boardMaterials(), BMH=Object.fromEntries(Object.entries(BM).map(([k,m])=>[k,heatBoard(m)])); YP.forEach((y,i)=>{const lm={ledR:BM.ledR.clone(),ledG:BM.ledG.clone()}; const b=makeBoard({...BMH,...lm},'pi'+(i+1)); LED.push({r:lm.ledR,g:lm.ledG,hr:halo(b,'#ff3a28','ledR'),hg:halo(b,'#4dff7c','ledG')}); b.position.set(0,ZB,-y); G['pi'+(i+1)].add(b); BRD.push(b)});
// switch: C&K 8225, datasheet sizes
let PLG; { const k=kit(); const X=-4,Y=-BTN.y,Z=BTN.z; const ax=(x0,x1,r,m,seg=28)=>k.add(m,new THREE.CylinderGeometry(r,r,x1-x0,seg),new THREE.Matrix4().makeRotationZ(Math.PI/2).premultiply(k.T((x0+x1)/2,Z,Y)));
  k.box('switch',X+1.2,X+10.41,Z-5.6,Z+5.6,Y-6.2,Y+6.2); k.box('nickel',X,X+4.5,Z-5.715,Z+5.715,Y-6.35,Y+6.35); ax(X-6.3,X,2.9,'nickel'); k.add('nickel',thread(2.92,3.175,.635,-6.35,0,36),new THREE.Matrix4().makeRotationY(Math.PI/2).premultiply(k.T(X,Z,Y))); ax(X-6,X-4.02,4.55,'nickel',6); 
  for(const z of [-2.415,2.415])for(const y of [-4.7,0,4.7])k.box('gold',X+10.3,X+14.35,Z+z-1,Z+z+1,Y-y-.38,Y-y+.38); BM.switch=new THREE.MeshStandardMaterial({color:'#2d5d8a',roughness:.5}); G.switch.add(finish(k.bag,BM,'switch')); const q=kit(); q.add('white',new THREE.CylinderGeometry(1.55,1.55,7.59,28),new THREE.Matrix4().makeRotationZ(Math.PI/2).premultiply(q.T(X-8.095,Z,Y))); PLG=finish(q.bag,BM,'plunger'); G.switch.children[0].add(PLG) } /* the plunger moves in with the cap */
// ---------------- cables ----------------
Object.assign(BM,{rubber:new THREE.MeshStandardMaterial({color:'#1c1d20',roughness:.62}),clear:new THREE.MeshPhysicalMaterial({color:'#dfe6e8',roughness:.12,transparent:true,opacity:.42,clearcoat:.5}),bootA:new THREE.MeshStandardMaterial({color:'#2d6a96',roughness:.6}),bootB:new THREE.MeshStandardMaterial({color:'#c08a1e',roughness:.6}),usbW:new THREE.MeshStandardMaterial({color:'#e9e9e6',roughness:.5})});
const CC={usbc:'#1b1c1e',hdmi0:'#2c2e32',hdmi1:'#2c2e32',audio:'#1b1c1e',usb2a:'#55585d',usb2b:'#55585d',usb3a:'#1f2c44',usb3b:'#1f2c44'};
function plug(kind,pi,body){ const k=kit(),{rr,ex,T,add,box}=k; const along=(m,s,z0,d,b=0)=>add(m,ex(s,d,b,10),T(0,0,z0)); const cyl=(m,r0,r1,z0,z1,seg=24)=>add(m,new THREE.CylinderGeometry(r1,r0,z1-z0,seg),new THREE.Matrix4().makeRotationX(Math.PI/2).premultiply(T(0,0,(z0+z1)/2)));
  const strain=(z0,len,r,rc,m='rubber')=>{for(let i=0;i<5;i++){const a=z0-i*len/5,rr0=r+(rc-r)*(i/5);cyl(m,rr0,rr0,a-len/5*.62,a);cyl(m,rc+.25,rc+.25,a-len/5,a-len/5*.55)}};
  if(kind=='usbc'){along('nickel',rr(8.25,2.4,1.19),-.2,6.7);along('rubber',rr(12,6.65,3.3),-19.2,19.1,.5);strain(-19,10.8,2.9,2.05)}
  else if(/hdmi/.test(kind)){along('nickel',rr(5.9,2.3,.5),-.2,6.2);along('rubber',rr(11.6,7.4,1.4),-22,21.9,.6);box('nickelIn',-3.6,3.6,3.62,3.74,-18,-6);strain(-21.9,8,3,1.85)}
  else if(kind=='audio'){cyl('gold',1.72,1.72,-.2,8.4);cyl('black',1.74,1.74,8.4,8.8);cyl('gold',1.72,1.72,8.8,10.8);cyl('black',1.74,1.74,10.8,11.2);cyl('gold',1.6,.9,11.2,13.8);cyl('rubber',4.1,4.1,-19,-.1);cyl('nickel',3.4,3.4,-1,-.02);strain(-19,8,2.6,1.55)}
  else if(/usb/.test(kind)){const b3=/3/.test(kind);const s=rr(12,4.5,.4);s.holes.push(new THREE.Path(rr(11.3,3.8,.3).getPoints()));along('nickel',s,-.2,11.7);box(b3?'usbBlue':'usbW',-5.6,5.6,.1,1.85,0,11.2);box('gold',-4,4,-.02,.12,8,11);box('cavity',-3.4,-1.8,-2.28,-2.2,5,7);box('cavity',1.8,3.4,-2.28,-2.2,5,7);along('rubber',rr(15.4,7.1,1.3),-25,24.9,.5);box('nickelIn',-2.4,2.4,-3.62,-3.5,-16,-10);strain(-24.9,8,3.1,b3?2.35:1.95)}
  else if(kind=='slim'){const m=pi==1?'bootA':'bootB';along('clear',rr(11.6,7.6,.3),-7,18.2,.2);for(let i=0;i<8;i++)box('gold',(i-3.5)*1.02-.2,(i-3.5)*1.02+.2,-3.95,-3.2,7.5,11);add('clear',new THREE.BoxGeometry(6,.7,13),new THREE.Matrix4().makeRotationX(.09).premultiply(T(0,4.35,4.5)));along(m,rr(10.4,7.6,1.8),-16,11,.6);strain(-16,8,2.9,1.85,m)}
  else {const m=pi==1?'bootA':'bootB';along('clear',rr(11.6,7.6,.3),-7,18.2,.2);for(let i=0;i<8;i++)box('gold',(i-3.5)*1.02-.2,(i-3.5)*1.02+.2,-3.95,-3.2,7.5,11);add('clear',new THREE.BoxGeometry(6,.7,13),new THREE.Matrix4().makeRotationX(.09).premultiply(T(0,4.35,4.5)));along(m,rr(11.2,8.4,1.6),-23,18,.6);strain(-23,7,3.6,2.75,m)}
  return finish(k.bag,BM,'plug-'+kind) }
const cableMat=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.55,vertexColors:true,transparent:true,...o});
class Tube{ // reusable tube with parallel-transport frames and an alpha fade towards the far end
  constructor(n,rad,r,mat){this.n=n;this.k=rad;this.r=r;const g=this.g=new THREE.BufferGeometry(),c=(n+1)*(rad+1);g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(c*3),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(c*3),3));g.setAttribute('color',new THREE.BufferAttribute(new Float32Array(c*4).fill(1),4));g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(c*2),2));
    const ix=[];for(let i=0;i<n;i++)for(let j=0;j<rad;j++){const a=i*(rad+1)+j,b=a+rad+1;ix.push(a,b,a+1,b,b+1,a+1)}g.setIndex(ix);this.mesh=new THREE.Mesh(g,mat);this.mesh.castShadow=this.mesh.receiveShadow=true;this.mesh.frustumCulled=false}
  set(P,fade){const {n,k,r,g}=this,p=g.attributes.position.array,q=g.attributes.normal.array,c=g.attributes.color.array;const t=new THREE.Vector3(),u=new THREE.Vector3(),w=new THREE.Vector3(),pt=new THREE.Vector3(),ax=new THREE.Vector3();
    for(let i=0;i<=n;i++){t.subVectors(P[Math.min(n,i+1)],P[Math.max(0,i-1)]).normalize(); if(!i){u.set(0,1,0);if(Math.abs(t.y)>.8)u.set(0,0,1);u.addScaledVector(t,-u.dot(t)).normalize()}else{ax.crossVectors(pt,t);const s=ax.length();if(s>1e-6)u.applyAxisAngle(ax.multiplyScalar(1/s),Math.asin(Math.min(1,s)));u.addScaledVector(t,-u.dot(t)).normalize()}pt.copy(t);w.crossVectors(t,u);const al=fade?fade(P[i]):1;
      for(let j=0;j<=k;j++){const a=j/k*Math.PI*2,x=Math.cos(a),y=Math.sin(a),o=i*(k+1)+j;const nx=u.x*x+w.x*y,ny=u.y*x+w.y*y,nz=u.z*x+w.z*y;q[o*3]=nx;q[o*3+1]=ny;q[o*3+2]=nz;p[o*3]=P[i].x+nx*r;p[o*3+1]=P[i].y+ny*r;p[o*3+2]=P[i].z+nz*r;c[o*4+3]=al}}
    g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=g.attributes.color.needsUpdate=true}}
let FADE0=215,FADE1=292; const fadeX=p=>1-smooth((p.x-FADE0)/(FADE1-FADE0));
const lens=p=>{const L=[0];for(let i=1;i<p.length;i++)L.push(L[i-1]+p[i].distanceTo(p[i-1]));return L};
const even=(p,n=420)=>{const L=lens(p),o=[];let k=0;for(let i=0;i<=n;i++){const d=L.at(-1)*i/n;while(k<L.length-2&&L[k+1]<d)k++;o.push(p[k].clone().lerp(p[k+1],(d-L[k])/(L[k+1]-L[k]||1)))}return o};
const RS=Object.fromEntries(['','server','all','server-short','all-short'].map(k=>[k,[routes(ZLOW,k),routes(ZB,k)]])); const cables=routes(ZB).map((c,ci)=>{ const P=Object.fromEntries(Object.entries(RS).map(([k,v])=>[k,v.map(q=>{const o=q.find(o=>o.id==c.id);return even([v3(o.mouth),...o.path.map(v3)])})])),m=v3(c.mouth),pts=P[''][1].map(q=>q.clone()); const L=lens(pts); const D=L.at(-1)-c.body-6;
  const g=new THREE.Group();g.visible=false;root.add(g); let pl=plug(c.kind,c.pi,c.body);g.add(pl); let alt=null; if(c.kind=='eth'){const q=RS['server-short'][1].find(o=>o.id==c.id),p2=plug('slim',c.pi,q.body);p2.visible=false;g.add(p2);alt=[{pl,body:c.body,r:c.r},{pl:p2,body:q.body,r:q.r}]} const mat=cableMat(c.kind=='eth'?(c.pi==1?'#2d6a96':'#c08a1e'):CC[c.kind]); const tube=new Tube(110,12,c.r,mat);g.add(tube.mesh);
  const f=v3(c.fwd),x=c.where=='bottom'?new THREE.Vector3(1,0,0):new THREE.Vector3(0,1,0),y=new THREE.Vector3().crossVectors(f,x); const q0=new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,y,f));
  const ring=new THREE.Mesh(new THREE.RingGeometry(.82,1,40),new THREE.MeshBasicMaterial({color:'#2f8f4e',transparent:true,opacity:0,side:2,depthTest:false}));ring.position.copy(m).addScaledVector(f,-.5);ring.quaternion.copy(q0);ring.visible=false;ring.renderOrder=9;root.add(ring);
  return {...c,alt,m,P,pts,L,D,g,pl,tube,f,q0,ring,a:{v:0},z:{v:0}} });
const at=(c,d)=>{const {L,pts}=c;d=clamp(d,0,L.at(-1));let lo=0,hi=L.length-1;while(hi-lo>1){const k=(lo+hi)>>1;L[k]<=d?lo=k:hi=k}return pts[lo].clone().lerp(pts[hi],(d-L[lo])/(L[hi]-L[lo]||1))};
const GAP=9; // free gap before the snap
const slide=(u,D)=>{ if(u<.7)return GAP+(D-GAP)*(1-smooth(u/.7)); if(u<.78)return GAP; const w=(u-.78)/.22; if(w<.42)return GAP*(1-Math.pow(w/.42,2.4)); const z=(w-.42)/.58; return .8*Math.sin(z*Math.PI*2)**2*Math.exp(-3.2*z)};
// A cable that is removed with the shell closed: the plug comes out 9 mm, then the cable fades. For all other code it is gone at once (a = 0).
function fadeG(g,o){ if(o>=1&&!g.userData.faded)return; g.userData.faded=o<1; g.traverse(m=>{ if(!m.isMesh)return; const u=m.userData; if(o<1){ if(!u.solid){u.solid=m.material;u.cast=m.castShadow;m.material=m.material.clone();m.material.transparent=true} m.material.opacity=u.solid.opacity*o; m.castShadow=u.cast&&o>.5 } else if(u.solid){m.material.dispose();m.material=u.solid;m.castShadow=u.cast;u.solid=null} }) }
function fadeOut(l){ for(const c of l){ if(c.a.v>.002){c.zu=c.a.v;c.z.v=1;tween(c.z,0,0,1.1)} halt(c.a); c.a.v=0 } }
const shut=()=>S.shell=='ghost'&&A.ex.v==0&&A.lift.v==0&&A.cs.v==0&&!live.has(A.lift)&&!live.has(A.cs);
function poseCable(c){ const z=c.a.v>.002?0:c.z.v, u=z>0?Math.min(c.zu,.76+.24*lin(z,.55,1)):c.a.v; fadeG(c.g,z>0?smooth(z/.6):1); c.g.visible=u>.002&&S.view!='marks'; const w=(u-.78)/.22; const k=clamp((w-.42)/.58); c.ring.visible=!z&&w>.42&&w<1; if(c.ring.visible){c.ring.scale.setScalar(7+9*k);c.ring.material.opacity=.85*(1-k)} if(!c.g.visible)return;
  const d=slide(u,c.D), h=at(c,d), t=at(c,d+c.body), f=h.clone().sub(t).normalize(); c.pl.position.copy(h); c.pl.quaternion.setFromUnitVectors(c.f,f).multiply(c.q0); const tail=h.clone().addScaledVector(f,-c.body+.6), n=c.tube.n, s0=d+c.body+1.2, end=Math.max(s0+1,c.L.at(-1)), P=[tail]; for(let i=1;i<=n;i++)P.push(at(c,s0+(end-s0)*Math.pow((i-1)/(n-1),1.25))); c.tube.set(P,fadeX); c.pl.visible=h.x<FADE1&&h.y>-30 }
// button leads
const LC={5:'#e8b82e',9:'#3f86d8'}; const lead=leads().map(l=>{const g=new THREE.Group();root.add(g);const t=new Tube(60,8,l.r,new THREE.MeshStandardMaterial({color:LC[l.pin],roughness:.5}));t.mesh.material.vertexColors=false;g.add(t.mesh);const k=kit();k.box('rubber',-1.25,1.25,-1.25,1.25,-14,0);k.box('gold',-.35,.35,1.2,1.3,-11,-8);const p=finish(k.bag,BM,'dupont');g.add(p);return{...l,g,t,p,a:{v:0},z:{v:0}}});
function poseLead(l,shellY,on,shellX=0){ const lz=l.a.v>.002?0:l.z.v; fadeG(l.g,lz>0?smooth(lz):1); on=on&&S.view!='marks'; l.g.visible=on; if(!on)return; const u=lz>0?l.zu:l.a.v, z=l.tail[2], w=u<.72?0:u<.82?0:(u-.82)/.18; const gap=9*(1-Math.pow(clamp(w/.5),2.2))+(w>.5?.6*Math.sin((w-.5)*2*Math.PI)**2*(1-w):0);
  const seat=v3([l.tail[0],l.tail[1]-gap,z]); const i=(l.pi-1)*2+(l.pin==9?1:0); const stow=v3([21+i*3.4,7+i*1.2,BTN.z-13]).add(new THREE.Vector3(0,shellY,0)); const e=smooth(u/.72); const pos=stow.lerp(seat,e); pos.y+=Math.sin(e*Math.PI)*10; const fwd=new THREE.Vector3(0,-1,0).lerp(v3(l.plugFwd),smooth(e*1.15)).normalize();
  l.p.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),fwd); l.p.position.copy(pos).addScaledVector(fwd,14); // origin = open end of the housing
  const s=v3(l.start).add(new THREE.Vector3(shellX,shellY,0)); const near=clamp(1-shellY/45), K=[s,s.clone().add(new THREE.Vector3(3,0,0))]; const back=pos.clone().addScaledVector(fwd,-3.5);
  if(near>.02&&e>.5){const kk=near*smooth((e-.5)*2);l.mid.forEach((q,j)=>{const a=v3(q),b=K[1].clone().lerp(back,(j+1)/(l.mid.length+1));K.push(b.lerp(a,kk))})} else K.push(K[1].clone().lerp(back,.5).add(new THREE.Vector3(7,-3,0)));
  K.push(back,pos); const cv=new THREE.CatmullRomCurve3(K,false,'centripetal'); l.t.set(cv.getPoints(l.t.n)) }
// ---------------- animation ----------------
const A={ex:{v:0},lift:{v:0},ghost:{v:0},hide:{v:0},press:{v:0},btn:{v:1},clr:{v:0},cs:{v:0},h:{v:1},mt:{v:0},bay:{v:0},gate:{v:0},rt:{v:1},gl:{v:1},lk:{v:0},z:{v:0},heat:{v:0},lv:{v:1},hi:{v:0}}; for(const k of ['lift','ghost','cs','gate'])A[k].line=1; A.gl.line=1; const live=new Set(); let now=0;
const halt=(...l)=>l.forEach(a=>{a.q=[];live.delete(a)});
const tween=(a,to,delay,dur,ease=x=>x)=>{const t0=now+(REDUCED?0:delay);if(a.line&&live.has(a)&&t0>a.t0){(a.q??=[]).push([to,t0,REDUCED?.01:dur,ease]);wake();return}a.q=[];a.to=to;a.from=null;a.t0=now+(REDUCED?0:delay);a.dur=REDUCED?.01:dur;a.ease=ease;live.add(a);wake()};
function step(){for(const a of live){if(now<a.t0)continue;if(a.from===null)a.from=a.v;const k=clamp((now-a.t0)/a.dur);a.v=a.from+(a.to-a.from)*a.ease(k);if(k>=1){const n=a.q?.shift();if(n){[a.to,a.t0,a.dur,a.ease]=n;a.from=null}else live.delete(a)}}}
const S={mode:'closed',set:'plain',heat:false,load:1,held:false,shell:'solid',button:true,tall:true,mount:'snap',lock:'slide',bay:true,gate:'all',depth:'full',ref:true,quality:'standard',labels:true,on:{usbc:1,eth:1,hdmi0:0,hdmi1:0,audio:0,usb2:0,usb3:0,lead:1},fil:structuredClone(PRE.Original),part:'shell',pre:'Original',list:'print'};
try{const q=JSON.parse(localStorage.getItem('pi-case-a')||'null');if(q?.fil)q.fil.cap??=q.fil.pin??PRE.Original.cap; if(q?.fil&&Object.keys(PARTS).every(k=>FIL[q.fil[k]?.[0]])){S.fil=q.fil;S.pre=q.pre;}if(['draft','standard','high'].includes(q?.quality))S.quality=q.quality;if(q?.set=='plain'||SETS[q?.set])S.set=q.set;if(typeof q?.button=='boolean')S.button=q.button;if(typeof q?.tall=='boolean')S.tall=q.tall;if(q?.v>=2){if(MT.includes(q.mount))S.mount=q.mount;if(q.lock=='screws')S.lock='screws'}if(q?.v>=4){S.bay=q.bay!==false;if(q.gate=='server')S.gate='server';S.depth=q.depth=='short'?'short':'full'}}catch{}
const save=()=>{try{localStorage.setItem('pi-case-a',JSON.stringify({v:4,depth:S.depth,fil:S.fil,pre:S.pre,quality:S.quality,button:S.button,tall:S.tall,mount:S.mount,lock:S.lock,bay:S.bay,gate:S.gate,set:S.set}))}catch{}};
const fam=k=>/^usb[23]/.test(k)?k.slice(0,4):k, wants=c=>!!S.on[fam(c.kind)];
// timed changes, for example a part that is replaced while the shell is up
const TQ=[], after=(t,f,mode)=>{TQ.push([now+(REDUCED?0:t),f,mode]);wake()}, runTQ=all=>{for(let i=0;i<TQ.length;)if(all&&!TQ[i][2]||now>=TQ[i][0])TQ.splice(i,1)[0][1]();else i++};
S.plate=2; let lockAt=S.lock, gateAt=S.gate; A.lk.v=S.lock=="slide"?1:0; const RT={a:'',b:''}, wantRoute=()=>S.bay?S.gate+(S.depth=='short'?'-short':''):'', SHORT=2/3, bayV=()=>!S.bay?0:S.depth=='short'?SHORT:1, caseL=()=>!S.bay?102:S.depth=='short'?155:182;
function routeTo(k,t,d){ RT.a=RT.b; RT.b=k; halt(A.rt); A.rt.v=0; tween(A.rt,1,t,d,smooth) }
function routeNow(){ RT.a=RT.b=wantRoute(); halt(A.rt); A.rt.v=1; gateAt=S.gate; hAt=-1; wake() }
const usbOn=on=>!!(on.usb2||on.usb3), ONE=['hdmi0','hdmi1','audio'], fits=on=>!on.usb2&&!on.usb3&&ONE.filter(k=>on[k]).length<2; // Server exit: 2 power, 2 Ethernet, 2 spare
// Shell motion. A hand (spring and damper) moves a mass. The slide lock adds the force of the two spring fins on their ribs, and hard stops.
// fin(x) is the fin deflection from the real part shapes in case.py: long ramp to close, steep ramp to open, flat tip between 0.59 and 1.19 mm.
const SLIDE=3.5, fin=x=>Math.max(0,.8-(x<.59?1.1*(.59-x):x>1.19?.7*(x-1.19):0)), ramp=x=>x<.59?1.1:x>1.19?-.7:0;
function motion(x0,x1,over,T,Th,k,c,kFin,hi){ const dt=.0005,n=Math.round(T/dt),P=new Float32Array(n+1); let x=x0,v=0,h0=x0; P[0]=x0;
  for(let i=1;i<=n;i++){ const h=x0+(x1+over-x0)*smooth(i*dt/Th),vh=(h-h0)/dt; h0=h; v+=(k*(h-x)+c*(vh-v)+(kFin?-kFin*fin(x)*ramp(x):0))*dt; x+=v*dt; if(x<0){x=0;v=Math.abs(v)*.25} if(x>hi){x=hi;v=-Math.abs(v)*.25} P[i]=x }
  return Object.assign(u=>{u=clamp(u);const e=(P[Math.round(u*n)]-x0)/(x1-x0);return e+(1-e)*smooth((u-.93)/.07)},{T}) }
const PUSH=motion(0,SLIDE,.25,1.05,.85,900,42,800,SLIDE), CLICK=motion(SLIDE,0,-1.1,1,.8,900,42,800,SLIDE), LIFT=motion(0,130,0,1.25,.95,420,29,0,1e9), LOWER=motion(130,0,-2.5,1.2,1.05,420,29,0,1e9);
// Two separate moves: unlock (slide to the rear, or turn the screws out), then lift. Closing: lower, then lock. Both return the time when the next step can start.
function raise(t){ const c=1-A.cs.v, l=1-A.lift.v; if(A.lift.v<.01&&c>.01){ if(lockAt=='slide'){tween(A.cs,1,t,PUSH.T,PUSH);t+=PUSH.T+.18}else{tween(A.cs,1,t,1.9*c+.01);t+=1.9*c+.05} } else A.cs.v=1; if(l>.01){tween(A.lift,1,t,LIFT.T*l,LIFT);t+=LIFT.T*l*.85} return t }
function lower(t){ if(A.lift.v>0||live.has(A.lift)){tween(A.lift,0,t,LOWER.T,LOWER);t+=LOWER.T} if(A.cs.v>0||live.has(A.cs)){ if(S.lock=='slide'){t+=.2;tween(A.cs,0,t,CLICK.T,CLICK);t+=CLICK.T}else tween(A.cs,0,t,1.9) } return t }
let endAt=0; const status=(t)=>{$('#status').textContent=t};
function plugAll(d,open,off){ // staged like the real job: lift shell, bottom cables, button leads, close, rear cables
  const b=cables.filter(c=>(S.bay||c.where=='bottom')&&(wants(c)?c.a.v<.999:c.a.v>0)).sort((p,q)=>(p.where=='rear')-(q.where=='rear')), r=S.bay?[]:cables.filter(c=>c.where=='rear'&&(wants(c)?c.a.v<.999:c.a.v>0)), gap=Math.min(.3,2.8/b.length), ld=S.button&&S.on.lead?lead.filter(l=>l.a.v<.999):[], to=c=>wants(c)?1:0; let t=d; if(!off)tween(A.ghost,0,d,.3);
  if(off){if(S.bay&&b.length)exitUp(d);b.forEach((c,i)=>tween(c.a,to(c),t+i*gap,1.9));if(b.length)t+=(b.length-1)*gap+1.75;if(S.bay)tween(A.gl,0,t+.1,.7,smooth);ld.forEach((l,i)=>tween(l.a,1,t+i*.1,.5))} else
  if(b.length||ld.length){if(!open)t=raise(t);b.forEach((c,i)=>tween(c.a,to(c),t+i*gap,1.9));if(b.length)t+=(b.length-1)*gap+1.75;if(ld.length){tween(A.ghost,1,Math.max(d+.31,t-1.1),.6,smooth);if(!b.length)t+=.5;ld.forEach((l,i)=>tween(l.a,1,t-.5+i*.35,1.3));t+=1.9}tween(A.ghost,1,t+.75,.8,smooth);t=lower(t)}
  else {tween(A.ghost,1,t,.8,smooth);t=lower(t)}
  r.forEach((c,i)=>tween(c.a,to(c),t+i*.2,1.7)); return t+(r.length?(r.length-1)*.2+1.7:.3) }
const exitUp=t=>{if(S.bay)tween(A.gl,1,t,.5,smooth)};
function unplugAll(d){ const r=cables.filter(c=>!S.bay&&c.where=='rear'&&c.a.v>0),b=cables.filter(c=>(S.bay||c.where=='bottom')&&c.a.v>0); let t=d; r.forEach((c,i)=>tween(c.a,0,t+i*.06,1.1)); if(r.length)t+=.5; if(S.shell!='off')tween(A.ghost,0,t,.5,smooth); else exitUp(0); const ld=lead.filter(l=>l.a.v>0);
  if(b.length||ld.length){t=raise(t+.1);ld.forEach((l,i)=>tween(l.a,0,t+i*.06,.6));b.forEach((c,i)=>tween(c.a,0,t+.1+i*.07,1.15));t+=b.length?1.75:.7} return t }
// open the shell, do the work, close it again. The work starts at the given time and returns how long it takes
function opened(work){ runTQ(true); halt(A.lift,A.cs); const sh=S.shell!='off'&&S.mode!='explode'; let t=0;
  if(sh)t=raise(0);
  if(S.shell=='off'){exitUp(0);if(S.bay)t+=.4} t+=work(t); for(const c of [...cables,...lead])if(live.has(c.a))t=Math.max(t,c.a.t0-now+c.a.dur-.05);
  if(sh)lower(t); else if(S.shell=='off')tween(A.gl,0,t,.7,smooth); }
function swapGate(t){ tween(A.gate,1,t,.6,smooth); after(t+.62,()=>gateAt=S.gate); tween(A.gate,0,t+.66,.6,smooth); routeTo(wantRoute(),t+.15,1); return 1.2 }
function setLock(l){ if(l==S.lock)return; S.lock=l; S.msg=''; const f=()=>{lockAt=S.lock;tween(A.lk,lockAt=='slide'?1:0,0,.35,smooth)}; if(S.mode=='explode'||S.shell=='off'){f();wake()} else opened(t=>{after(t+.05,f);return .45}); save(); sync() }
const inPlace=()=>cables.some(c=>c.a.v>0||live.has(c.a));
const flip=(ch,t)=>{let j=0,d=0;ch.forEach(([k,v])=>(k=='lead'?(S.button?lead:[]):cables.filter(c=>fam(c.kind)==k)).forEach(c=>{tween(c.a,v?1:0,t+j*.1,v?1.7:1.1);d=j++*.1+(v?1.7:1.1)}));return d};
// Every change of the rear goes through here: cables out, new length and exit, cables in. The shell opens once, and only if something inside must move.
function refit(ch=[]){ if(S.mode!='wiring')ch=[]; const v=bayV(), len=Math.abs(A.bay.v-v)>1e-6||live.has(A.bay), ex=S.bay&&A.bay.v>0&&gateAt!=S.gate;
  if(ch.length&&ch.every(c=>!c[1])&&!len&&!ex&&RT.b==wantRoute()&&shut()){fadeOut(ch.flatMap(([k])=>k=='lead'?lead:cables.filter(c=>fam(c.kind)==k)));save();sync();return}
  if(!inPlace()&&!ex&&!ch.length){runTQ(true);routeNow();if(len)tween(A.bay,v,0,.4+.9*Math.abs(A.bay.v-v),smooth)}
  else opened(t=>{ let d=flip(ch.filter(c=>!c[1]),t); if(len)tween(A.bay,v,t+d,1.2,smooth); if(ex)d+=swapGate(t+d);else{after(t+d,()=>gateAt=S.gate);if(RT.b!=wantRoute()){routeTo(wantRoute(),t+d,1.2);d+=1.25}else if(len)d+=1.25} return d+flip(ch.filter(c=>c[1]),t+d) });
  if(len&&S.view)view(S.view=='exit'&&!S.bay?'rear':S.view,0,1.5); save(); sync() }
const drop=f=>{const off=[];for(const k in S.on)if(S.on[k]&&f(k)){S.on[k]=0;off.push([k,0])}return off};
function setBay(on){ if(on==S.bay)return; S.bay=on; S.msg=''; if(on){ if(!fits(S.on))S.gate='all'; if(usbOn(S.on))S.depth='full' } refit() }
// The exit sets the usual depth: Server set is short, Everything is full. The depth can be changed after that.
function setGate(k){ if(k==S.gate)return; S.gate=k; S.keep=null; S.msg=''; let n=0; const off=k=='server'?drop(q=>/usb[23]/.test(q)||(ONE.includes(q)&&n++>0)):[]; S.depth=k=='server'?'short':'full';
  if(off.length)S.msg='The Server exit has six places. Cables that do not fit were removed.'; refit(off) }
function setDepth(d){ if(d==S.depth)return; S.depth=d; S.keep=null; S.msg=''; const off=d=='short'?drop(q=>/usb[23]/.test(q)):[]; if(off.length)S.msg='The short bay has no space for USB plugs. The USB cables were removed.'; refit(off) }
function setCables(on,preset){ S.keep=null; S.msg=''; const ch=[], g0=S.gate, d0=S.depth; for(const k in S.on){const v=on[k]?1:0;if(!!S.on[k]!=!!v){S.on[k]=v;ch.push([k,v])}}
  if(S.bay){ if(preset){S.gate=preset;S.depth=preset=='server'?'short':'full'} if(!fits(S.on))S.gate='all'; if(usbOn(S.on))S.depth='full';
    if(!preset&&(g0!=S.gate||d0!=S.depth))S.msg=d0!=S.depth?'USB plugs need more depth. Changed to the full bay.':'The Server exit has six places. Changed to the Everything exit.' }
  if(S.bay&&(ch.some(c=>c[0]!='lead')||g0!=S.gate||d0!=S.depth))refit(ch); else {flip(ch,0);sync()} }
function setMode(m){ if(m==S.mode)m='closed'; S.held=false; const was=S.mode; S.mode=m; S.msg=''; endSwap(); for(let i=TQ.length;i--;)if(TQ[i][2])TQ.splice(i,1); runTQ(true); if(m=='wiring'&&S.bay){if(!fits(S.on))S.gate='all';if(usbOn(S.on))S.depth='full'}
  const ghost=was=='wiring'&&m=='closed'&&S.shell=='ghost', still=ghost&&shut(); if(still)fadeOut([...cables,...lead]); // see-through: the shell stays where it is
  for(const c of [...cables,...lead])if(live.has(c.a)&&c.a.from===null)halt(c.a); // moves that did not start yet
  if(!inPlace()){routeNow();if(Math.abs(A.bay.v-bayV())>1e-6&&!live.has(A.bay))tween(A.bay,bayV(),0,.8,smooth)} let t=0; const off=S.off&&m!='explode', hold=m!='wiring'&&([...cables.filter(c=>S.bay||c.where=='bottom'),...lead].some(c=>c.a.v>0||live.has(c.a)));
  halt(A.lift,A.ghost,A.cs,A.gl,A.hide,A.ex); if(!off&&A.gl.v<1)tween(A.gl,1,0,.5,smooth);
  // Explode that has only unlocked the shell so far: continue from there, do not close first
  const e0=A.ex.v, early=e0>0&&e0<=.28&&m!='explode'; if(early&&(m=='wiring'||off)){A.cs.v=lockAt=='slide'?clamp(G.shell.position.x/SLIDE):Math.max(A.cs.v,lin(e0,0,.28));A.ex.v=0}
  if(m!='wiring'&&inPlace()||lead.some(l=>m!='wiring'&&(l.a.v>0||live.has(l.a))))t=unplugAll(0);
  if(m=='explode'){ const up=A.lift.v>0||hold; S.shell='solid'; tween(A.ghost,0,t,.4); tween(A.hide,0,0,.3);
    const start=()=>{if(up&&A.ex.v<.24)A.ex.v=.24; if(!up&&A.cs.v>0){let u=0;if(lockAt=='slide'){while(u<1&&PUSH(u)<A.cs.v)u+=.005;u=.01+.18*Math.min(1,u)}else u=.28*A.cs.v;A.ex.v=Math.max(A.ex.v,u);A.cs.v=0} // continue a half-open lock
      const d=6*(1-A.ex.v)+.01;tween(A.ex,1,0,d);if(up)after(2.2,()=>{A.cs.v=0;tween(A.lift,0,0,.6,smooth)},1)}; if(t)after(t,start,1);else start();
    view('explode',t?.1:0,2.6); endAt=now+t+6 }
  else { let open=A.lift.v>.95; if(A.ex.v>0){const d=4.8*A.ex.v+.01;tween(A.ex,0,t,d); if(m=='wiring'||off){open=true;A.cs.v=1;A.lift.v=Math.max(A.lift.v,Math.min(1,G.shell.position.y/130));tween(A.lift,1,t,.9,smooth);t+=d*.64}else t+=d}
    if(off){ S.shell='off'; if(!open)raise(t); tween(A.hide,1,t+(open?0:1.6),.5,smooth) } else tween(A.hide,0,0,.3);
    if(m=='wiring'){if(!off)S.shell='ghost';view('wiring',Math.max(0,t-1.4),1.7);endAt=now+plugAll(t+.1,open,off)}
    else { let td=t; if(!off){td=lower(t);S.shell=ghost?'ghost':'solid';if(ghost)tween(A.ghost,1,still?0:td,.4);else tween(A.ghost,0,t,.4)} else tween(A.gl,0,t,.7,smooth); if(!still)view('front',Math.max(0,t-1.2),1.6);endAt=now+Math.max(t+1.6,td)} }
  if(m!='wiring'&&S.keep){S.on=S.keep;S.keep=null} sync() }
function setShell(s,hold){ if(s!='off'&&S.view=='marks')view('front'); const was=S.shell; let t=0; if(s==was){ if(s=='off'&&S.held&&!hold){S.held=false;tween(A.hide,1,0,.4,smooth);sync()} return t } S.shell=s; if(s!='off'){if(S.held)camShift(false);S.held=false}else if(hold){S.held=true;S.from=was;S.off=false;camShift(true)}
  if(s=='off'){ halt(A.lift,A.cs,A.hide); const wait=Math.max(0,...cables.filter(c=>live.has(c.a)).map(c=>c.a.t0-now+c.a.dur)); halt(A.gl); if(A.lift.v<.01&&!wait)A.gl.v=0; else tween(A.gl,0,wait,.6,smooth); t=raise(0); if(!hold)tween(A.hide,1,Math.max(0,t-.25),.5,smooth); t+=.15 }
  else { halt(A.ghost); tween(A.ghost,s=='ghost'?1:0,0,.55,smooth); if(was=='off'){halt(A.hide,A.lift,A.cs);tween(A.hide,0,0,.35,smooth);t=lower(.2)} }
  sync(); return t }
// views
const VW={front:[[-306,190,270],[0,60,0]],rear:[[335,155,220],[8,58,0]],side:[[-40,89,480],[0,61,0]],under:[[75,70,255],[-4,38,8]],top:[[-90,420,200],[0,70,0]],ports:[[215,100,58],[40,80,-6]],button:[[36,258,122],[-34,106,24]],explode:[[-468,250,478],[0,152,0]],wiring:[[300,180,435],[40,66,0]],pcb:[[30,158,280],[6,84,14]],mount:[[-70,235,270],[6,92,0]],exit:[[352,96,128],[112,24,0]],marks:[[-120,335,120],[-8,0,2]],below:[[0,-400,-35],[0,0,0]],bed:[[-330,440,570],[0,22,8]]};
const FAR=/^(front|rear|side|top|explode|wiring|under|below)$/, vw=n=>{let [p,t]=VW[n];if(S.bay&&FAR.test(n)){const b=bayV(),q=[t[0]+38*b,t[1],t[2]];p=p.map((v,i)=>q[i]+(v-t[i])*(n=='rear'?1:1+.2*b));t=q} if(n=='exit'){const d=79.2*(1-bayV());p=[p[0]-d,p[1],p[2]];t=[t[0]-d,t[1],t[2]]}
  if(S.mode=='explode'&&!/bed|explode|marks|below/.test(n)){ // the parts are apart: look at where they are now
    if(FAR.test(n)&&n!='under'){const c=[t[0]+(S.bay?10:4),152,0],k=1.72;p=p.map((v,i)=>c[i]+(v-t[i])*k);t=c}
    else{const m={ports:[0,66,8],under:[0,66,8],pcb:[0,66,37],mount:[0,66,24],exit:[62,85.6,0]}[n]??[0,0,0],k={ports:1.5,under:1.35,mount:1.25,pcb:1.1}[n]??1;p=p.map((v,i)=>t[i]+m[i]+(v-t[i])*k);t=t.map((v,i)=>v+m[i])} }
  return [p,t]};
/* The heat card covers a part of the picture: OFF moves the picture aside (screen units, -1 to 1) */
const OFF={x:0,y:0}; cam.updateProjectionMatrix=function(){THREE.PerspectiveCamera.prototype.updateProjectionMatrix.call(this);const e=this.projectionMatrix.elements;e[8]-=OFF.x;e[9]-=OFF.y;this.projectionMatrixInverse.copy(this.projectionMatrix).invert()};
const camA={v:1}; let c0,c1,camUp=false;
// the raised shell needs more height in the picture: look higher and move back. Closing it does the reverse
function camShift(up){ if(up==camUp)return; camUp=up; const k=up?1.42:1/1.42, T=(live.has(camA)?c1.t:ctl.target).clone(), P=(live.has(camA)?c1.p:cam.position).clone().sub(T).multiplyScalar(k); T.y+=up?58:-58; c1={p:P.add(T),t:T}; c0=null; camA.v=0; S.view=''; tween(camA,1,up?.35:.1,1.5,smooth) } /* the caller calls sync */
function view(n,delay=0,dur=1.3){if(S.bed&&n!='bed')return; camUp=false; const under=(n=='below')!=(S.view=='below'); const [p,t]=vw(n); S.view=n; if(under){applySet();if(n=='below')ctl.maxPolarAngle=3.1} const asp=cam.aspect, k=Math.max(1,1.25/asp); const T=new THREE.Vector3(...t),Pp=new THREE.Vector3(...p).sub(T).multiplyScalar(k).add(T); c1={p:Pp,t:T}; c0=null; camA.v=0; tween(camA,1,delay,dur,smooth); tween(A.clr,n=='button'?1:0,delay,.8,smooth); sync()}
function buttonView(){ if(!S.button)return; S.off=false; if(S.mode!='wiring'){S.keep={...S.on};for(const k in S.on)S.on[k]=k=='lead'||k=='usbc'?1:0;setMode('wiring')}else{if(!S.on.lead){S.on.lead=1;lead.forEach((l,i)=>tween(l.a,1,.3+i*.3,1.3))}if(S.shell=='off')setShell('ghost');else{S.shell='ghost';if(!live.has(A.lift))tween(A.ghost,1,0,.5,smooth)}} view('button',.05,1.6) }
function camStep(){ if(!live.has(camA)&&camA.v>=1)return false; if(camA.from===null||camA.from===undefined)return false; if(!c0){c0={p:cam.position.clone(),t:ctl.target.clone()}} const e=camA.v; const s0=new THREE.Spherical().setFromVector3(c0.p.clone().sub(c0.t)),s1=new THREE.Spherical().setFromVector3(c1.p.clone().sub(c1.t)); let dt=s1.theta-s0.theta; dt=((dt+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI; const s=new THREE.Spherical(s0.radius+(s1.radius-s0.radius)*e,s0.phi+(s1.phi-s0.phi)*e,s0.theta+dt*e); ctl.target.lerpVectors(c0.t,c1.t,e); cam.position.setFromSpherical(s).add(ctl.target); return true }
ctl.addEventListener('start',()=>{live.delete(camA);camA.v=1;S.view='';sync()});
const RY=new THREE.Ray(),RY2=new THREE.Ray(),HV=new THREE.Vector3();
// screws: turn out of the thread first, then slide free. Same path in reverse on the way in, clockwise.
const TURNS=6, THR=8.4; function screw(s,u,far){ const q=clamp(u/.72),a=q+.3*(smooth(q)-q),g=smooth((u-.72)/.28); s.spin.position.z=THR*a+(far-THR)*g; s.spin.rotation.z=6.28318*(TURNS*a+.4*g*(2-g)) }
let dz=0,hAt=-1; const SPLIT=49.5; // everything above the plug bay moves with the height
// The bay grows out of the rear like a telescope: everything behind the ports moves back.
let bAt=-1, rAt=-1, lAt='', pull=0; const XEND=85, BAYL=XBAY-88.4;
function applyShape(h,b,rt){ hAt=h; bAt=b; rAt=rt; lAt=lockAt; dz=(ZLOW-ZB)*(1-h); pull=BAYL*(1-b);
  for(const n of ['shell','base']){ const sh=Math.abs(b-SHORT)<1e-6,g=hull(hullKey(h>0,lockAt,b>0?(sh?'short':'full'):''),n=='base'&&!S.ref?'base0':n),dy=h>0?dz:0,px=b>0&&!sh?pull:0,k=dy+','+px; if(g.userData.s!=k){ g.userData.s=k; const o=g.userData.b,at=g.attributes.position,q=at.array; for(let i=0;i<o.length;i+=3){const x=o[i],y=o[i+1];q[i]=px&&x>XEND?Math.max(XEND,x-px):x;q[i+1]=y>SPLIT&&(n=='shell'||x<90)?y+dy:y} at.needsUpdate=true; g.userData.fd=0; g.boundingSphere=null } M[n].geometry=g }
  for(const n in M)if(n!='shell'&&n!='base')M[n].position.y=dz; for(const n of ['shell','base'])PM[n].userData.u.uDz.value=dz;
  SCR.forEach(s=>{if(!s.cs)s.out.position.y=s.y+dz}); BRD.forEach(b=>b.position.y=ZB+dz); G.switch.children[0].position.y=dz; lead.forEach(l=>l.g.position.y=dz);
  SCR.forEach(s=>{if(s.bay)s.out.position.x=s.x-pull}); const qa=new THREE.Vector3(),mv=RT.a!=RT.b&&rt<1; const slim=/short/.test(rt<.5?RT.a:RT.b)?1:0; cables.forEach(c=>{const A0=c.P[RT.a],B0=c.P[RT.b];if(c.alt&&c.alt[slim].pl!=c.pl){c.pl.visible=false;Object.assign(c,c.alt[slim]);c.tube.r=c.r}c.pts.forEach((p,i)=>{p.lerpVectors(B0[0][i],B0[1][i],h);if(mv)p.lerp(qa.lerpVectors(A0[0][i],A0[1][i],h),1-rt)});c.L=lens(c.pts);c.D=c.L.at(-1)-c.body-6;c.m.copy(c.pts[0]);c.ring.position.copy(c.m).addScaledVector(c.f,-.5)}); LB.forEach(o=>o.p.copy(o.p0).setY(o.p0.y+dz)) }
const lin=(e,a,b)=>clamp((e-a)/(b-a));
// board mount: take the sleds out, change them, put them back. With cables in place only the fasteners move.
let shown=S.mount, swapRise=true, bent=0; const showMount=()=>{for(const t in MTO)MTO[t].forEach(o=>o.visible=t==shown)}; showMount();
function flex(d){ if(Math.abs(d-bent)<1e-4)return; bent=d; ARMS.forEach(({a,l})=>{for(const [v,y,k] of l)a.setY(v,y+d*k);a.needsUpdate=true}) }
function endSwap(){ halt(A.mt); A.mt.v=0; if(shown!=S.mount){shown=S.mount;showMount();wake()} }
function setMount(t){ if(t==S.mount)return; S.mount=t; if(t!='snap'&&S.part=='cap')S.part='sled'; const cab=S.mode=='wiring'||cables.some(c=>c.a.v>0||live.has(c.a)); if(!(A.mt.v>0))swapRise=!cab&&S.mode!='explode'; if(S.bed){endSwap();save();sync();return} let d=.05;
  if(S.mode=='closed'){ if(S.shell!='off'||S.held)d=setShell('off')+.05; view('mount',0,1.5) } else if(S.mode=='explode')endSwap(); if(shown!=t||A.mt.v>0)tween(A.mt,1,d,(swapRise?2.6:1)*(1-A.mt.v)+.01); save(); sync() }
function swapStep(){ if(A.mt.v>=1&&!live.has(A.mt)){shown=S.mount;showMount();tween(A.mt,0,.12,swapRise?2.8:1.1)} }
// the spring fins on the base bend inward while the ribs pass
function bendFins(d){ const g=M.base.geometry,u=g.userData; if(lockAt!='slide'||Math.abs((u.fd??0)-d)<1e-4)return; const o=u.b,a=g.attributes.position;
  if(!u.fins){u.fins=[];for(let i=0;i<o.length/3;i++){const x=o[i*3],y=o[i*3+1],z=-o[i*3+2];const T=S.ref;if(((z>.5&&z<(T?4.7:4.1))||(z>(T?67.3:67.9)&&z<71.5))&&x<42.9&&y<18.1&&(T?x>26.5:x>32.4&&y>3.05)){const w=T?(x-25.6)/12.6:(y-3)/15; /* refined: the tongue bends from its root at the hook */u.fins.push([i,(z<36?-1:1)*w*w*(3-w)/2/.7])}}}
  u.fd=d; for(const [i,w] of u.fins)a.setZ(i,o[i*3+2]+d*w); a.needsUpdate=true }
let exBack=false;
function poseHeat(){ const v=S.bed?0:A.heat.v; uHeat.value=v*.94; setLevel(A.lv.v); uFlow.value=v*(1-clamp(A.ex.v*5)); AIR.visible=uFlow.value>.01&&S.view!='marks'; AIR.material.uniforms.px.value=lastH*R.getPixelRatio()/2; PM.shell.userData.u.uHi.value=A.hi.v; }
function pose(){ if(A.h.v!==hAt||A.bay.v!==bAt||A.rt.v!==rAt||lockAt!==lAt)applyShape(A.h.v,A.bay.v,A.rt.v); const e=A.ex.v, L=A.lift.v*130, up=Math.max(186*sub(e,.26,.56),L); 
  const cs=Math.max(lin(e,0,.28),A.cs.v), eu=lin(e,.01,.19); if(eu<=0)exBack=false;else if(eu>=1)exBack=true; const sx=A.lk.v>0?SLIDE*A.lk.v*Math.max(A.cs.v,exBack?1-CLICK(1-eu):PUSH(eu)):0; bendFins(fin(sx)); // lk: the shell moves over by the slide distance when the lock type changes
  if(up<.5&&S.shell!='off'&&A.gl.v<1&&!live.has(A.gl))A.gl.v=1;
  G.shell.position.set(sx,up,0); G.cap.position.set(sx-46*sub(e,.48,.72)+1.9*A.press.v,up,0); G.switch.position.set(sx-24*sub(e,.48,.72),up,0); PLG.position.x=1.9*A.press.v;
  const bare=S.view=='marks'; /* only the base stays in view */ for(const i of [1,2])for(const k of ['sled','pi','fix'])G[k+i].visible=!bare; G.gate.visible=A.bay.v>.02&&!bare; for(const k in GATE)GATE[k].visible=k==gateAt; G.gate.position.set(-pull+62*sub(e,.3,.56)+110*A.gate.v,.46*up*A.gl.v+(up<30?62*smooth(A.gate.v/.3):0),0);
  const si=lin(e,.64,.9); w=A.mt.v, rise=swapRise?w:0, sw=lin(w,swapRise?.4:0,swapRise?.75:1), fo=Math.max(si,sw), far=si>0||swapRise?30:11;
  SCR.forEach(s=>{if(!s.cs)return screw(s,fo,far);s.out.visible=lockAt=='screws'&&(!s.bay||A.bay.v>.3);screw(s,cs,44)}); RIV.forEach(r=>r.m.position.z=far*smooth((fo-.3)/.7)+(r.pin?4*smooth(fo/.35):0)); { const d=far*smooth(fo); CAPS.forEach(c=>c.position.z=d); flex(.6*smooth((d-.15)/.35)*(1-smooth((d-3.4)/1.6))) }
  const board=Math.max(lin(e,.86,1),lin(rise,.7,1)); for(const i of [1,2]){const y=66*Math.max(sub(e,.36,.66),sub(rise,0,.36)),z=(i==1?24:-16)*Math.max(sub(e,.46,.68),sub(rise,.2,.42));G['sled'+i].position.set(0,y,z); const p=G['pi'+i];
    if(shown=='snap'){ // swing out from under the two fixed hooks, then lift away
      const a=.26*smooth(board/.45)*(1-smooth((board-.6)/.4)),c=Math.cos(a),s=Math.sin(a),py=ZB+dz,pz=-(YP[i-1]+1.4); p.rotation.x=a; p.position.set(0,y+py-(c*py-s*pz)+5*smooth((board-.3)/.35),z+pz-(s*py+c*pz)+15*smooth((board-.5)/.5)) }
    else {p.rotation.x=0;p.position.set(0,y,z+13*smooth(board))}G['fix'+i].position.set(0,y,z)}
  const g=S.bed?0:A.ghost.v,hid=S.bed?0:A.hide.v; for(const k of ['shell','accent']){const m=PM[k],f=FIL[S.fil[k][0]],gg=k=='shell'?Math.max(g,hid):hid; m.userData.u.uGhost.value=gg; const op=(f.p.opacity??1); m.transparent=op<1||gg>.01||hid>.01; m.opacity=(hid>.01?(1-hid)*op:op)*(k=='shell'?1-.3*A.clr.v*g:1); m.depthWrite=!(gg>.3||op<1); m.side=THREE.FrontSide}
  const vis=hid<.99; G.shell.visible=G.cap.visible=vis; G.switch.visible=A.btn.v>.5&&vis; const bv=A.btn.v,CW=M['accent-button-cap'],CL=M['accent-button-look-only']; CW.visible=bv>.5; CL.visible=!CW.visible; CW.position.x=-30*(1-sub(bv,.5,1)); CL.position.x=-30*sub(bv,0,.5); const cast=g<.5&&hid<.5; M.shell.castShadow=cast&&(FIL[S.fil.shell[0]].p.opacity??1)==1;
  if(SET){ // objects that stand between the camera and the case turn invisible, together with their shadows
    const d=RY.direction.set(40*A.bay.v,62,0).sub(cam.position).length()-55; // always towards the case, also after a pan
    RY.direction.normalize(); RY.origin.copy(cam.position); const d2=RY2.direction.set(94*A.bay.v,40,0).sub(cam.position).length()-55; RY2.direction.normalize(); RY2.origin.copy(cam.position); const blocks=(r,b,m)=>{const h=r.intersectBox(b,HV);return !!h&&h.distanceTo(cam.position)<m}; for(const p of SET.props){const off=p.near.containsPoint(cam.position)||blocks(RY,p.box,d)||(A.bay.v>.5&&blocks(RY2,p.box,d2)); if(off!=p.off){p.off=off;p.mats.forEach(m=>{m.colorWrite=m.depthWrite=!off});p.g.traverse(o=>{if(o.isMesh){o.userData.cs??=o.castShadow;o.castShadow=!off&&o.userData.cs}})}} }
  poseHeat(); cables.forEach(poseCable); lead.forEach(l=>poseLead(l,up,A.btn.v>.5&&vis&&(S.mode=='wiring'||l.a.v>.01||l.z.v>0),sx)) }
// ---------------- quality ----------------
const Q={draft:{pr:1,sh:0,ly:0,ao:0},standard:{pr:1.5,sh:2048,ly:1,ao:0},high:{pr:2,sh:4096,ly:1,ao:1},studio:{pr:2,sh:4096,ly:1,ao:1,pt:1}}; let comp,ptOn=false,ptWait=0; const PTMAX=320;
function setQuality(q){ S.quality=q; const c=Q[q]; endPT(); R.setPixelRatio(Math.min(devicePixelRatio,c.pr));comp?.dispose();comp=null; R.shadowMap.enabled=!!c.sh; key.castShadow=!!c.sh; if(c.sh&&key.shadow.mapSize.x!=c.sh){key.shadow.mapSize.set(c.sh,c.sh);key.shadow.map?.dispose();key.shadow.map=null} uLayer.value=c.ly; scene.traverse(o=>{if(o.material)[].concat(o.material).forEach(m=>m.needsUpdate=true)}); lastW=0; resize(); applySet(); sync(); wake() }
let lastW=0,lastH=0; function resize(){const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h||(w==lastW&&h==lastH))return;lastW=w;lastH=h;R.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();comp?.dispose();comp=null;dirty=true;if(ptOn)endPT()}
new ResizeObserver(()=>{resize();wake()}).observe(stage);
// contact shading: depth-buffer ambient occlusion, resolved with 4x MSAA colour
const AOU={big:{value:0},sd:{value:0}}; const AOFN=`varying vec2 u;uniform sampler2D tC,tD;uniform mat4 iP,P;uniform vec2 px;uniform float k,big,sd;
vec3 vp(vec2 q){vec4 c=iP*vec4(vec3(q,texture2D(tD,q).x)*2.-1.,1.);return c.xyz/c.w;}
float ao(vec2 u){float d=texture2D(tD,u).x;if(d>=1.||k<.01)return 0.;vec3 p=vp(u);vec3 r=vp(u+vec2(px.x,0.)),l=vp(u-vec2(px.x,0.)),t=vp(u+vec2(0.,px.y)),b=vp(u-vec2(0.,px.y));vec3 dx=abs(r.z-p.z)<abs(l.z-p.z)?r-p:p-l,dy=abs(t.z-p.z)<abs(b.z-p.z)?t-p:p-b;vec3 n=normalize(cross(dx,dy));
float a0=6.2832*fract(52.9829*fract(dot(gl_FragCoord.xy+sd*5.588,vec2(.06711,.00584))));vec2 sc=vec2(P[0][0],P[1][1])*.5/-p.z;float o1=0.,o2=0.;const int N=26;
for(int i=0;i<N;i++){float f=(float(i)+.5)/float(N);float a=a0+float(i)*2.39996;vec2 e=vec2(cos(a),sin(a))*f;vec3 q=vp(u+e*sc*9.)-p;float L=length(q);o1+=max(0.,dot(n,q)/(L+.001)-.09)*smoothstep(14.4,2.7,L);
if(big>0.){q=vp(u+e*f*sc*big)-p;L=length(q);o2+=max(0.,dot(n,q)/(L+.001)-.06)*smoothstep(big*1.5,big*.2,L);}}
return 1.-(1.-clamp(o1/float(N)*2.1,0.,.85))*(1.-clamp(o2/float(N)*1.9,0.,.75));}`;
const aoMat=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{tC:{value:null},tD:{value:null},iP:{value:cam.projectionMatrixInverse},P:{value:cam.projectionMatrix},px:{value:new THREE.Vector2()},k:{value:1},...AOU},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:AOFN+`
void main(){vec4 c=texture2D(tC,u);gl_FragColor=vec4(c.rgb*(1.-ao(u)*k),1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}); const aoQuad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),aoMat); aoQuad.frustumCulled=false; const aoScene=new THREE.Scene(); aoScene.add(aoQuad); const aoCam=new THREE.Camera();
function composer(){ if(comp)return; const pr=R.getPixelRatio(),w=Math.round(lastW*pr),h=Math.round(lastH*pr); comp=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,samples:4,depthTexture:new THREE.DepthTexture(w,h,THREE.UnsignedIntType)}); aoMat.uniforms.tC.value=comp.texture;aoMat.uniforms.tD.value=comp.depthTexture;aoMat.uniforms.px.value.set(1/w,1/h) }
// mirror image of the room in the desk top
let rt=null; const mc=new THREE.PerspectiveCamera(), BIAS=new THREE.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);
function mirror(seed){ if(!SET)return; const w=comp.width>>1,h=comp.height>>1; if(!rt||rt.width!=w||rt.height!=h){rt?.dispose();rt=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,samples:2,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter})}
  cam.updateMatrixWorld(); const e=cam.matrixWorld.elements; mc.position.set(cam.position.x,-cam.position.y,cam.position.z); mc.up.set(e[4],-e[5],e[6]); mc.lookAt(cam.position.x-e[8],-(cam.position.y-e[9]),cam.position.z-e[10]); mc.fov=cam.fov; mc.aspect=cam.aspect; mc.near=cam.near; mc.far=cam.far; mc.zoom=cam.zoom; mc.updateProjectionMatrix(); mc.projectionMatrix.elements[8]+=OFF.x; mc.projectionMatrix.elements[9]-=OFF.y; mc.projectionMatrixInverse.copy(mc.projectionMatrix).invert(); mc.updateMatrixWorld();
  REF.mR.value.copy(BIAS).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse); REF.sR.value=seed; REF.tR.value=null; SET.desk.visible=false; R.setRenderTarget(rt); R.render(scene,mc); SET.desk.visible=true; REF.tR.value=rt.texture; R.shadowMap.autoUpdate=false }
function renderAO(k){ composer(); AOU.big.value=SET?75:0; AOU.sd.value=0; if(SET)k=Math.max(k,.55); aoMat.uniforms.k.value=k; mirror(0); R.setRenderTarget(comp); R.render(scene,cam); R.shadowMap.autoUpdate=true; R.setRenderTarget(null); R.render(aoScene,aoCam) }
// Studio: progressive average of jittered frames. Key light sampled over a disc, sky sampled over a dome, both shadowed.
let acc=[],nS=0; const mixMat=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{...aoMat.uniforms,k:{value:0},a:{value:null},w:{value:1}},vertexShader:aoMat.vertexShader,fragmentShader:AOFN+'uniform sampler2D a;uniform float w;void main(){gl_FragColor=vec4(mix(texture2D(a,u).rgb,texture2D(tC,u).rgb*(1.-ao(u)*k),w),1.);}'});
const KEY0=key.position.clone(), KEYP=KEY0.clone(); let SET=null, ptSoft=85, ptDome=1.55, ptEnv=.3, env0=.5; 
const rich=()=>!!Q[S.quality].ao;
function shadowBox(c,a,f,w=a){Object.assign(c,{left:-w,right:w,top:a,bottom:-a,near:20,far:f});c.updateProjectionMatrix()}
const rake=new THREE.DirectionalLight('#fff6ea',0); rake.position.set(-190,-110,-230); rake.target.position.set(60,0,-36); scene.add(rake,rake.target); /* low light that shows the text below the base */
function applySet(){ endPT(); rake.intensity=S.view=='below'?4:0; const id=rich()&&!S.bed&&S.view!='below'?S.set:'plain'; if(SET){scene.remove(SET.g);SET=null} $('#stage').classList.toggle('dark',!!SETS[id]?.dark);
  if(SETS[id]){ SET=getSet(id,R,dome.shadow.camera); key.target.position.set(0,60,-150); dome.target.position.set(0,60,-150); key.shadow.radius=2.2; key.shadow.normalBias=.55; scene.add(SET.g); floor.visible=false; KEY0.copy(SET.dir).multiplyScalar(900).add(key.target.position); key.color.set(SET.key[0]); key.intensity=SET.key[1]; dome.color.set(SET.dome[0]); ptDome=SET.dome[1]; ptEnv=SET.envPt; env0=SET.env; ptSoft=SET.soft*1.6; scene.environment=SET.envTex; R.toneMappingExposure=SET.exp; shadowBox(key.shadow.camera,760,2300,1000); shadowBox(dome.shadow.camera,760,2300,1000); dome.shadow.mapSize.set(4096,4096); dome.shadow.map?.dispose(); dome.shadow.map=null; FADE0=900;FADE1=901; ctl.maxPolarAngle=1.545; ctl.maxDistance=1050 }
  else { floor.visible=true; key.target.position.set(40,60,-36); dome.target.position.set(40,50,-36); key.shadow.radius=1; key.shadow.normalBias=.35; if(dome.shadow.mapSize.x!=2048){dome.shadow.mapSize.set(2048,2048);dome.shadow.map?.dispose();dome.shadow.map=null} KEY0.copy(KEYP); key.color.set('#fff6ea'); key.intensity=3.1; dome.color.set('#eef2f6'); ptDome=1.55; ptEnv=.3; env0=.5; ptSoft=85; scene.environment=pmrem; R.toneMappingExposure=1.02; shadowBox(key.shadow.camera,260,900); shadowBox(dome.shadow.camera,230,900); FADE0=215;FADE1=292; ctl.maxPolarAngle=1.72; ctl.maxDistance=1300 }
  key.position.copy(KEY0); scene.environmentIntensity=env0; scene.traverse(o=>{if(o.material)[].concat(o.material).forEach(m=>m.needsUpdate=true)}); wake() }
function pickSet(id){ S.set=id; if(id!='plain'&&!rich())setQuality('high'); else applySet(); save(); sync() } const hal=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
function startPT(){ composer(); const mk=()=>new THREE.WebGLRenderTarget(comp.width,comp.height,{type:THREE.FloatType,depthBuffer:false}); acc.forEach(t=>t.dispose()); acc=[mk(),mk()]; nS=0; ptOn=true; dome.visible=true; dome.intensity=ptDome; scene.environmentIntensity=ptEnv; scene.traverse(o=>{if(o.isMesh&&o.material.isMeshStandardMaterial)o.material.needsUpdate=true}) }
function samplePT(){ const i=nS+1; const r=Math.sqrt(hal(i,2))*ptSoft,t=hal(i,3)*6.2832; key.position.copy(KEY0).add(new THREE.Vector3(r*Math.cos(t),r*Math.sin(t)*.6,-r*Math.cos(t)*.5)); const z=Math.sqrt(1-hal(i,5)*.97),ph=hal(i,7)*6.2832,q=Math.sqrt(1-z*z); {const D=SET?950:420,T=dome.target.position;dome.position.set(T.x+D*q*Math.cos(ph),T.y+D*z,T.z+D*q*Math.sin(ph))}
  // in a room, sample a small lens as well: sharp at the case, soft behind it
  let ox=0,oy=0; const cp=cam.position.clone(); if(SET){const td=cp.distanceTo(ctl.target),lr=Math.sqrt(hal(i,11))*3.6*Math.min(1,(td/480)**2),la=hal(i,13)*6.2832,dx=lr*Math.cos(la),dy=lr*Math.sin(la),e=cam.matrixWorld.elements,D=Math.max(50,td-Math.min(38,td*.08)),pxmm=comp.height/(2*Math.tan(cam.fov*Math.PI/360)*D); cam.position.addScaledVector(new THREE.Vector3(e[0],e[1],e[2]),dx).addScaledVector(new THREE.Vector3(e[4],e[5],e[6]),dy); cam.updateMatrixWorld(); ox=-dx*pxmm; oy=dy*pxmm}
  cam.setViewOffset(comp.width,comp.height,ox+hal(i,2)-.5,oy+hal(i,3)-.5,comp.width,comp.height); AOU.big.value=SET?75:0; mirror(i); R.setRenderTarget(comp); R.render(scene,cam); R.shadowMap.autoUpdate=true; cam.clearViewOffset(); cam.position.copy(cp); cam.updateMatrixWorld(); mixMat.uniforms.a.value=acc[0].texture;aoMat.uniforms.tC.value=comp.texture;mixMat.uniforms.k.value=SET?.6:0;AOU.sd.value=i;mixMat.uniforms.w.value=1/i; aoQuad.material=mixMat; R.setRenderTarget(acc[1]); R.render(aoScene,aoCam); acc.reverse(); aoQuad.material=aoMat; aoMat.uniforms.tC.value=acc[0].texture; aoMat.uniforms.k.value=0; R.setRenderTarget(null); if(i>5)R.render(aoScene,aoCam); aoMat.uniforms.tC.value=comp.texture; nS=i }
function endPT(){ if(!ptOn)return; ptOn=false; key.position.copy(KEY0); dome.visible=false; scene.environmentIntensity=env0; $('#samples').hidden=true; scene.traverse(o=>{if(o.isMesh&&o.material.isMeshStandardMaterial)o.material.needsUpdate=true}); dirty=true }
let dirty=true, raf=0, last=0, idle=0; let inLoop=false; function wake(){dirty=true;ptWait=0;if(!raf&&!inLoop){last=performance.now();raf=requestAnimationFrame(loop)}}
ctl.addEventListener('change',()=>{if(ptOn)endPT();wake()});
// ---------------- power ----------------
// As on a real Pi 4: red = 5 V present, green = activity. After a shutdown red stays lit, because the button does not cut the 5 V supply.
const PW={run:true,t:0,seen:[false,false],clock:0};
const plugged=i=>cables.some(c=>c.kind=='usbc'&&c.pi==i+1&&c.a.v>.97);
const leadsOn=()=>S.button&&lead.every(l=>l.a.v>.97);
function lights(){ let any=false; LED.forEach((L,i)=>{ const p=plugged(i); if(p&&!PW.seen[i]){if(!PW.seen[1-i])PW.run=true;L.t=now} PW.seen[i]=p; const age=now-(L.t??0), since=now-PW.t, up=clamp(age/.25); const w=REDUCED?0:Math.sin(now*2.1+i*.5); let red=0,grn=0;
    if(p){any=true; red=up*(PW.run?.86+.14*w:.5); const flick=REDUCED?.5:.5+.5*Math.sin(now*17+i*2)*Math.sin(now*6.3+i); const start=Math.max(PW.t,L.t??0), busy=1-smooth((now-start-2.4)/1.6); if(PW.run)grn=age>.35?(.3+.12*w)*(1-busy)+busy*(flick>.45?.95:.12):0; else if(since<1.5)grn=REDUCED?0:(Math.sin(since*21)>0?.9:.05)}
    L.r.emissiveIntensity=2.4*red; L.g.emissiveIntensity=2.4*grn; L.r.color.set(red>.02?'#e2574a':'#7c4a46'); L.g.color.set(grn>.02?'#48d06a':'#4c6b54'); L.hr.material.opacity=.8*red; L.hg.material.opacity=.8*grn; L.hr.visible=red>.01; L.hg.visible=grn>.01 }); return any&&!S.bed&&(A.ghost.v>.1||A.hide.v>.1||A.lift.v>.1||(FIL[S.fil.shell[0]].p.opacity??1)<1) }
function say(t){S.msg=t;sync()}
function actuate(){ if(!leadsOn())return say('The button wires are not connected. Open Button wiring to connect them.'); if(!plugged(0)&&!plugged(1))return say('No power. Plug in Power, USB-C first.');
  PW.run=!PW.run; PW.t=now; say(PW.run?'Both Pis wake up. Green shows activity.':'Both Pis shut down. Red stays on: USB-C still supplies 5 V.') }
let ledLive=false, heatLive=false, wasBusy=false;
function frame(dt){ now+=dt; const busy=live.size>0; if(busy&&ptOn)endPT(); step(); runTQ(); swapStep(); {const z=1-(1-(innerWidth>=1080?clamp((lastW-388)/760,.55,1):1))*A.z.v, hv=S.bed?0:smooth(A.heat.v), ph=innerWidth<=760, z2=z*(ph?1-.08*hv:1), sx=ph?0:-180*hv*(1-A.z.v)/lastW, sy=ph?136*hv/lastH:0; if(z2!=cam.zoom||sx!=OFF.x||sy!=OFF.y){cam.zoom=z2;OFF.x=sx;OFF.y=sy;cam.updateProjectionMatrix();dirty=true}} const cm=camStep(); const moved=ctl.update(); ledLive=lights()&&!REDUCED; PW.clock+=dt; heatLive=S.heat&&!S.bed&&!REDUCED; if(heatLive&&!Q[S.quality].pt)uT.value+=dt; const tick=(ledLive&&PW.clock>.045||heatLive&&PW.clock>.03)&&!ptOn&&!Q[S.quality].pt; const still=!(busy||cm||moved||dirty); if(!still||tick){ PW.clock=0; if(still)R.shadowMap.autoUpdate=false; if(ptOn)endPT(); pose(); if(Q[S.quality].ao)renderAO(S.bed?1:1-Math.max(A.ghost.v,A.hide.v));else R.render(scene,cam); R.shadowMap.autoUpdate=true; drawLabels(); dirty=false; if(!still){idle=0; ptWait=0} } else idle+=dt;
  if(!busy&&endAt&&now>endAt){endAt=0;sync()}
  if(wasBusy&&!live.size||moved&&!busy)HOV.again?.(); wasBusy=live.size>0;
  if(Q[S.quality].pt&&!busy&&!moved){ptWait+=dt;if(!ptOn&&ptWait>.35)startPT();if(ptOn&&nS<PTMAX){samplePT();const n=nS;$('#samples').hidden=false;$('#samples').textContent=n<PTMAX?`Studio render ${n} / ${PTMAX}`:'Studio render done'}} }
function loop(t){ raf=0; const dt=clamp((t-last)/1000,.001,.05); last=t; inLoop=true; try{frame(dt)}finally{inLoop=false} if(live.size||TQ.length||idle<.6||((ledLive||heatLive)&&!Q[S.quality].pt)||(Q[S.quality].pt&&!(ptOn&&nS>=PTMAX))||endAt)raf=requestAnimationFrame(loop) }
// ---------------- labels ----------------
const LB=[]; const svg=$('#leaders'); function mk(t,p,kind,cond){const d=document.createElement('div');d.className='lab';d.textContent=t;$('#labels').append(d);const l=document.createElementNS('http://www.w3.org/2000/svg','path');svg.append(l);const c=document.createElementNS('http://www.w3.org/2000/svg','circle');c.setAttribute('r',2.5);svg.append(c);LB.push({d,l,c,p,p0:p.clone(),kind,cond})}
for(const c of cables){ if(/b$/.test(c.kind))continue; const two=/usb[23]/.test(c.kind); const n=`Pi ${c.pi}  ${c.label}${two?' ×2':''}`; mk(n,c.m.clone().addScaledVector(c.f,-9),c.where,()=>c.a.v>.97&&(c.where=='rear'?(cam.position.x>120&&(cam.position.z>0)==(c.pi==1)):(cam.position.z>0)==(c.pi==1))) }
lead.forEach(l=>mk(`Pi ${l.pi}  pin ${l.pin} (${l.pin==5?'GPIO3':'GND'}) to switch ${l.pi*3-2+(l.pin==5?1:0)}`,v3(l.tail),'lead',()=>S.button&&l.a.v>.97&&cam.position.z>0&&(S.view=='button'||S.keep||l.pin==5)));
function drawLabels(){ const W=lastW,H=lastH; const show=S.labels&&S.mode=='wiring'&&!S.bed; const act=LB.filter(o=>{const on=show&&o.cond()&&(S.view!='button'||o.kind=='lead');o.d.style.display=on?'':'none';o.l.style.display=o.c.style.display=on?'':'none';return on}).map(o=>{const q=o.p.clone().add(root.position).project(cam);return{o,x:(q.x+1)/2*W,y:(1-q.y)/2*H}}); const box=G.base.children[0]; 
  const col=(k,side)=>{const l=act.filter(a=>a.o.kind==k).sort((a,b)=>side=='down'?b.x-a.x:a.y-b.y);return l};
  const put=(a,x,y,al)=>{const w=a.o.w??=a.o.d.offsetWidth;const X=al=='r'?x:x-w; const sx=document.body.classList.contains('set')&&innerWidth>=1080?194:0, fx=clamp(X,8+sx,W-w-8-sx);a.o.d.style.transform=`translate(${fx}px,${y-12}px)`;const ex=al=='r'?fx-4:fx+w+4;a.o.l.setAttribute('d',`M${a.x} ${a.y}L${ex+(al=='r'?-14:14)} ${y}L${ex} ${y}`);a.o.c.setAttribute('cx',a.x);a.o.c.setAttribute('cy',a.y)};
  const edge=new THREE.Box3(new THREE.Vector3(-51,0,-39),new THREE.Vector3(52+BAYL*A.bay.v,125+dz,39)); let mnx=1e9,mxx=-1e9,mny=1e9,mxy=-1e9; for(let i=0;i<8;i++){const q=new THREE.Vector3(i&1?edge.max.x:edge.min.x,i&2?edge.max.y:edge.min.y,i&4?edge.max.z:edge.min.z).project(cam);const x=(q.x+1)/2*W,y=(1-q.y)/2*H;mnx=Math.min(mnx,x);mxx=Math.max(mxx,x);mny=Math.min(mny,y);mxy=Math.max(mxy,y)}
  let yy=-1e9; col('lead','x').forEach(a=>{yy=Math.max(yy+26,Math.max(20,mny-34));put(a,Math.max(mnx-24,190),yy,'l')});
  yy=-1e9; const bt=col('bottom','x').sort((a,b)=>a.x-b.x); bt.forEach((a,i)=>{yy=Math.max(yy+27,(mny+mxy)/2+i*4);put(a,Math.max(mnx-24,150),yy,'l')});
  yy=-1e9; col('rear','x').forEach(a=>{yy=Math.max(yy+28,Math.min(a.y-70,mny+30));put(a,Math.min(mxx+30,W-150),yy,'r')}) }
// ---------------- UI ----------------
const btn=(t,on,f,cls='')=>{const b=document.createElement('button');b.textContent=t;b.className=cls;b.setAttribute('aria-pressed',!!on);b.onclick=f;return b};
function paint(fil){for(const k in PARTS){const [f,c]=fil[k],m=PM[k],F=FIL[f];Object.assign(m,{roughness:.5,metalness:0,clearcoat:0,clearcoatRoughness:.3},F.p);m.opacity=F.p.opacity??1;m.transparent=m.opacity<1;m.color.set(c);m.userData.u.uWood.value=F.wood||0;m.needsUpdate=true} $$('#parts i').forEach(i=>i.style.background=fil[i.parentElement.dataset.p][1]); document.documentElement.style.setProperty('--acc',fil.accent[1]); wake()}
function applyFil(){paint(S.fil);save()}
const peek=(b,f)=>{b.onpointerenter=e=>{if(e.pointerType=='mouse')paint(f())};b.onfocus=()=>{if(b.matches(':focus-visible'))paint(f())};b.onpointerleave=b.onblur=()=>paint(S.fil);return b}; /* preview a theme or color while the pointer is on it */
const swatch=p=>{const s=document.createElement('span');s.className='sw';for(const k of ['shell','base','accent']){const i=document.createElement('i');i.style.background=p[k][1];s.append(i)}return s};
const grams=k=>{const f=FIL[S.fil[k][0]];return Object.entries({...GEOM.parts,...GEOM.hull[hullKey(S.tall,S.lock,S.bay?S.depth:'')],...(S.bay?{gate:GEOM.gate[S.gate]}:{}),...GEOM.mount[S.mount]}).filter(([n])=>PARTS[k].k.test(n)&&n!=(S.ref?'base0':'base')&&n!=(S.button?'accent-button-look-only':'accent-button-cap')).reduce((s,[,o])=>s+o.cm3,0)*f.rho};
// ---------------- print bed ----------------
const BED=makeBed(), BG0={}; scene.add(BED.G); let back=null;
const bedGeo=n=>{ const k=hullKey(S.tall,S.lock,S.bay?S.depth:''); if(n=='shell'||n=='base'){ if(n=='base'&&!S.ref)n='base0'; if(!BG0[k+n]){const g=hull(k,n).clone();g.setAttribute('position',new THREE.BufferAttribute(hull(k,n).userData.b.slice(),3));g.userData={};BG0[k+n]=g} return BG0[k+n] } // own copy: the model geometry moves in animations
  const o=n=='exit'?GEOM.gate[S.gate]:n=='button'?GEOM.parts[S.button?'accent-button-cap':'accent-button-look-only']:n=='sled'?GEOM.mount[S.mount]['sled-1']:n=='cap'?GEOM.mount.snap['cap-1']:GEOM.test[n.slice(5)], id=n+(n=='exit'?S.gate:n=='button'?S.button:n=='sled'?S.mount:''); return BG0[id]??=load(o) };
function setBed(on){ if(on==!!S.bed)return; S.msg=''; if(on)back={p:cam.position.clone(),t:ctl.target.clone(),v:S.view}; S.bed=on; document.body.classList.toggle('bed',on); root.visible=!on; BED.G.visible=on; applySet(); live.delete(camA); camA.v=1;
  if(on){view('bed');live.delete(camA);camA.v=1;cam.position.copy(c1.p);ctl.target.copy(c1.t)} else {cam.position.copy(back.p);ctl.target.copy(back.t);S.view=back.v} $('aside').scrollTop=0; sync(); wake() }
function setPlate(p){ S.plate=p; sync(); wake() }
function syncBed(){ const on=!!S.bed; $('#bed').setAttribute('aria-pressed',on); for(const i of ['#plates','#bom'])$(i).hidden=!on; for(const i of ['#views','#setting'])$(i).hidden=on; if(!on)return; $('#wire').hidden=true;
  if(BED.show(S.ref+plateKey(S,S.plate)+(S.plate==3?S.button:''),plateItems(S,S.plate,bedGeo,PM)))wake();
  $$('[data-plate]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.plate==S.plate)); const t=p=>TIMES[plateKey(S,p)], T=t(S.plate);
  $('#platetime').textContent=`${hm(T[0])}, ${Math.round(T[1])} g`; $('#platenote').textContent=['','Print this first. The plate checks the hole positions, screw fit, port positions and sled groove.'+(S.lock=='slide'?' The other two parts test the slide lock: slide the clip onto the base, with both arrows in the same direction.':''),'The shell prints with its roof on the bed. No supports.','The base has a 5 mm brim. Remove it after printing. No supports.',S.mount=='snap'?'Two sleds and two board caps. Print the caps with 100% infill.':'Two sleds, flat on the bed. No supports.'][S.plate]+' The file has the settings for a P1S with PCTG. Bambu Studio can ask if you trust the site. Select Yes to open the file.';
  const key=plateKey(S,S.plate), url=plateURL(key), op=openURL(url), dl=$('#dl'); dl.href=url; dl.title=plateFile(key); dl.lastChild.textContent=`Download plate ${S.plate}`; $('#open').hidden=!op; if(op)$('#open').href=op; $('#open').title='Open this plate in Bambu Studio on this computer';
  const L=partsList(S), sum=[2,3,4].map(t), el=(t,x,c)=>{const e=document.createElement(t);if(x!=null)e.textContent=x;if(c)e.className=c;return e}, link=o=>{const a=el('a',o.f);a.href=o.url;return a};
  $('#bomtot').textContent=`Plates 2 to 4: ${hm(sum.reduce((s,v)=>s+v[0],0))}, ${Math.round(sum.reduce((s,v)=>s+v[1],0))} g. Bambu Studio estimate for a P1S with PCTG, 0.2 mm layers.`;
  $$('[data-list]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.list==S.list)); const u=el('ul');
  if(S.list=='print')for(const p of L.print){const li=el('li'),i=el('i'),s=el('span'),a=link(p),q=el('b');i.style.background=S.fil[p.fil][1];a.textContent=p.n;a.title=p.f;s.append(a);q.append(el('em',`plate ${p.plate}`),`× ${p.q}`);li.append(i,s,q);u.append(li)}
  else for(const [n,q] of L.buy){const li=el('li');li.append(el('i',null,'dot'),el('span',n),el('b',`× ${q}`));u.append(li)}
  const kids=[u]; if(S.list=='print'&&L.project){const p=el('p'),a=link(L.project);a.textContent='All plates in one project';a.title=L.project.f;p.append(a,S.button?', with the look-only button.':'.');kids.push(p)} $('#list').replaceChildren(...kids) }
function sync(){ if(S.bed!==undefined)syncBed();
  $$('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',!S.bed&&b.dataset.mode==S.mode)); $$('[data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view==S.view)); $$('[data-shell]').forEach(b=>{b.setAttribute('aria-pressed',b.dataset.shell==S.shell);b.disabled=S.mode=='explode'}); $$('[data-q]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.q==S.quality)); $$('[data-btn]').forEach(b=>b.setAttribute('aria-pressed',(b.dataset.btn=='1')==S.button));
  $$('[data-tall]').forEach(b=>b.setAttribute('aria-pressed',(b.dataset.tall=='1')==S.tall)); $('#dims').textContent=`${caseL()} × 78 × ${S.tall?125:117} mm, fanless`; $('#tallnote').textContent=S.tall?'Tall. Bottom cables bend at 16 to 17 mm radius. Easier on stiff cables.':'Compact. Bottom cables bend at 8 to 10 mm radius. Use thin, flexible cables.';
  $$('[data-mount]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mount==S.mount)); $('#mountnote').textContent={screws:'Four M2.5 × 8 mm screws hold each board. This is the strongest mount, and it comes apart cleanly.',rivets:'Four Essentra SR-2655 nylon rivets hold each board. Push the center pin to lock it. Pull the pin to release it.',snap:'Nothing to buy for the boards. Two pins only locate the board. Lips behind the board take the push of the plugs, two hooks hold the lower edge, and a printed cap snaps over the top edge.'}[S.mount];
  const nb=S.mount=='screws'?8:0, ns=S.lock=='slide'?0:S.bay?4:2; $('#buy').textContent=`Screws to buy: ${nb+ns?`${nb+ns} (${[nb&&'8 for the boards',ns&&ns+' for the shell'].filter(Boolean).join(', ')})`:'none'}.${S.mount=='rivets'?' Rivets to buy: 8.':''}${S.mount=='screws'?'':' This mount is not tested in print yet.'}`;
  $$('[data-lock]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.lock==S.lock)); $('#locknote').textContent=S.lock=='slide'?'No screws. Put the shell down 3.5 mm behind its final position. Push it forward until it clicks. Hidden rails pull the walls in as it moves, so they end flush with the base. To open it, push it back firmly and lift it. This lock is not tested in print yet.':`${S.bay?'Two M2.5 × 8 mm screws on each side hold':'One M2.5 × 8 mm screw on each side holds'} the shell.`;
  $$('[data-bay]').forEach(b=>b.setAttribute('aria-pressed',(b.dataset.bay=='1')==S.bay)); $$('[data-gate],[data-depth]').forEach(b=>b.disabled=!S.bay); $$('[data-gate]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.gate==S.gate)); $('[data-view=exit]').hidden=!S.bay;
  $$('[data-ref]').forEach(b=>b.setAttribute('aria-pressed',(b.dataset.ref=='1')==S.ref)); $$('[data-look]').forEach(b=>{b.setAttribute('aria-pressed',b.dataset.look==S.view);b.disabled=!S.ref||!!S.bed}); $('#refnote').textContent=S.ref?'Stronger lock springs, cable post and tower feet. Lips behind the boards take the pull when you unplug USB or Ethernet. Numbered board positions, funnels for the sleds, a holder for two spare microSD cards and seats for rubber feet.'+(S.lock=='slide'?' Arrows at the front show only while the shell is unlocked.':''):'The first version, only to compare. The print files have the refined base.';
  $$('[data-depth]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.depth==S.depth));
  $('#exitnote').textContent=S.gate=='server'?'Six places in one row: two power, two Ethernet, two spare.':'Six slots, three cables high, for all 18 cables.';
  $('#baynote').textContent=S.bay?'A longer case hides all plugs and bends. The cables leave through one exit.':'Plugs and cables stay visible behind the case.'; $('#depthnote').textContent=S.depth=='short'?'For all bottom cables and slim Ethernet cables: 3.6 mm thick or less, with short plugs. No space for USB plugs.':'For all cables, also USB and standard Ethernet cables.';
  syncHeat(); $('#wire').hidden=S.mode!='wiring'||!!S.bed; $$('#wire input[data-c]').forEach(i=>{i.checked=!!S.on[i.dataset.c];if(i.dataset.c=='lead')i.parentElement.style.visibility=S.button?'':'hidden'}); $('#lab').checked=S.labels;
  const t=S.bed?'Bambu Lab P1S, 256 × 256 mm textured PEI plate':{closed:S.held?'Click the case to close it. Click a port to connect a cable.':TOUCH?'Drag to rotate. Tap the case to open it.':'Drag to rotate. Click the case to open it.',explode:'Click any part to close the case.',wiring:S.bay?'All cables leave through the exit at the rear.':'Bottom cables leave through the open space under the USB ports.'}[S.mode]; status(S.msg||t);
  $('#btnnote').textContent=S.button?'One press shuts down both Pis safely. Press again to wake them. Each Pi has its own pair of wires, so the two boards stay electrically separate.':'Same face, no switch and no wires. It presses into the same shell. To upgrade later, push it out from inside and fit the switch. You then print only the small cap.'; $('[data-view=button]').disabled=!S.button; $$('[data-set]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.set==(rich()?S.set:'plain')));
  const P=$('#parts');P.replaceChildren(...Object.entries(PARTS).filter(([k])=>k!='cap'||S.mount=='snap').map(([k,o])=>{const b=btn(k=='cap'?'Caps':o.n,k==S.part,()=>{S.part=k;sync()});const i=document.createElement('i');i.style.background=S.fil[k][1];b.dataset.p=k;b.prepend(i);return b}));
  const [f,c]=S.fil[S.part]; const sel=$('#fil');sel.value=f; $('#cols').replaceChildren(...COL.map(([n,h])=>{const b=btn('',h==c,()=>{S.fil[S.part][1]=h;S.pre='';applyFil();sync()});b.style.background=h;peek(b,()=>({...S.fil,[S.part]:[S.fil[S.part][0],h]}));b.title=n;b.setAttribute('aria-label',n);return b})); $('#pick').value=c;
  $('#pre').replaceChildren(...Object.entries(PRE).map(([n,p])=>{const b=peek(btn(n,n==S.pre,()=>{S.fil=structuredClone(p);S.pre=n;applyFil();sync()}),()=>p);b.prepend(swatch(p));return b}));
  const F=FIL[f], cap=S.part=='cap', bad=!F.warm&&S.part!='accent', nw=$('#warn'); nw.hidden=!bad; nw.className='bad'; nw.textContent=!bad?'':cap?'Light use only. PCTG is safer here.':`Preview only. Do not print this part in ${F.name}.`;
  $('#matnote').textContent=cap?(F.warm?'The caps reach about 46 °C at 3 W per Pi and about 61 °C at full load, in a 25 °C room. ':`The caps reach about 46 °C at 3 W per Pi in a 25 °C room, and ${F.name} softens at ${F.soft}. At full load or in a hot room, they reach 57 to 65 °C and can bend. `)+(F.warm?`${F.name} softens at ${F.soft}. Values are calculated.`:'Values are calculated.'):F.warm?`Suitable for this part. ${F.name} softens at ${F.soft}, depending on load.`:S.part=='accent'?`Usable here. ${F.name} softens at ${F.soft}.`:`${F.name} softens at ${F.soft}, and this part is warm.`;
  $('#mass').textContent=`${Math.round(grams(S.part))} g this part, ${Math.round(Object.keys(PARTS).reduce((s,k)=>s+grams(k),0))} g total, solid`;
  for(const d of $$('.dd')){ const v=d.querySelector('.v'), on=d.querySelector('.menu [aria-pressed=true]:not([hidden])'); if(d.id=='dd-shell'&&S.held)v.textContent='Raised';else if(d.id=='dd-pre')v.replaceChildren(swatch(S.fil),S.pre||'Custom');else v.textContent=on?on.textContent:'Free' } $('#dd-shell .tr').disabled=S.mode=='explode'; }
// ---------------- heat view ----------------
function setHeat(on){ if(S.bed)setBed(false); if(on==S.heat)return; S.heat=on; tween(A.heat,on?1:0,0,.7,smooth);
  if(on&&S.mode=='closed'&&S.shell=='solid'){S.heatShell=true;setShell('ghost')} else if(!on&&S.heatShell&&S.mode=='closed'&&S.shell=='ghost')setShell('solid'); if(!on)S.heatShell=false; sync(); wake() }
function setLoad(i){ if(i==S.load)return; S.load=i; tween(A.lv,i,0,1.1,smooth); sync() }
$('#hbar').style.background=barCSS; $('#hload').replaceChildren(...LEVELS.map((l,i)=>{const b=btn(l.n,i==1,()=>setLoad(i));b.type='button';b.dataset.load=i;return b}));
function syncHeat(){ const on=S.heat&&!S.bed; document.body.classList.toggle('heat',on); $('#heat').hidden=!on; $('#heatb').setAttribute('aria-pressed',on); if(!on)return; const l=LEVELS[S.load], f=l.flow;
  $$('[data-load]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.load==S.load));
  $('#hrows').replaceChildren(...[['Processor',l.chip],['Circuit board',l.board[1]],['Board cap',l.cap],['Sled',l.sled[1]],['Roof air',l.air],['Shell wall',l.shell[1]],['Base',l.base]].map(([n,t])=>{const r=document.createElement('div'),i=document.createElement('i'),a=document.createElement('span'),b=document.createElement('b');i.style.background=heatCSS(t);a.textContent=n;b.textContent=t+' °C';r.append(i,a,b);return r}));
  const P=v=>Math.round(v*100); $('#hflow').replaceChildren(...[['Air',f.air,'air'],['Shell',f.shell,'sh'],['Cables',f.cables,'ca']].map(([n,v,c])=>{const d=document.createElement('div');d.className=c;d.style.flexGrow=v;d.textContent=c=='ca'?P(v)+'%':`${n} ${P(v)}%`;d.title=`${n}: ${P(v)}%`;return d}));
  $('#hnote').textContent=`Hottest point of each part, both Pis at ${l.w} W in a 25 °C room. Calculated, not measured.` }
// ---------------- menus, settings drawer, tooltips ----------------
for(const d of $$('.dd')){ const t=d.querySelector('.tr'), m=d.querySelector('.menu'), items=()=>[...m.querySelectorAll('button')].filter(b=>!b.disabled&&!b.hidden);
  m.addEventListener('beforetoggle',e=>{ if(e.newState!='open')return; const r=t.getBoundingClientRect(); m.style.width=m.id=='m-view'?`${r.right-$('aside').getBoundingClientRect().left-16}px`:`${Math.max(r.width,184)}px`; requestAnimationFrame(()=>{ const h=m.offsetHeight,w=m.offsetWidth,up=r.bottom+5+h>innerHeight-8&&r.top-5-h>8; m.classList.toggle('up',up); m.style.left=clamp(r.right-w,8,innerWidth-w-8)+'px'; m.style.top=(up?r.top-5-h:Math.min(r.bottom+5,innerHeight-h-8))+'px' }) });
  m.addEventListener('toggle',e=>{ const on=e.newState=='open'; t.setAttribute('aria-expanded',on); if(on)(m.querySelector('[aria-pressed=true]:not(:disabled)')??items()[0])?.focus({preventScroll:true}); else if(d.id=='dd-pre')paint(S.fil) });
  m.addEventListener('click',e=>{ if(e.target.closest('button')){m.hidePopover();t.focus({preventScroll:true})} });
  m.addEventListener('keydown',e=>{ const l=items(), i=l.indexOf(document.activeElement), k={ArrowDown:1,ArrowRight:1,ArrowUp:-1,ArrowLeft:-1}[e.key]; const n=k?l[(i+k+l.length)%l.length]:e.key=='Home'?l[0]:e.key=='End'?l.at(-1):null; if(n){e.preventDefault();n.focus()} else if(e.key=='Tab')m.hidePopover() });
  t.addEventListener('keydown',e=>{ if(e.key=='ArrowDown'||e.key=='ArrowUp'){e.preventDefault();m.showPopover()} }) }
let tipOff=()=>{};
function openSet(on){ tipOff(); const p=$('#set'), g=$('#gear'); if(on==p.matches(':popover-open'))return; if(on){p.showPopover();if(innerWidth<=760)scrollTo({top:0,behavior:REDUCED?'auto':'smooth'});$('#close').focus({preventScroll:true})}else{p.hidePopover();if(p.contains(document.activeElement)||document.activeElement==document.body)g.focus({preventScroll:true})} g.setAttribute('aria-expanded',on); document.body.classList.toggle('set',on); tween(A.z,on?1:0,0,.42,x=>1-(1-x)**3) }
$('#gear').onclick=()=>openSet(!$('#set').matches(':popover-open')); $('#close').onclick=()=>openSet(false);
{ const T=$('#tip'); let at=null,off=0; const hide=()=>{clearTimeout(off);at=null;if(T.matches(':popover-open'))T.hidePopover()}; tipOff=hide; const later=()=>{clearTimeout(off);off=setTimeout(hide,140)};
  const show=b=>{ clearTimeout(off); if(at==b)return; at=b; T.textContent=$('#'+b.dataset.tip).textContent; if(T.matches(':popover-open'))T.hidePopover(); T.showPopover(); const r=b.getBoundingClientRect(),w=T.offsetWidth,h=T.offsetHeight; const edge=b.closest('aside,#set').getBoundingClientRect().right, right=edge+10+w<innerWidth-8; /* beside the panel, so that it covers no controls */ T.style.left=(right?edge+10:clamp(r.left+r.width/2-w/2,8,innerWidth-w-8))+'px'; T.style.top=clamp(right?r.top+r.height/2-h/2:r.top-h-8<8?r.bottom+8:r.top-h-8,8,innerHeight-h-8)+'px' };
  $$('.info').forEach(b=>{ b.onpointerenter=e=>{if(e.pointerType=='mouse')show(b)}; b.onpointerleave=e=>{if(e.pointerType=='mouse')later()}; b.onfocus=()=>{if(b.matches(':focus-visible'))show(b)}; b.onblur=hide; b.onclick=()=>show(b) }); T.onpointerenter=()=>clearTimeout(off); T.onpointerleave=later; $('aside').addEventListener('scroll',hide); $('#set').addEventListener('scroll',hide);
  addEventListener('pointerdown',e=>{if(at&&!T.contains(e.target)&&!e.target.closest?.('.info'))hide()}); addEventListener('keydown',e=>{ if(e.key!='Escape')return; if(at)hide(); else if(!$('.menu:popover-open'))openSet(false) }) }
$('#fil').replaceChildren(...Object.entries(FIL).map(([k,f])=>{const o=document.createElement('option');o.value=k;o.textContent=f.name;return o})); $('#fil').onchange=e=>{S.fil[S.part][0]=e.target.value;S.pre='';applyFil();sync()}; $('#pick').oninput=e=>{S.fil[S.part][1]=e.target.value;S.pre='';applyFil();$$('#parts i').forEach((i,j)=>i.style.background=S.fil[i.parentElement.dataset.p][1])}; $('#pick').onchange=()=>sync();
$$('[data-mode]').forEach(b=>b.onclick=()=>{const m=b.dataset.mode;if(S.bed){setBed(false);if(m==S.mode)return}setMode(m)}); $('#bed').onclick=()=>setBed(!S.bed); $('#heatb').onclick=()=>setHeat(!S.heat||!!S.bed); $$('[data-list]').forEach(b=>b.onclick=()=>{S.list=b.dataset.list;sync()}); $$('[data-plate]').forEach(b=>b.onclick=()=>setPlate(+b.dataset.plate)); $$('[data-view]').forEach(b=>b.onclick=()=>{if(b.dataset.view=='mount'&&S.mode=='closed'&&S.shell=='solid')setShell('off');b.dataset.view=='button'?buttonView():view(b.dataset.view)}); $$('[data-shell]').forEach(b=>b.onclick=()=>{S.off=b.dataset.shell=='off';setShell(b.dataset.shell)}); $$('[data-q]').forEach(b=>b.onclick=()=>{setQuality(b.dataset.q);save()});
function setRef(on){ if(on==S.ref)return; S.ref=on; hAt=-1; if(!on&&/marks|below/.test(S.view))view('front'); sync(); wake() }
function look(n){ if(n=='marks'&&S.mode!='explode'){S.off=true;setShell('off')} view(n) }
$$('[data-ref]').forEach(b=>b.onclick=()=>setRef(b.dataset.ref=='1')); $$('[data-look]').forEach(b=>b.onclick=()=>look(b.dataset.look));
function setButton(on){ if(on==S.button)return; S.button=on; let t=0; lead.forEach(l=>halt(l.a)); if(!on){const l=lead.filter(l=>l.a.v>0); l.forEach((l,i)=>tween(l.a,0,i*.08,.7)); if(l.length)t=.95; if(S.view=='button')view('front',0,1.3)} tween(A.btn,on?1:0,t,1.5); if(on&&S.mode=='wiring'&&S.on.lead)lead.forEach((l,i)=>tween(l.a,1,1.6+i*.15,1.1)); save(); sync() }
function setTall(on){ if(on==S.tall)return; S.tall=on; tween(A.h,on?1:0,0,.9,smooth); save(); sync() }
$$('[data-mount]').forEach(b=>b.onclick=()=>setMount(b.dataset.mount)); $$('[data-tall]').forEach(b=>b.onclick=()=>setTall(b.dataset.tall=='1')); $$('[data-btn]').forEach(b=>b.onclick=()=>setButton(b.dataset.btn=='1')); $$('[data-set]').forEach(b=>b.onclick=()=>pickSet(b.dataset.set));
$$('#wire input[data-c]').forEach(i=>i.onchange=()=>setCables({...S.on,[i.dataset.c]:i.checked})); $('#lab').onchange=e=>{S.labels=e.target.checked;wake()};
$('#server').onclick=()=>pick(['usbc','eth','lead'],'server'); $('#allc').onclick=()=>pick(Object.keys(S.on),'all'); function pick(l,p){setCables(Object.fromEntries(l.map(k=>[k,1])),p)}
$$('[data-lock]').forEach(b=>b.onclick=()=>setLock(b.dataset.lock)); $$('[data-bay]').forEach(b=>b.onclick=()=>setBay(b.dataset.bay=='1')); $$('[data-gate]').forEach(b=>b.onclick=()=>setGate(b.dataset.gate)); $$('[data-depth]').forEach(b=>b.onclick=()=>setDepth(b.dataset.depth));
let held=false;
{ // press the button: follows the finger, snaps at the switch point, springs back
  const rc=new THREE.Raycaster(), el=R.domElement; const hit=e=>{const b=el.getBoundingClientRect();if(S.bed||e.target!==el||!G.cap.visible)return false;rc.setFromCamera(new THREE.Vector2((e.clientX-b.left)/b.width*2-1,1-(e.clientY-b.top)/b.height*2),cam);const cap=S.button?M['accent-button-cap']:M['accent-button-look-only'];const l=A.ghost.v>.5||A.hide.v>.5?[cap]:[cap,M.shell];return rc.intersectObjects(l)[0]?.object==cap};
  const down=x=>x<.55?.62*smooth(x/.55):x<.7?.62+.38*((x-.55)/.15)**2:1-.05*Math.sin((x-.7)/.3*Math.PI); // travel, click, stop
  const back=x=>x<.45?smooth(x/.45):1+.10*Math.sin((x-.45)/.55*Math.PI*2)*(1-x)*2; let t0=0;
  const release=()=>{if(!held)return;held=false;ctl.enabled=true;const w=Math.max(0,.2-(performance.now()-t0)/1000);setTimeout(()=>tween(A.press,0,0,.26,back),w*1000)};
  stage.addEventListener('pointerdown',e=>{if(e.button||!hit(e))return;e.stopPropagation();e.preventDefault();if(!S.button)return say('This is the look-only button. Choose Working to use it.');held=true;t0=performance.now();ctl.enabled=false;tween(A.press,1,0,.15,down);setTimeout(actuate,110)},true);
  addEventListener('pointerup',release); addEventListener('pointercancel',release); }
// ---------------- point and click on the model ----------------
const PORTS=[]; for(const pi of [1,2])for(const [k,n] of [['usbc','USB-C power'],['hdmi0','HDMI 0'],['hdmi1','HDMI 1'],['audio','Audio'],['eth','Ethernet'],['usb2','USB 2'],['usb3','USB 3'],['lead','Button wires']])PORTS.push({pi,k,n,c:k=='lead'?lead.filter(l=>l.pi==pi):cables.filter(c=>c.pi==pi&&fam(c.kind)==k)});
const HOV={e:null,at:null}, rc=new THREE.Raycaster(), v0=new THREE.Vector3(), v1=new THREE.Vector3(), v2=new THREE.Vector3(), clear=()=>S.shell!='solid'||S.mode=='explode'||(FIL[S.fil.shell[0]].p.opacity??1)<1;
const shifting=()=>[A.lift,A.cs,A.ex,A.hide,A.mt,A.bay,A.gate].some(a=>live.has(a))||cables.some(c=>live.has(c.a))||lead.some(l=>live.has(l.a));
// position of a port, a little inside its connector
function portPos(p,o){ o.set(0,0,0); for(const c of p.c)o.add(p.k=='lead'?v2.set(c.tail[0],c.tail[2]+dz,-c.tail[1]-10):v2.copy(c.m).addScaledVector(c.f,5)); return o.divideScalar(p.c.length).applyMatrix4(G['pi'+p.pi].matrixWorld) }
function behindBoard(w){ for(const i of [1,2]){ const m=G['pi'+i], a=m.worldToLocal(v1.copy(cam.position)), b=m.worldToLocal(v2.copy(w)), z=-(YP[i-1]+.7), k=(z-a.z)/(b.z-a.z); if(k>0&&k<.995){const x=a.x+(b.x-a.x)*k,y=a.y+(b.y-a.y)*k-ZB-dz;if(x>0&&x<85&&y>0&&y<56)return true} } return false }
function plugAt(x,y){ if(S.bed||S.view=='marks')return null; const open=clear(), w=lastW, h=lastH; let best=null; for(const p of PORTS){ if(p.k=='lead'&&!S.button)continue; if(!open&&(S.bay||!/eth|usb[23]/.test(p.k)))continue; const q=portPos(p,v0), d=q.distanceTo(cam.position), mm=h*cam.zoom/(2*Math.tan(cam.fov*Math.PI/360)*d); const wp=q.clone(); q.project(cam); if(q.z>1)continue; const sx=(q.x+1)/2*w, sy=(1-q.y)/2*h, r=clamp(9*mm,TOUCH?24:16,56), dd=Math.hypot(sx-x,sy-y); if(dd<r&&(!best||dd<best.dd)&&!behindBoard(wp))best={p,dd,x:sx,y:sy,r:clamp(6.5*mm,11,40),wp} }
  if(best&&(!open||S.held&&A.ghost.v<.5)){rc.set(cam.position,v1.copy(best.wp).sub(cam.position).normalize());const s=rc.intersectObject(M.shell)[0];if(s&&s.distance<best.wp.distanceTo(cam.position)-12)return null} return best }
const NAMES={shell:'Shell',base:'Base',gate:'Cable exit',sled:'Sled',pi:'Raspberry Pi',cap:'Button',fix:'Board cap'};
// what the pointer is on, what a click does, and the temperature there
function aim(cx,cy){ const b=R.domElement.getBoundingClientRect(), x=cx-b.left, y=cy-b.top; if(S.bed||x<0||y<0||x>b.width||y>b.height)return null; rc.setFromCamera(new THREE.Vector2(x/b.width*2-1,1-y/b.height*2),cam);
  const solid=!clear()||S.held, V=A.hide.v<.5, L=['pi1','pi2','sled1','sled2','fix1','fix2','base','gate'].map(k=>G[k]).filter(g=>g.visible), cap=S.button?M['accent-button-cap']:M['accent-button-look-only'];
  const sh=V?rc.intersectObject(M.shell)[0]:null, bt=V?rc.intersectObject(cap)[0]:null; if(bt&&(!sh||bt.distance<sh.distance||A.ghost.v>.5)&&S.mode!='explode')return {k:'btn',x,y,t:S.button?'Power button':'Look-only button',d:S.button?(leadsOn()&&(plugged(0)||plugged(1))?PW.run?'Click to shut down both Pis':'Click to wake both Pis':'Connect power and the button wires first'):'For looks. It does not click'};
  const pt=S.mode=='explode'&&A.ex.v<1?null:plugAt(x,y); if(pt){ const on=S.mode=='wiring'&&S.on[pt.p.k]; return {k:'port',port:pt.p,x:pt.x,y:pt.y,r:pt.r,t:pt.p.n,on,d:on?'Click to unplug':S.mode=='wiring'?'Click to plug in':'Click to connect the cables',act:()=>plugIn(pt.p.k)} }
  let hit=sh; if(S.heat||!sh){ const l=[]; for(const g of L)rc.intersectObject(g,true,l); const near=l.filter(o=>o.object.isMesh).sort((p,q)=>p.distance-q.distance)[0]; if(near&&(!sh||!solid&&S.heat||near.distance<sh.distance))hit=near } if(!hit)return null;
  let o=hit.object; while(o.parent!==root)o=o.parent; const n=o.name.replace(/\d$/,''), r={k:n,x,y,t:NAMES[n]??'Case',hot:null}; if(n=='pi')r.t+=' '+o.name.at(-1); if(n=='fix'&&S.mount!='snap')r.t='Fastener';
  if(S.heat){ const p=hit.object.worldToLocal(hit.point.clone()); r.hot=n=='pi'?boardAt(p):partAt(p,/shell|base/.test(hit.object.name)?dz:0) }
  if(S.mode=='explode'){r.d='Click to close the case';r.act=()=>setMode('closed')} else if(S.shell=='off'){ if(/shell|base|gate/.test(n)){r.d='Click to close the case';r.act=()=>{S.off=false;setShell(S.held?S.from:'solid')}} else if(!S.heat)return null; else r.d='Point at a port to connect a cable' } else {r.d='Click to open the case';r.lift=true;r.act=()=>setShell('off',true)} return r }
function plugIn(k){ if(S.mode!='wiring'){S.keep=null;S.on={...S.on,[k]:1};setMode('wiring')} else setCables({...S.on,[k]:!S.on[k]}) }
{ const T=$('#hov'), Q0=$('#ret'), el=R.domElement; let cur=null, dn=null, raf2=0; const glow=v=>{if(Q[S.quality].pt)v=0;if(A.hi.to!==v&&(A.hi.v!=v||live.has(A.hi)))tween(A.hi,v,0,.18);A.hi.to=v};
  const hide=()=>{cur=null;T.classList.remove('on');Q0.classList.remove('on');el.style.cursor='';glow(0)};
  const show=()=>{ raf2=0; const e=HOV.e; if(!e||e.buttons||S.bed||shifting()||held){if(!held)hide();return} const h=aim(e.clientX,e.clientY); if(!h)return hide(); cur=h; const port=h.k=='port';
    T.firstChild.textContent=h.t+(h.hot==null?'':`  ${Math.round(h.hot)} °C`); T.firstChild.style.setProperty('--h',h.hot==null?'transparent':heatCSS(h.hot)); T.classList.toggle('hot',h.hot!=null); T.lastChild.textContent=h.d??''; T.classList.add('on'); T.classList.toggle('act',!!h.act||h.k=='btn');
    const w=T.offsetWidth,H2=T.offsetHeight, px=port?h.x+h.r+12:h.x+18, py=port?h.y-H2/2:h.y+16; T.style.transform=`translate(${Math.round(px+w>lastW-8?(port?h.x-h.r-12:h.x-12)-w:px)}px,${Math.round(clamp(py,8,lastH-H2-8))}px)`;
    Q0.classList.toggle('on',port); Q0.classList.toggle('plugged',!!h.on); if(port){Q0.style.transform=`translate(${h.x}px,${h.y}px)`;Q0.style.setProperty('--r',h.r+'px')} el.style.cursor=h.act||h.k=='btn'?'pointer':''; glow(h.lift||(h.k=='shell'&&h.act)?1:0) };
  HOV.again=()=>{if(HOV.e&&!raf2)raf2=requestAnimationFrame(show)}; HOV.hide=hide;
  el.addEventListener('pointermove',e=>{ if(e.pointerType!='mouse')return; HOV.e=e; if(e.buttons){if(cur)hide();return} HOV.again() }); el.addEventListener('pointerleave',()=>{HOV.e=null;hide()});
  // a click is a short press without a drag
  el.addEventListener('pointerdown',e=>{dn=e.button||!e.isPrimary?null:{x:e.clientX,y:e.clientY,t:performance.now()}}); el.addEventListener('pointercancel',()=>dn=null);
  el.addEventListener('pointerup',e=>{ const d=dn; dn=null; if(!d||Math.hypot(e.clientX-d.x,e.clientY-d.y)>(e.pointerType=='mouse'?5:9)||performance.now()-d.t>450||shifting())return; const h=aim(e.clientX,e.clientY); if(!h?.act)return; hide(); h.act() }) }
A.btn.v=S.button?1:0; A.h.v=S.tall?1:0; A.bay.v=bayV(); RT.a=RT.b=wantRoute(); applyFil(); resize(); {const [p,t]=vw('front');cam.position.set(...p);ctl.target.set(...t);const k=Math.max(1,1.25/cam.aspect);cam.position.sub(ctl.target).multiplyScalar(k).add(ctl.target);S.view='front'} setQuality(S.quality); sync(); $('#load').remove();
window.__app={BED,setBed,setPlate,TIMES,PUSH,CLICK,LIFT,LOWER,PW,LED,actuate,S,A,cables,lead,scene,R,cam,ctl,view,setMode,setShell,setQuality,setButton,setTall,setMount,setLock,setBay,setGate,setDepth,RT,setCables,GATE,HULL,applyShape,get sets(){return SET},get shown(){return shown},ARMS,CAPS,SCR,pickSet,floor,key,dome,frame,live,get ptOn(){return ptOn},setHeat,setLoad,plugAt,aim,get nS(){return nS},wake,G,M};
