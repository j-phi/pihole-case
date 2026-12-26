// Heat view. Colors every part by its calculated temperature (thermal_map.py), shows the rising air, and reads a temperature at a point.
import * as THREE from 'three';
import {unzlibSync} from 'three/examples/jsm/libs/fflate.module.js';
import H from './heat.json';
export const LEVELS=H.levels;
const STOPS=[[25,'#2450b8'],[31,'#6a3cc4'],[38,'#c02c93'],[47,'#ea4335'],[60,'#f8991d'],[82,'#ffe780']], T0=20, TS=70;
export const heatCSS=T=>{ let i=0; while(i<STOPS.length-2&&T>STOPS[i+1][0])i++; const [a,x]=STOPS[i],[b,y]=STOPS[i+1]; return '#'+new THREE.Color(x).lerp(new THREE.Color(y),Math.min(1,Math.max(0,(T-a)/(b-a)))).getHexString() };
export const barCSS=`linear-gradient(90deg,${STOPS.map(([t,c])=>`${c} ${((t-25)/57*100).toFixed(1)}%`).join(',')})`;
const raw=s=>unzlibSync(Uint8Array.from(atob(s),c=>c.charCodeAt(0)));
const NX=46,NZ=32,NY=21,L=H.lay, F=raw(H.field), B=raw(H.board), V=new Uint8Array(NX*NZ*NY*4), P=new Uint8Array(85*56*4);
for(let j=0;j<NY;j++){ const y=Math.min(L.at(-1),Math.max(L[0],-4+4*j)); let k=0; while(k<L.length-2&&y>L[k+1])k++; const f=(y-L[k])/(L[k+1]-L[k]); for(let i=0;i<NX*NZ;i++)for(let c=0;c<3;c++)V[(j*NX*NZ+i)*4+c]=F[(k*NX*NZ+i)*3+c]*(1-f)+F[((k+1)*NX*NZ+i)*3+c]*f }
for(let i=0;i<85*56;i++)for(let c=0;c<3;c++)P[i*4+c]=B[i*3+c];
const lin=t=>{t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t}, tV=new THREE.Data3DTexture(V,NX,NZ,NY), tB=lin(new THREE.DataTexture(P,85,56)); tV.wrapR=THREE.ClampToEdgeWrapping; lin(tV);
export const uHeat={value:0}, uLv={value:new THREE.Vector3(0,1,0)}, uT={value:0}, uFlow={value:0};
export const setLevel=v=>uLv.value.set(Math.max(0,1-v),1-Math.abs(v-1),Math.max(0,v-1));
const vec=c=>{const q=new THREE.Color(c);return `vec3(${[q.r,q.g,q.b].map(v=>v.toFixed(4)).join(',')})`};
const RAMP=`vec3 heatCol(float t){vec3 c=${vec(STOPS[0][1])};${STOPS.slice(1).map(([t,c],i)=>`c=mix(c,${vec(c)},clamp((t-${STOPS[i][0]}.)/${t-STOPS[i][0]}.,0.,1.));`).join('')}return c;}`;
export const FN=`uniform float uHeat;uniform vec3 uLv;${RAMP}`;
const MIX=t=>`if(uHeat>.001){float hT=${T0}.+${TS}.*dot(${t},uLv);float hs=.66+.38*abs(dot(normalize(vViewPosition),normal));outgoingLight=mix(outgoingLight,heatCol(hT)*hs,uHeat);`;
// printed parts: the field over the whole case. vObj = position in the case. uDz = how much lower the upper part of the compact case is
export const PRINT_FN='uniform highp sampler3D tV;uniform float uDz;'+FN;
export const PRINT_MIX=MIX(`texture(tV,vec3((vObj.x+14.)/4.+.5,(vObj.y-uDz*smoothstep(20.,45.,vObj.y))/4.+.5,(4.-vObj.z)/4.+.5)/vec3(${NX}.,${NZ}.,${NY}.)).rgb`)+'}';
export const printU=()=>({uHeat,uLv,tV:{value:tV},uDz:{value:0}});
// parts on the board: the board temperature below them
export function heatBoard(m){ m=m.clone(); m.onBeforeCompile=s=>{ Object.assign(s.uniforms,{uHeat,uLv,tB:{value:tB}}); s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vObj;').replace('#include <begin_vertex>','#include <begin_vertex>\nvObj=position;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vObj;uniform sampler2D tB;'+FN).replace('#include <opaque_fragment>',MIX('texture2D(tB,vObj.xy/vec2(85.,56.)).rgb')+'}\n#include <opaque_fragment>') }; m.customProgramCacheKey=()=>'board-heat'; return m }
const mixAt=(A,o)=>{const w=uLv.value;return T0+TS*(A[o]*w.x+A[o+1]*w.y+A[o+2]*w.z)/255}, cl=(v,n)=>Math.min(n-1,Math.max(0,Math.round(v)));
export const boardAt=p=>mixAt(P,(cl(p.y-.5,56)*85+cl(p.x-.5,85))*4);
export const partAt=(p,dz=0)=>mixAt(V,((cl((4-p.z)/4,NY)*NZ+cl((p.y-dz*Math.min(1,Math.max(0,(p.y-20)/25)))/4,NZ))*NX+cl((p.x+14)/4,NX))*4);
// rising air: soft streaks that start at the lower vents, take heat from the boards and leave through the roof
export function airFlow(n=460){ const g=new THREE.BufferGeometry(), a=new Float32Array(n*3), s=new Float32Array(n*2), ch=[[9,20],[36,54],[34,40],[66,70]]; let q=7; const r=()=>(q=(q*16807)%2147483647)/2147483647;
  for(let i=0;i<n;i++){ const c=ch[r()<.42?0:r()<.7?1:r()<.6?2:3]; a[i*3]=2+80*r(); a[i*3+1]=0; a[i*3+2]=-(c[0]+(c[1]-c[0])*r()); s[i*2]=r(); s[i*2+1]=.7+.6*r() }
  g.setAttribute('position',new THREE.BufferAttribute(a,3)); g.setAttribute('sd',new THREE.BufferAttribute(s,2));
  const air=new THREE.Vector3(...LEVELS.map(l=>l.air)), m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uT,uFlow,uLv,uHeat,air:{value:air},px:{value:1}},
    vertexShader:`attribute vec2 sd;uniform float uT,px;uniform vec3 uLv,air;varying float vA,vT;
void main(){float k=fract(sd.x+uT*.17*sd.y*(.75+.25*dot(uLv,vec3(0.,1.,2.))));vec3 p=position;p.y=4.+168.*k;p.x+=(p.x-42.)*.12*(1.-smoothstep(0.,.4,k))+1.6*sin(k*9.+sd.x*40.);p.z+=1.2*sin(k*7.+sd.x*70.);
vT=mix(${H.tr.toFixed(1)},dot(uLv,air),smoothstep(46.,116.,p.y));vA=smoothstep(0.,.12,k)*(1.-smoothstep(.72,1.,k));vec4 v=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;gl_PointSize=px*11.*projectionMatrix[1][1]/-v.z;}`,
    fragmentShader:`varying float vA,vT;uniform float uFlow;${RAMP}
void main(){vec2 q=gl_PointCoord-.5;float a=exp(-q.x*q.x*260.)*smoothstep(-.5,-.4,q.y)*(1.-smoothstep(-.4,.5,q.y));gl_FragColor=vec4(heatCol(vT)*1.1,a*vA*uFlow*.8);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}); const o=new THREE.Points(g,m); o.frustumCulled=false; o.renderOrder=6; o.visible=false; return o }
