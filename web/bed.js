// Print bed view: the textured PEI plate of a Bambu Lab P1S (256 x 256 mm) with the parts as make_project.py puts them on the plates.
import * as THREE from 'three';
const TOP=4.2, RAW='https://github.com/j-phi/pihole-case/raw/main/print/';
const rr=(w,h,r)=>{const s=new THREE.Shape(),x=w/2,y=h/2;s.moveTo(-x+r,-y);s.lineTo(x-r,-y);s.absarc(x-r,-y+r,r,-Math.PI/2,0);s.lineTo(x,y-r);s.absarc(x-r,y-r,r,0,Math.PI/2);s.lineTo(-x+r,y);s.absarc(-x+r,y-r,r,Math.PI/2,Math.PI);s.lineTo(-x,-y+r);s.absarc(-x+r,-y+r,r,Math.PI,Math.PI*1.5);return s};
const flat=(s,y0,h,m,b=0)=>{const g=new THREE.ExtrudeGeometry(s,{depth:h-2*b,bevelEnabled:b>0,bevelSize:b,bevelThickness:b,bevelOffset:-b,bevelSegments:2,curveSegments:12});g.rotateX(-Math.PI/2);g.translate(0,y0+b,0);const o=new THREE.Mesh(g,m);o.castShadow=o.receiveShadow=true;return o}; // shape y points to the back of the printer
export function makeBed(){ const G=new THREE.Group(); G.visible=false;
  // fine powder-coat grain
  const n=256,c=document.createElement('canvas');c.width=c.height=n;const x=c.getContext('2d'),d=x.createImageData(n,n);let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;const a=new Float32Array(n*n).map(rnd);
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){let v=0;for(let q=-1;q<2;q++)for(let p=-1;p<2;p++)v+=a[((j+q+n)%n)*n+(i+p+n)%n]*(p||q?.09:.28);const o=(j*n+i)*4;d.data[o]=d.data[o+1]=d.data[o+2]=Math.round(255*v);d.data[o+3]=255} x.putImageData(d,0,0);
  const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(1/40,1/40);t.anisotropy=8;
  const pei=new THREE.MeshStandardMaterial({color:'#93702f',roughness:.62,metalness:.45,bumpMap:t,bumpScale:1.1}), dark=new THREE.MeshStandardMaterial({color:'#1d1e20',roughness:.7}), steel=new THREE.MeshStandardMaterial({color:'#8d8f92',roughness:.4,metalness:.9});
  G.add(flat(rr(262,262,5),0,3.4,dark,.4));
  const sh=rr(257,257,4); G.add(flat(sh,3.45,.7,pei,.1));
  const lip=new THREE.Shape([[-44,-126],[-38,-139],[38,-139],[44,-126]].map(p=>new THREE.Vector2(...p))); const hole=new THREE.Path();hole.absellipse(0,-133.4,13,2.6,0,Math.PI*2);lip.holes.push(hole); G.add(flat(lip,3.45,.68,pei)); // pull tab at the front
  for(const k of [-1,1]){const p=new THREE.Mesh(new THREE.CylinderGeometry(2.2,2.2,3,24),steel);p.position.set(k*96,3.6,-129.4);p.castShadow=true;G.add(p)} // rear locating pins
  const parts=new THREE.Group();G.add(parts); let key='';
  // items: {g:geometry, m:material, at:[x,y] on the plate in mm, rx, rz, turn, brim}
  const show=(k,items)=>{ if(k==key)return false; key=k; parts.traverse(o=>{if(o.userData.own)o.geometry.dispose()}); parts.clear();
    for(const i of items){ const o=new THREE.Mesh(i.g,i.m), M=new THREE.Matrix4().makeRotationY(i.turn?Math.PI/2:0).multiply(new THREE.Matrix4().makeRotationZ(i.rz??0)).multiply(new THREE.Matrix4().makeRotationX(i.rx??0)); const p=i.g.attributes.position,b=new THREE.Box3(),v=new THREE.Vector3(); for(let j=0;j<p.count;j++)b.expandByPoint(v.fromBufferAttribute(p,j).applyMatrix4(M));
      const X=i.at[0]-128,Z=128-i.at[1]; M.premultiply(new THREE.Matrix4().makeTranslation(X-(b.min.x+b.max.x)/2,TOP-b.min.y,Z-(b.min.z+b.max.z)/2)); o.applyMatrix4(M); o.castShadow=o.receiveShadow=true; o.name=i.n; o.userData.size=[b.max.x-b.min.x,b.max.y-b.min.y,b.max.z-b.min.z]; parts.add(o);
      if(i.brim){const q=flat(rr(b.max.x-b.min.x+2*i.brim,b.max.z-b.min.z+2*i.brim,i.brim+3),TOP,.2,i.m);q.position.set(X,0,Z);q.userData.own=true;q.name='brim';parts.add(q)} }
    return true };
  return {G,parts,show} }
const H=Math.PI/2;
// what is on each plate. geo(name) gives the geometry of a part
export function plateItems(S,plate,geo,PM){ const slide=S.lock=='slide';
  return plate==1&&slide&&S.style!='original'?[{n:'base',g:geo('test-corner-base'),m:PM.base,at:[75,95],brim:5},{n:'shell',g:geo('test-corner-cover'),m:PM.shell,at:[185,95],rx:Math.PI},{n:'exit',g:geo('test-corner-exit'),m:PM.base,at:[75,184],rz:H}]
  :plate==1?[{n:'test-board',g:geo('test-board'),m:PM.base,at:[128,160]},{n:'test-gauge',g:geo('test-gauge'),m:PM.base,at:[150,210]},...(slide?[0,1].map(i=>({n:'test-latch'+i,g:geo('test-latch'+i),m:i?PM.shell:PM.base,at:[90+76*i,58]})):[])]
  :plate==2?[...[82,174].map(y=>({n:'sled',g:geo('sled'),m:PM.sled,at:[71,y],rx:-H,turn:1})),...(S.mount=='snap'?[178,192].map(x=>({n:'cap',g:geo('cap'),m:PM.cap,at:[x,128],rx:H,turn:1})):[]),{n:'button',g:geo('button'),m:PM.accent,at:[S.mount=='snap'?208:178,128],rz:H}]
  :plate==3?[{n:'base',g:geo('base'),m:PM.base,at:[128,128],turn:1,brim:5},...(S.bay?[{n:'exit',g:geo('exit'),m:PM.base,at:[56,128],rz:H}]:[])]
  :plate==4?[{n:'shell',g:geo('shell'),m:PM.shell,at:[128,128],rx:Math.PI,turn:1}]
  /* all parts in one filament: shown in the color of the shell */
  :[...[67,161].map(x=>({n:'sled',g:geo('sled-snap'),m:PM.shell,at:[x,36],rx:-H})),{n:'base',g:geo('base'),m:PM.shell,at:[100,116],brim:5},{n:'shell',g:geo('shell'),m:PM.shell,at:[100,206],rx:Math.PI},...(S.bay?[{n:'exit',g:geo('exit'),m:PM.shell,at:[225,116],rz:H}]:[]),
    ...[208,224].map(x=>({n:'cap',g:geo('cap'),m:PM.shell,at:[x,206],rx:H,turn:1})),{n:'button',g:geo('button-cap'),m:PM.shell,at:[241,196],rz:H},{n:'button',g:geo('button-look'),m:PM.shell,at:[241,216],rz:H}] }
const variant=S=>`${S.tall?'tall':'low'}-${S.lock}${S.bay?'-'+S.depth:''}`;
export function plateKey(S,p){ const nw=S.style!='original', sty=nw?'-'+S.style:'', exit=S.bay?'-'+S.gate:'', slide=S.lock=='slide';
  return [0,slide?(nw?'test-corner':'test-latch'):'test','small-'+S.mount+(S.button?'-cap':'-look'),'base-'+variant(S)+exit+sty,'shell-'+variant(S)+(nw&&slide?'-push':''),'one-'+variant(S)+exit+sty][p] }
// print-ready file for a plate. plate_times.py makes the files with the same names
export const plateFile=k=>'pi-case-'+[['one-','one-plate-'],['tall','125mm'],['low','117mm'],['-short','-short-bay'],['-full','-full-bay'],['-server','-server-exit'],['-all','-everything-exit'],['-bundle','-bundle-exit'],['-push','-push-back-lock'],['-cap','-working-button'],['-look','-look-only-button']].reduce((s,[a,b])=>s.replace(a,b),k)+'.3mf';
export const plateURL=k=>'https://raw.githubusercontent.com/j-phi/pihole-case/main/print/plates/'+plateFile(k);
// link that starts Bambu Studio with a file: macOS and the other systems use different forms. Phones have no Bambu Studio
export const openURL=u=>/Android|iPhone|iPad/i.test(navigator.userAgent)||(/Mac/.test(navigator.platform)&&navigator.maxTouchPoints>1)?'':/Mac/.test(navigator.platform)?'bambustudioopen://'+encodeURIComponent(u):'bambustudio://open?file='+encodeURIComponent(u);
export const hm=s=>{const m=Math.round(s/60),h=Math.floor(m/60);return h?`${h} h${m%60?` ${m%60} min`:''}`:`${m} min`};
// parts list for the selected design. ties: number of cable ties
export function partsList(S,ties=0){ const d=S.tall?'style-A/':'style-A-117mm/', sfx=(S.bay?(S.depth=='short'?'-shortbay':'-bay'):'')+(S.lock=='slide'?'-slide':''), nb=S.mount=='screws'?8:0, ns=S.lock=='slide'?0:S.bay?4:2, nw=S.style!='original';
  // the new interiors have no STL files: their parts link to the print file of the plate
  const own=(n,plate,fil)=>({n,q:1,f:plateFile(plateKey(S,plate)),url:plateURL(plateKey(S,plate)),fil,plate}), stl=([n,q,f,fil,plate])=>({n,q,f:f.split('/').pop(),url:RAW+f,fil,plate});
  const print=[...(nw?[own(S.lock=='slide'?'Corner lock test':'Test print',1,'base'),own('Shell',4,'shell'),own('Base',3,'base'),...(S.bay?[own('Cable exit',3,'base')]:[])]
    :[['Test print',1,'test-print/fit-and-port-test.stl','base',1],...(S.lock=='slide'?[['Latch test, base',1,'test-print/latch-test-base.stl','base',1],['Latch test, clip',1,'test-print/latch-test-clip.stl','shell',1]]:[]),['Shell',1,d+`shell${sfx}.stl`,'shell',4],['Base',1,d+`base${sfx}.stl`,'base',3],
      ...(S.bay?[['Cable exit',1,`shared/cable-exit-${S.gate=='all'?'everything':'server'}.stl`,'base',3]]:[])].map(stl)),
    ...[[S.button?'Button cap':'Look-only button',1,d+`accent-button-${S.button?'cap':'look-only'}.stl`,'accent',2], ['Sled',2,`shared/sled-${S.mount}-2x.stl`,'sled',2], ...(S.mount=='snap'?[['Board cap',2,'shared/cap-for-snap-sled-2x.stl','cap',2]]:[])].map(stl)];
  const buy=[['Raspberry Pi 4 Model B',2],['Heat sink sets, 8 mm high or less',2],...(nb+ns?[['M2.5 × 8 mm machine screws, flat underside, head 5 mm or less',nb+ns]]:[]),...(S.mount=='rivets'?[['Essentra SR-2655 nylon snap rivets',8]]:[]),
    ...(S.button?[['C&K 8225SHZBE push-button switch',1],['Female jumper leads, about 150 mm',4]]:[]),['USB-C power cables',2],
    [S.bay&&S.depth=='short'?'Slim Ethernet cables, 3.6 mm or less, short plugs':'Ethernet cables',2],...(S.bay?[['Hook-and-loop straps, 12 mm wide or less','2–4']]:[]),...(ties?[['2.5 mm cable ties, 150 mm or longer',ties]]:[]),...(!nw&&S.ref===false?[]:[['Adhesive rubber feet, 10 mm (optional)',4]])];
  const project=!nw&&S.tall&&S.lock=='slide'?(!S.bay?'dual-pi4-case-125mm.3mf':S.depth=='short'&&S.gate=='server'?'dual-pi4-case-125mm-cable-bay.3mf':S.depth=='full'&&S.gate=='all'?'dual-pi4-case-125mm-full-bay.3mf':''):'';
  return {print,buy,project:project&&{f:project,url:RAW+'style-A/'+project}} }
