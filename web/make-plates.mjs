// Makes the print files without a browser, with the same code as the page. Run it from the project folder.
//   node web/make-plates.mjs list             all plate keys
//   node web/make-plates.mjs make <dir> <key> ...   one file for each key: <dir>/<key>.3mf
//   node web/make-plates.mjs hosted [dir]     makes the two Aqueduct files again, in print/ or in dir. The link "Open in Bambu" uses them
//   node web/make-plates.mjs check            checks all plates: closed meshes, volumes, parts on the plate, free space between the parts
import fs from 'fs';
import {plateKey,plateFile} from './bed.js';
import {source,kept,makePlate,makeProject} from './plates.js';
const J=f=>JSON.parse(fs.readFileSync(f)), GEOM=J('web/geom.json'), STY=J('web/styles.json'), VOL=J('web/volumes.json'), SET=J('web/print.json');
const file=n=>{ if(!STY[n]){const s=fs.readFileSync(`docs/shapes/${n}.js`,'utf8'); STY[n]=JSON.parse(s.slice(s.indexOf('=',s.indexOf("['"))+1).replace(/;\s*$/,''))} return STY[n] };
const shape=q=>q.file?file(q.file):q.from.reduce((o,k)=>o[k],GEOM);
export const ALL=new Map(); const Y=[true,false];
for(const style of ['original','soft','aqueduct','bridge','brutalist'])for(const tall of Y)for(const lock of ['slide','screws'])for(const depth of ['','short','full'])for(const gate of depth?['server','all',...(style=='original'?[]:['bundle'])]:['all'])for(const mount of ['snap','screws','rivets'])for(const button of Y)for(const p of [1,2,3,4,5]){
  if(p==5&&mount!='snap')continue; const S={style,tall,lock,bay:!!depth,depth:depth||'full',gate,mount,button}, k=plateKey(S,p); if(!ALL.has(k))ALL.set(k,{S,p}) }
const one=k=>{const {S,p}=ALL.get(k)??(()=>{throw Error('no plate '+k)})();return makePlate(S,p,shape)};
const MAIN={style:'aqueduct',tall:true,lock:'slide',bay:true,depth:'full',gate:'all',mount:'snap',button:false};
function check(){ let bad=0; const names=new Set(), n=ALL.size;
  for(const [k,{S,p}] of ALL){ const err=[], f=plateFile(S,p); if(names.has(f))err.push('file name '+f); names.add(f); const P=makePlate(S,p,shape), B=[], its=kept(S,p);
    if(new Set(its.map(i=>i.id)).size!=its.length)err.push('ids');
    let want=its.reduce((s,i)=>{const q=source(i.k,S);return s+(VOL[q.file]??shape(q).cm3)},0), got=0;
    for(const o of P.objects){ const {P:V,I}=o.mesh,m=V.length/3,E=new Set(),lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9]; let v=0,open=0;
      for(let i=0;i<I.length;i+=3){const t=[I[i],I[i+1],I[i+2]],[a,b,c]=t.map(x=>x*3);for(let j=0;j<3;j++){const e=t[j]*m+t[(j+1)%3];if(E.has(e))open++;E.add(e)} v+=V[a]*(V[b+1]*V[c+2]-V[b+2]*V[c+1])-V[a+1]*(V[b]*V[c+2]-V[b+2]*V[c])+V[a+2]*(V[b]*V[c+1]-V[b+1]*V[c])}
      for(const e of E)if(!E.has(e%m*m+Math.floor(e/m)))open++; if(open)err.push(`${o.name}: ${open} open edges`); got+=v/6000;
      for(let i=0;i<V.length;i++){lo[i%3]=Math.min(lo[i%3],V[i]);hi[i%3]=Math.max(hi[i%3],V[i])} const w=o.set.brim_width??0; if(Math.min(lo[0],lo[1])-w<0||Math.max(hi[0],hi[1])+w>256||Math.abs(lo[2])>1e-6||hi[2]>250)err.push(`${o.name}: not on the plate`); B.push([o.name,lo[0]-w,lo[1]-w,hi[0]+w,hi[1]+w,hi[2]]) }
    B.forEach((a,i)=>B.slice(i+1).forEach(b=>{const gap=Math.max(a[1]-b[3],b[1]-a[3],a[2]-b[4],b[2]-a[4]),need=P.seq?69:.5;if(gap<need)err.push(`${a[0]} and ${b[0]}: ${gap.toFixed(1)} mm apart`)}));      // by object: the print head needs 68 mm
    if(P.seq&&B.some(b=>b[5]>30))err.push('too high for printing by object');
    if(Math.abs(got-want)>.06*its.length)err.push(`volume ${got.toFixed(2)}, not ${want.toFixed(2)}`); if(err.length){bad++;console.log(k,err.join('; '))} }
  console.log(`${n} plates, ${bad} with a problem`); return bad }
const [cmd,dir,...keys]=process.argv.slice(2);
if(cmd=='list')console.log([...ALL.keys()].join('\n'));
else if(cmd=='make'){fs.mkdirSync(dir,{recursive:true});for(const k of keys)fs.writeFileSync(`${dir}/${k}.3mf`,makeProject([one(k)],SET))}
else if(cmd=='hosted'){const w=(f,l)=>fs.writeFileSync((dir??'print')+'/pi-case-aqueduct-125mm-'+f+'.3mf',makeProject(l,SET)); w('one-plate',[makePlate(MAIN,5,shape)]); w('all-plates',[makePlate({...MAIN,style:'original',lock:'screws'},1,shape),...[2,3,4].map(p=>makePlate(MAIN,p,shape))])}
else if(cmd=='check')process.exitCode=check()?1:0;
else console.log('Use: list, make <dir> <key> ..., hosted or check');
