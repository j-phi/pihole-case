// Print files. Makes Bambu Studio projects from the shapes that the page has. The page and make-plates.mjs (node) use this file.
import {unzlibSync,zipSync,strToU8} from 'three/examples/jsm/libs/fflate.module.js';
import {plateItems,plateFile} from './bed.js';
// ---------------- which shape ----------------
export const hullKey=(tall,lock,bay)=>`${tall?'tall':'low'}-${lock}${bay?'-'+bay:''}`;
// file name of a part of a new interior. null: the part of the original (the screw lock uses the original cover)
export const shapeName=(n,sty,tall,lock,rear)=>sty=='original'||n=='shell'&&lock!='slide'?null:n=='base'?`base-${sty}-${tall?'tall':'low'}-${lock}-${rear}`:`cover-${tall?'tall':'low'}-${rear}`;
export const gateKey=(sty,k)=>sty=='original'?k:k=='bundle'?`exit-${sty}-bundle`:`exit-${sty=='brutalist'?'hard':'round'}-${k}`;
// where the shape of a part is: file is the name of a shape in the page or in docs/shapes, from is a place in geom.json
export function source(n,S){ const bay=S.bay?S.depth:'';
  if(n=='shell'||n=='base'){const file=shapeName(n,S.style,S.tall,S.lock,bay||'open'); return file?{file}:{from:['hull',hullKey(S.tall,S.lock,bay),n]}}
  if(n=='exit')return S.style=='original'?{from:['gate',S.gate]}:{file:gateKey(S.style,S.gate)};
  if(n.startsWith('test-corner'))return {file:n};
  if(n.startsWith('test-'))return {from:['test',n.slice(5)]};
  if(n=='button')n=S.button?'button-cap':'button-look';
  return {from:{'button-cap':['parts','accent-button-cap'],'button-look':['parts','accent-button-look-only'],'sled-snap':['mount','snap','sled-1'],sled:['mount',S.mount,'sled-1'],cap:['mount','snap','cap-1']}[n]} }
// ---------------- shape to mesh ----------------
// points in mm and triangles, see pk() in case.py. The points keep the axes of the page
export function unpackMesh(o){ const n=o.n,t=o.t,u=unzlibSync(Uint8Array.from(atob(o.z),c=>c.charCodeAt(0))).slice().buffer,a=new Uint16Array(u,0,n*3),b=new Int32Array(u,Math.ceil(n*6/4)*4,t*3),P=new Float64Array(n*3),I=new Uint32Array(t*3);
  for(let k=0;k<3;k++)for(let i=0,c=0;i<n;i++){c=(c+a[k*n+i])&65535;P[i*3+k]=o.o[k]+c*o.s[k]} for(let i=0,c=0;i<t;i++)for(let k=0;k<3;k++)I[i*3+k]=c+=b[k*t+i];
  return {P,I} }
// a part on its place on the plate, in the axes of the printer. The same steps as show() in bed.js. All turns are quarter turns
function place({P,I},it){ const q=a=>[Math.round(Math.cos(a??0)),Math.round(Math.sin(a??0))],[cx,sx]=q(it.rx),[cz,sz]=q(it.rz),Q=new Float64Array(P.length),lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];
  for(let i=0;i<P.length;i+=3){ let x=P[i],y=P[i+1],z=P[i+2]; [y,z]=[cx*y-sx*z,sx*y+cx*z]; [x,y]=[cz*x-sz*y,sz*x+cz*y]; if(it.turn)[x,z]=[z,-x];
    const v=[x,-z,y]; for(let k=0;k<3;k++){Q[i+k]=v[k];lo[k]=Math.min(lo[k],v[k]);hi[k]=Math.max(hi[k],v[k])} }
  const d=[it.at[0]-(lo[0]+hi[0])/2,it.at[1]-(lo[1]+hi[1])/2,-lo[2]]; for(let i=0;i<Q.length;i++)Q[i]+=d[i%3]; return {P:Q,I} }
const join=ms=>{const P=new Float64Array(ms.reduce((s,m)=>s+m.P.length,0)),I=new Uint32Array(ms.reduce((s,m)=>s+m.I.length,0));let p=0,i=0;for(const m of ms){P.set(m.P,p);I.set(m.I.map(v=>v+p/3),i);p+=m.P.length;i+=m.I.length}return{P,I}};
// ---------------- what is on the plates ----------------
const NAMES=['','1 Test print','2 Sleds, button','3 Base','4 Shell','All parts, one filament'];
// parts of plate p that the user keeps. S.skip has the parts that the user removed: '<plate>/<id>'. The only part of a plate always stays: the page has no checkbox for it
export const kept=(S,p,L=plateItems(S,p,k=>k,{}))=>L.length<2?L:L.filter(i=>!S.skip?.[p+'/'+i.id]);
// name of the download. ps: plates, ids: only these parts of the plate. Different parts give different names
export function fileName(S,ps,ids){ const many=ps.length>1, tag=(p,i)=>(many?p+'-':'')+i.id, all=ps.flatMap(p=>plateItems(S,p,k=>k,{}).map(i=>tag(p,i))), on=ids?.length?ids:ps.flatMap(p=>kept(S,p).map(i=>tag(p,i))), off=all.filter(i=>!on.includes(i));
  return plateFile(S,many?0:ps[0]).replace('.3mf',!off.length?'.3mf':on.length<=off.length?`-only-${on.join('-')}.3mf`:`-without-${off.join('-')}.3mf`) }
// one plate: {name, seq, objects:[{name, mesh, fil, set}]}. shape(source) gives the packed shape
export function makePlate(S,p,shape,items=kept(S,p)){ const seen={}, mesh=i=>place(seen[i.k]??=unpackMesh(shape(source(i.k,S))),i), full={sparse_infill_density:'100%'};
  if(p!=2)return {name:NAMES[p],objects:items.map(i=>({name:i.id,mesh:mesh(i),fil:1,set:i.brim?{brim_type:'outer_only',brim_width:i.brim}:i.k=='cap'?full:{}}))};
  // the sleds are one object and the small parts are one object: the printer completes the sleds first, then it changes the filament
  const g=[items.filter(i=>i.n=='sled'),items.filter(i=>i.n!='sled')];
  return {name:NAMES[p],seq:g.every(l=>l.length),objects:g.flatMap((l,k)=>l.length?[{name:k?'caps-and-button':'sleds',mesh:join(l.map(mesh)),fil:k+1,set:k?full:{}}]:[])} }
// ---------------- the file ----------------
const XML='<?xml version="1.0" encoding="UTF-8"?>\n', NS='http://schemas.openxmlformats.org/package/2006/', MS='http://schemas.microsoft.com/3dmanufacturing/', PITCH=307.2;      // PITCH: distance between plates in Bambu Studio, 1.2 x the plate
const model=s=>`${XML}<model unit="millimeter" xml:lang="en-US" xmlns="${MS}core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="${MS}production/2015/06" requiredextensions="p">\n${s}</model>`;
const rels=l=>`${XML}<Relationships xmlns="${NS}relationships">${l.map((f,i)=>`<Relationship Target="${f}" Id="rel-${i+1}" Type="${MS}2013/01/3dmodel"/>`).join('')}</Relationships>`;
// Bambu Studio reads the .config files line by line: each tag must be on its own line
const meta=o=>Object.entries(o).map(([k,v])=>`<metadata key="${k}" value="${v}"/>\n`).join('');
// plates: from makePlate. settings: print.json, one set for one filament and one set for two. Gives the bytes of a .3mf file
export function makeProject(plates,settings){ const F={},obj=[],put=[],cfg=[],pl=[],files=[],cols=Math.ceil(Math.sqrt(plates.length)); let k=0;
  plates.forEach((p,i)=>{ const on=[]; for(const o of p.objects){ const f=`3D/Objects/object_${++k}.model`,a=2*k-1,b=2*k,{P,I}=o.mesh,v=[],t=[],r=x=>+x.toFixed(5); files.push('/'+f);
      for(let j=0;j<P.length;j+=3)v.push(`<vertex x="${r(P[j])}" y="${r(P[j+1])}" z="${r(P[j+2])}"/>`); for(let j=0;j<I.length;j+=3)t.push(`<triangle v1="${I[j]}" v2="${I[j+1]}" v3="${I[j+2]}"/>`);
      F[f]=model(`<metadata name="BambuStudio:3mfVersion">1</metadata>\n<resources><object id="${a}" type="model"><mesh><vertices>${v.join('\n')}</vertices><triangles>${t.join('\n')}</triangles></mesh></object></resources>\n<build/>\n`);
      obj.push(`<object id="${b}" type="model"><components><component p:path="/${f}" objectid="${a}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/></components></object>\n`); put.push(`<item objectid="${b}" transform="1 0 0 0 1 0 0 0 1 ${PITCH*(i%cols)} ${-PITCH*Math.floor(i/cols)} 0" printable="1"/>\n`);
      cfg.push(`<object id="${b}">\n${meta({name:o.name,extruder:o.fil,...o.set})}<part id="${a}" subtype="normal_part">\n${meta({name:o.name,matrix:'1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1'})}</part>\n</object>\n`); on.push(`<model_instance>\n${meta({object_id:b,instance_id:0,identify_id:100+k})}</model_instance>\n`) }
    pl.push(`<plate>\n${meta({plater_id:i+1,plater_name:p.name,locked:false,...(p.seq?{print_sequence:'by object'}:{})})}${on.join('')}</plate>\n`) });
  F['[Content_Types].xml']=`${XML}<Types xmlns="${NS}content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>`;
  F['_rels/.rels']=rels(['/3D/3dmodel.model']); F['3D/_rels/3dmodel.model.rels']=rels(files);
  F['3D/3dmodel.model']=model(`<metadata name="Application">BambuStudio-${settings[1].version}</metadata>\n<metadata name="BambuStudio:3mfVersion">1</metadata>\n<resources>\n${obj.join('')}</resources>\n<build>\n${put.join('')}</build>\n`);
  F['Metadata/model_settings.config']=`${XML}<config>\n${cfg.join('')}${pl.join('')}<assemble>\n</assemble>\n</config>`;
  F['Metadata/project_settings.config']=JSON.stringify(settings[plates.some(p=>p.objects.some(o=>o.fil==2))?2:1],null,1);
  return zipSync(Object.fromEntries(Object.entries(F).map(([n,s])=>[n,strToU8(s)])),{level:6,mtime:'2026-01-01'}) }
