// Heat view. Colors every part by its calculated temperature (thermal_map.py), shows the paths of the air (air_flow.py), and reads a temperature at a point.
import * as THREE from 'three';
import {unzlibSync} from 'three/examples/jsm/libs/fflate.module.js';
import H from './heat.json';
import W from './flow.json';
export const LEVELS=H.levels;
const STOPS=[[25,'#2450b8'],[31,'#6a3cc4'],[38,'#c02c93'],[47,'#ea4335'],[60,'#f8991d'],[82,'#ffe780']], T0=20, TS=70;
export const heatCSS=T=>{ let i=0; while(i<STOPS.length-2&&T>STOPS[i+1][0])i++; const [a,x]=STOPS[i],[b,y]=STOPS[i+1]; return '#'+new THREE.Color(x).lerp(new THREE.Color(y),Math.min(1,Math.max(0,(T-a)/(b-a)))).getHexString() };
export const barCSS=`linear-gradient(90deg,${STOPS.map(([t,c])=>`${c} ${((t-25)/57*100).toFixed(1)}%`).join(',')})`;
const raw=s=>unzlibSync(Uint8Array.from(atob(s),c=>c.charCodeAt(0)));
const NX=46,NZ=32,NY=21,L=H.lay, F=raw(H.field), B=raw(H.board), C=raw(H.parts), V=new Uint8Array(NX*NZ*NY*4), P=new Uint8Array(85*56*4), O=new Uint8Array(85*56*4);
for(let j=0;j<NY;j++){ const y=Math.min(L.at(-1),Math.max(L[0],-4+4*j)); let k=0; while(k<L.length-2&&y>L[k+1])k++; const f=(y-L[k])/(L[k+1]-L[k]); for(let i=0;i<NX*NZ;i++)for(let c=0;c<3;c++)V[(j*NX*NZ+i)*4+c]=F[(k*NX*NZ+i)*3+c]*(1-f)+F[((k+1)*NX*NZ+i)*3+c]*f }
for(let i=0;i<85*56;i++)for(let c=0;c<3;c++){P[i*4+c]=B[i*3+c];O[i*4+c]=C[i*3+c]}
const lin=t=>{t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t}, tV=new THREE.Data3DTexture(V,NX,NZ,NY), tB=lin(new THREE.DataTexture(P,85,56)), tO=lin(new THREE.DataTexture(O,85,56)); tV.wrapR=THREE.ClampToEdgeWrapping; lin(tV);
export const uHeat={value:0}, uLv={value:new THREE.Vector3(0,1,0)}, uT={value:0};
export const setLevel=v=>uLv.value.set(Math.max(0,1-v),1-Math.abs(v-1),Math.max(0,v-1));
const vec=c=>{const q=new THREE.Color(c);return `vec3(${[q.r,q.g,q.b].map(v=>v.toFixed(4)).join(',')})`};
const RAMP=`vec3 heatCol(float t){vec3 c=${vec(STOPS[0][1])};${STOPS.slice(1).map(([t,c],i)=>`c=mix(c,${vec(c)},clamp((t-${STOPS[i][0]}.)/${t-STOPS[i][0]}.,0.,1.));`).join('')}return c;}`;
export const FN=`uniform float uHeat;uniform vec3 uLv;${RAMP}`;
const MIX=t=>`if(uHeat>.001){float hT=${T0}.+${TS}.*dot(${t},uLv);float hs=.66+.38*abs(dot(normalize(vViewPosition),normal));outgoingLight=mix(outgoingLight,heatCol(hT)*hs,uHeat);`;
// printed parts: the field over the whole case. vObj = position in the case. uDz = how much lower the upper part of the compact case is
export const PRINT_FN='uniform highp sampler3D tV;uniform float uDz;'+FN;
export const PRINT_MIX=MIX(`texture(tV,vec3((vObj.x+14.)/4.+.5,(vObj.y-uDz*smoothstep(20.,45.,vObj.y))/4.+.5,(4.-vObj.z)/4.+.5)/vec3(${NX}.,${NZ}.,${NY}.)).rgb`)+'}';
export const printU=()=>({uHeat,uLv,tV:{value:tV},uDz:{value:0}});
// the board and the flat parts on it have the temperature of the board. Heat sinks, sockets and pins have their own
export function heatBoard(m){ m=m.clone(); m.onBeforeCompile=s=>{ Object.assign(s.uniforms,{uHeat,uLv,tB:{value:tB},tO:{value:tO}}); s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vObj;').replace('#include <begin_vertex>','#include <begin_vertex>\nvObj=position;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vObj;uniform sampler2D tB,tO;'+FN).replace('#include <opaque_fragment>',MIX('mix(texture2D(tB,vObj.xy/vec2(85.,56.)).rgb,texture2D(tO,vObj.xy/vec2(85.,56.)).rgb,smoothstep(1.2,3.,vObj.z))')+'}\n#include <opaque_fragment>') }; m.customProgramCacheKey=()=>'board-heat'; return m }
const mixAt=(A,o)=>{const w=uLv.value;return T0+TS*(A[o]*w.x+A[o+1]*w.y+A[o+2]*w.z)/255}, cl=(v,n)=>Math.min(n-1,Math.max(0,Math.round(v)));
export const boardAt=p=>mixAt(p.z>2?O:P,(cl(p.y-.5,56)*85+cl(p.x-.5,85))*4);
export const partAt=(p,dz=0)=>mixAt(V,((cl((4-p.z)/4,NY)*NZ+cl((p.y-dz*Math.min(1,Math.max(0,(p.y-20)/25)))/4,NZ))*NX+cl((p.x+14)/4,NX))*4);
// paths of the air: in through the lower holes, up over the boards, out through the roof. Thin ribbons, with pulses that move at the calculated speed.
// One set of paths for each rear, and 'free' for the case without its shell
const FLOW=Object.fromEntries(['open','short','full','free'].map(k=>[k,{value:0}])), airT={value:new THREE.Vector3(...LEVELS.map(l=>l.air))};
export function airFlow(){ const g=new THREE.Group(), px={value:1}, uDz={value:0}, NP=W.np, made={};
  const make=k=>{ const o=W.sets[k], n=o.n, u16=s=>new Uint16Array(raw(s).slice().buffer), q=u16(o.p), t=u16(o.t), f=raw(o.f), N=n*NP*2, pos=new Float32Array(N*3), dir=new Float32Array(N*3), a=new Float32Array(N*4), sd=new Float32Array(N), ix=[];
    const at=(i,j,c)=>q[c*n*NP+i*NP+j]/65535*400-150; let r=9; const rnd=()=>(r=(r*16807)%2147483647)/2147483647;
    for(let i=0;i<n;i++){ const ph=rnd(); for(let j=0;j<NP;j++)for(let e=0;e<2;e++){ const v=(i*NP+j)*2+e; for(let c=0;c<3;c++){pos[v*3+c]=at(i,j,c);dir[v*3+c]=at(i,Math.min(NP-1,j+1),c)-at(i,Math.max(0,j-1),c)} a[v*4]=t[i*NP+j]/65535*2.5; a[v*4+1]=f[i*NP+j]/255*3; a[v*4+2]=ph; a[v*4+3]=j/(NP-1); sd[v]=e*2-1; if(j<NP-1&&e==0)ix.push(v,v+1,v+2,v+1,v+3,v+2) } }
    const b=new THREE.BufferGeometry(); b.setAttribute('position',new THREE.BufferAttribute(pos,3)); b.setAttribute('dir',new THREE.BufferAttribute(dir,3)); b.setAttribute('a',new THREE.BufferAttribute(a,4)); b.setAttribute('sd',new THREE.BufferAttribute(sd,1)); b.setIndex(ix);
    const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,uniforms:{uT,uLv,uHeat,air:airT,px,uDz,uA:FLOW[k]},
      vertexShader:`attribute vec3 dir;attribute vec4 a;attribute float sd;uniform float px,uDz;uniform vec3 uLv,air;varying vec4 vA;varying float vT,vS;
void main(){vec3 p=position;p.y+=uDz*smoothstep(20.,45.,p.y);vec4 v=modelViewMatrix*vec4(p,1.);vec3 d=normalize((modelViewMatrix*vec4(dir,0.)).xyz+1e-5);vec3 s=cross(d,normalize(v.xyz));float mm=-v.z/(px*projectionMatrix[1][1]);v.xyz+=s/max(length(s),.05)*sd*max(.55,1.1*mm);
vA=a;vS=sd;vT=${H.tr.toFixed(1)}+a.y*(dot(uLv,air)-${H.tr.toFixed(1)});gl_Position=projectionMatrix*v;}`,
      fragmentShader:`varying vec4 vA;varying float vT,vS;uniform float uT,uA;uniform vec3 uLv;${RAMP}
void main(){float k=fract(vA.x*1.6+vA.z-uT*.34*(.75+.25*dot(uLv,vec3(0.,1.,2.))));float head=pow(k,3.)*smoothstep(1.,.97,k);float e=smoothstep(0.,.07,vA.w)*(1.-smoothstep(.8,1.,vA.w));
gl_FragColor=vec4(mix(heatCol(vT),vec3(1.),.45*head),e*(1.-.6*vS*vS)*(.2+.8*head)*uA);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}); const s=new THREE.Mesh(b,m); s.frustumCulled=false; s.renderOrder=6; g.add(s); return made[k]=s };
  g.visible=false; g.set=(want,v,free,h,z)=>{ px.value=h; uDz.value=z; for(const k in FLOW){ const x=k=='free'?v*free:k==want?v*(1-free*3):0; FLOW[k].value=Math.max(0,x); if(x>.01)(made[k]??make(k)).visible=true; else if(made[k])made[k].visible=false } };
  return g }
