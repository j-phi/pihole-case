// Normals for the CAD parts. three's toCreasedNormals counts a tiny triangle of a rounded edge as much as the full floor next to it,
// so the edge tilts the light on the floor and long streaks show. Here a flat face keeps its own normal over its full area,
// a rounded edge meets the flat face without a step, and all other normals are weighted by area.
import * as THREE from 'three';
const CREASE=Math.cos(.55), FLAT=Math.cos(.0045), WIDE=1.5; // rad, rad, mm: narrower strips are facets of a curve
export function shade(P,I){ // P: xyz of the points, I: triangles. Returns a geometry without an index
  const F=I.length/3, N=new Float64Array(I.length), A=new Float64Array(F), nv=P.length/3;
  for(let f=0;f<F;f++){ const a=I[f*3]*3,b=I[f*3+1]*3,c=I[f*3+2]*3, ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2], vx=P[c]-P[a],vy=P[c+1]-P[a+1],vz=P[c+2]-P[a+2];
    const x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,l=Math.hypot(x,y,z); A[f]=l/2; if(l){N[f*3]=x/l;N[f*3+1]=y/l;N[f*3+2]=z/l} }
  const dot=(f,g)=>N[f*3]*N[g*3]+N[f*3+1]*N[g*3+1]+N[f*3+2]*N[g*3+2];
  const up=Int32Array.from({length:F},(_,i)=>i), root=i=>{while(up[i]!=i)i=up[i]=up[up[i]];return i}, E=new Map(), pair=new Int32Array(I.length).fill(-1);
  for(let f=0;f<F;f++)for(let k=0;k<3;k++){ const a=I[f*3+k],b=I[f*3+(k+1)%3],o=E.get(b*nv+a); if(o!==undefined){pair[f*3+k]=o;pair[o]=f*3+k} else E.set(a*nv+b,f*3+k) }
  // a sliver has no useful direction of its own: it takes that of its largest neighbor. Two passes, for slivers side by side
  const len=(i,j)=>Math.hypot(P[I[i]*3]-P[I[j]*3],P[I[i]*3+1]-P[I[j]*3+1],P[I[i]*3+2]-P[I[j]*3+2]), thin=[]; for(let f=0;f<F;f++)if(2*A[f]<.01*Math.max(len(f*3,f*3+1),len(f*3+1,f*3+2),len(f*3+2,f*3)))thin.push(f);
  for(let p=0;p<2;p++)for(const f of thin){ let b=-1; for(let k=0;k<3;k++){const o=pair[f*3+k],g=o/3|0;if(o>=0&&(b<0||A[g]>A[b]))b=g} if(b>=0&&A[b]>A[f])for(let k=0;k<3;k++)N[f*3+k]=N[b*3+k] }
  // flat regions: neighbors with the same direction
  for(let i=0;i<I.length;i++)if(pair[i]>i&&dot(i/3|0,pair[i]/3|0)>FLAT)up[root(i/3|0)]=root(pair[i]/3|0);
  const area=new Float64Array(F), rim=new Float64Array(F);
  for(let f=0;f<F;f++){ const r=root(f); area[r]+=A[f]; for(let k=0;k<3;k++){ const o=pair[f*3+k]; if(o<0||root(o/3|0)!=r){const a=I[f*3+k]*3,b=I[f*3+(k+1)%3]*3;rim[r]+=Math.hypot(P[a]-P[b],P[a+1]-P[b+1],P[a+2]-P[b+2])} } }
  const flat=Uint8Array.from({length:F},(_,f)=>{const r=root(f);return 2*area[r]>WIDE*rim[r]?1:0});
  // triangles round each point
  const at=new Int32Array(nv+1), li=new Int32Array(I.length); for(const v of I)at[v+1]++; for(let i=0;i<nv;i++)at[i+1]+=at[i]; const c=at.slice(); for(let i=0;i<I.length;i++)li[c[I[i]]++]=i/3|0;
  const Q=new Float32Array(I.length*3), M=new Float32Array(I.length*3);
  for(let f=0;f<F;f++)for(let k=0;k<3;k++){ const i=f*3+k,v=I[i]; let x=0,y=0,z=0,best=CREASE;
    if(flat[f]){x=N[f*3];y=N[f*3+1];z=N[f*3+2]}
    else { for(let j=at[v];j<at[v+1];j++){const g=li[j];if(flat[g]){const d=dot(f,g);if(d>best){best=d;x=N[g*3];y=N[g*3+1];z=N[g*3+2]}}}
      if(best==CREASE)for(let j=at[v];j<at[v+1];j++){const g=li[j];if(g==f||dot(f,g)>CREASE){const w=A[g]+1e-9;x+=N[g*3]*w;y+=N[g*3+1]*w;z+=N[g*3+2]*w}} }
    const l=Math.hypot(x,y,z)||1; M[i*3]=x/l;M[i*3+1]=y/l;M[i*3+2]=z/l; Q[i*3]=P[v*3];Q[i*3+1]=P[v*3+1];Q[i*3+2]=P[v*3+2] }
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(Q,3)); g.setAttribute('normal',new THREE.BufferAttribute(M,3)); g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(I.length*2),2)); return g }
