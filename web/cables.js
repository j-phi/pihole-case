// Cable routes in case coordinates [x depth, y across, z up], mm. Arcs have explicit radii so bends can be checked.
// The tall case (125 mm) has the board edge at z 56, the compact case (117 mm) at z 48.
export const YP=[22,57], ZB=56, ZLOW=48;
const V={a:(p,q)=>p.map((v,i)=>v+q[i]),s:(p,q)=>p.map((v,i)=>v-q[i]),m:(p,k)=>p.map(v=>v*k),d:(p,q)=>p.reduce((t,v,i)=>t+v*q[i],0),l:p=>Math.hypot(...p)};
export {V};
export function fillet(pts,radii,step=1.2){ // polyline with circular fillets -> evenly spaced samples
  const out=[]; const line=(a,b)=>{const L=V.l(V.s(b,a)),n=Math.max(1,Math.ceil(L/step));for(let i=0;i<n;i++)out.push(V.a(a,V.m(V.s(b,a),i/n)))};
  let cur=pts[0];
  for(let i=1;i<pts.length-1;i++){
    const A=pts[i-1],B=pts[i],C=pts[i+1]; let u=V.s(A,B),w=V.s(C,B); const lu=V.l(u),lw=V.l(w); u=V.m(u,1/lu); w=V.m(w,1/lw);
    const th=Math.acos(Math.max(-1,Math.min(1,V.d(u,w)))); if(Math.PI-th<1e-3) continue;
    const r=radii[i-1], t=r/Math.tan(th/2); if(t>lw+1e-6||t>V.l(V.s(B,cur))+1e-6) console.warn('fillet does not fit',i,t,lw);
    const p=V.a(B,V.m(u,t)), q=V.a(B,V.m(w,t)); line(cur,p);
    const bis=V.a(u,w), c=V.a(B,V.m(bis,r/Math.sin(th/2)/V.l(bis))), a0=V.s(p,c), a1=V.s(q,c), sw=Math.PI-th, n=Math.max(3,Math.ceil(r*sw/step));
    for(let k=0;k<n;k++){const f=k/n; out.push(V.a(c,V.a(V.m(a0,Math.sin((1-f)*sw)/Math.sin(sw)),V.m(a1,Math.sin(f*sw)/Math.sin(sw)))))}
    cur=q;
  }
  line(cur,pts.at(-1)); out.push(pts.at(-1)); return out;
}
const UP=[0,0,1], IN=[-1,0,0], END=344, DROP=-66;
export function routes(ZB=56,bay=''){
  if(bay)return bayRoutes(ZB,bay);
  const R=[], T=ZB>50, B=T?17:9.5;
  YP.forEach((y,k)=>{ const pi=k+1, id=n=>`pi${pi}-${n}`, sgn=k?1:-1;
    const add=(n,o)=>R.push({id:id(n),kind:n,pi,...o});
    // --- bottom ports: mouth, straight housing down, bend, lane out of the rear opening
    const bottom=(n,x,yo,mouth,body,r,floor,lane,desk,xl,rad,o)=>{ const m=[x,y+yo,mouth], t=mouth-body;
      add(n,{mouth:m,fwd:UP,body,r,where:'bottom',path:fillet([[x,y+yo,t],[x,y+yo,floor],[xl,y+lane,floor],[112,y+lane,floor],[150,y+desk,r+.2],[END,y+desk,r+.2],[END,y+desk,DROP]],[rad,T?17:10,T?18:14,20,24]),...o})};
    bottom('usbc',11.2,-1.6,ZB-1.2,30,2,6.2,-9.6,-17,T?33:25,B,{label:'Power in, USB-C'});
    bottom('hdmi0',26,-1.5,ZB-1.4,30,1.8,6.1,-5.6,-11,T?47:40,B,{label:'HDMI 0'});
    bottom('hdmi1',39.5,-1.5,ZB-1.4,30,1.8,6.1,-1.8,0,T?60.5:54,B,{label:'HDMI 1'});
    bottom('audio',54,-3,ZB-2.5,27,1.5,9.9,-3.7,-5.5,T?75:72,T?16:8,{label:'Audio'});
    // --- rear ports: straight out, then droop to the desk
    const rear=(n,z,yo,body,r,xd,lat,o)=>{ const x=88+body, yy=y+yo, yl=y+lat[k];
      add(n,{mouth:[88,yy,z],fwd:IN,body,r,where:'rear',path:fillet([[x,yy,z],[xd,yy,z],[xd+z*.55,yl,r+.2],[END,yl,r+.2],[END,yl,DROP]],[22,30,24]),...o})};
    rear('usb2a',ZB+9,-4.15,33,1.9,146,[-51,44],{label:'USB 2'}); rear('usb2b',ZB+9,-11.85,33,1.9,142,[-58,37],{label:'USB 2'});
    rear('usb3a',ZB+27,-4.15,33,2.3,158,[-44+7,30],{label:'USB 3'}); rear('usb3b',ZB+27,-11.85,33,2.3,154,[-44,23],{label:'USB 3'});
    rear('eth',ZB+45.75,-6.6,30,2.7,176,[-28,14],{label:'Ethernet'});
  });
  return R;
}
// Cable bay: every plug and bend stays inside. Cables leave through the gate at the rear, one row (server) or three rows (all).
// Channels across Y: Pi 1 has 14, 22, 30. Pi 2 has 42, 50, 58.
// The short bay takes slim Ethernet cables with short plugs and no USB.
export const XBAY=167.6, XSHORT=141.2;
// One bundle: [y,z] of each cable in the single arch. The bottom cables are in the middle lanes, USB 2 above them, then USB 3 at the sides and Ethernet on top
const BUNDLE=[{usbc:[22.9,5.2],hdmi0:[29.1,5],hdmi1:[32.9,5],audio:[26.2,8.9],usb2b:[30.1,9.1],usb2a:[34,9.1],usb3b:[23.2,11.4],usb3a:[27.6,12.9],eth:[33.1,14.1]},
              {usbc:[39.15,5.2],hdmi0:[43.05,5],hdmi1:[49.1,5],audio:[45.8,8.9],usb2b:[38,9.1],usb2a:[41.9,9.1],usb3b:[44.4,12.9],usb3a:[48.8,11.4],eth:[38.9,14.1]}];
// The short bay is too short for that. There the bottom cables use their usual lanes and come together after the guides
const BUNDLE_S=[{usbc:[22,5.2],hdmi0:[26,5],hdmi1:[29.9,5],audio:[28,8.7],eth:[33.6,9.5]},{usbc:[42.1,5.2],hdmi0:[46,5],hdmi1:[50,5],audio:[44,8.7],eth:[38.4,9.5]}];
// Cable ties. ax 'x': an upright loop at that depth. ax 'z': a level loop round the cables that come down at the rear. bar: y of the guide that the tie goes through
export function ties(bay,isNew){ const [gate,dp]=bay.split('-'), sh=dp=='short', B=['usbc','hdmi0','hdmi1','audio'], U=['usb2a','usb2b','usb3a','usb3b'], of=(p,l)=>l.map(n=>`pi${p}-${n}`), two=f=>[1,2].map(f);
  if(!bay)return two(p=>({ax:'x',at:isNew?81:95,ids:of(p,B),...(isNew?{bar:p==1?8.6:43.6}:{})}));
  const rear=sh?[]:two(p=>({ax:'z',at:gate=='bundle'?31+5*p:36,ids:of(p,isNew&&gate!='server'?[...U,'eth']:U)}));
  if(!isNew)return [...two(p=>({ax:'x',at:93,ids:of(p,B)})),...rear];
  const x=sh?109.6:136, low=(bar,...ids)=>({ax:'x',at:x,bar,ids});
  if(gate=='server')return [low(18,...of(1,B)),low(46,...of(2,B))];
  if(gate=='all'||sh)return [low(18,...of(1,['usbc','hdmi0'])),low(36,...of(1,['hdmi1','audio']),...of(2,['usbc','audio'])),low(54,...of(2,['hdmi0','hdmi1'])),...rear,...(gate=='bundle'?[{ax:'x',at:XSHORT+13,ids:two(p=>of(p,[...B,'eth'])).flat()}]:[])];
  return [low(36,...two(p=>of(p,B)).flat()),...rear,{ax:'x',at:(sh?XSHORT:XBAY)+13,ids:two(p=>of(p,[...B,...U,'eth'])).flat()}] }
const LANES=['14','22','30','42','50','58'];
export function bayRoutes(ZB,key){
  // '-g' at the end: the new interiors. Their guides are longer, so the cables are in their lanes earlier
  const g=key.endsWith('-g'), [gate,dp]=key.split('-'), sh=dp=='short', X0=g&&sh?84:92, X1=g?(sh?102:129):sh?124:136, XB=sh?XSHORT:XBAY;
  const R=[], T=ZB>50, B=T?17:9.5, all=gate=='all', one=gate=='bundle', ROW=sh?109.6:136, rows=all||one?[0,6.4,12.8]:[0,0,0];
  YP.forEach((y,k)=>{ const pi=k+1, C=k?{usbc:[42,0],hdmi0:[50,0],hdmi1:[58,0],audio:[42,1],usb2a:[58,1],usb2b:[50,1],usb3a:[58,2],usb3b:[50,2],eth:[42,2]}
                                        :{usbc:[14,0],hdmi0:[22,0],hdmi1:[30,0],audio:[30,1],usb2a:[22,1],usb2b:[14,1],usb3a:[22,2],usb3b:[14,2],eth:[30,2]};
    if(!all&&!one)Object.assign(C,k?{eth:[58,0],hdmi1:[50,0],audio:[50,0]}:{eth:[30,0],hdmi1:[22,0],audio:[22,0]});
    const add=(n,o)=>R.push({id:`pi${pi}-${n}`,kind:n,pi,...o});
    const out=(n,r)=>{ if(one){ const [c,z]=(sh?BUNDLE_S:BUNDLE)[k][n]??BUNDLE[k][n]; return {c,z,tail:[[END,c,z],[END,c,z+DROP]],tr:[24]} }
      const [c,row]=C[n], z=3.2+r+rows[row], j=LANES.indexOf(String(c)), d=(j-2.5)*(all?19:12)+(all?[0,-6,6][row]:0); return {c,z,tail:[[XB+8,c,z],[XB+68,36+d,r+.2],[END,36+d,r+.2],[END,36+d,DROP]],tr:[24,24,24]} };
    const bottom=(n,x,yo,mouth,body,r,floor,lane,xl,rad,o)=>{ const t=mouth-body, q=out(n,r);
      add(n,{mouth:[x,y+yo,mouth],fwd:UP,body,r,where:'bottom',path:fillet([[x,y+yo,t],[x,y+yo,floor],[xl,y+lane,floor],[X0,y+lane,floor],...(one&&sh?[[X1,C[n][0],3.2+r+rows[C[n][1]]],[117,C[n][0],3.2+r+rows[C[n][1]]],[130,q.c,q.z]]:one&&n=='audio'?[[X1,q.c,10.7],[ROW+7,q.c,10.7],[ROW+15,q.c,q.z]]:[[X1,q.c,q.z]]),...q.tail],[rad,T?17:10,24,24,...(one&&sh?[14,14]:one&&n=='audio'?[24,24]:[]),...q.tr]),...o})};
    bottom('usbc',11.2,-1.6,ZB-1.2,30,2,6.2,-9.6,T?33:25,B,{label:'Power in, USB-C'});
    bottom('hdmi0',26,-1.5,ZB-1.4,30,1.8,6.1,-5.6,T?47:40,B,{label:'HDMI 0'});
    bottom('hdmi1',39.5,-1.5,ZB-1.4,30,1.8,6.1,-1.8,T?60.5:54,B,{label:'HDMI 1'});
    bottom('audio',54,-3,ZB-2.5,27,1.5,9.9,-3.7,T?75:72,T?16:8,{label:'Audio'});
    const rear=(n,z,yo,body,r,xd,ym,o)=>{ const x=88+body, yy=y+yo, q=out(n,r); // straight out, bend down beside the fin, bend out through the gate
      add(n,{mouth:[88,yy,z],fwd:IN,body,r,where:'rear',path:fillet([[x,yy,z],...(ym?[[x+(k?4.5:6),yy,z],[xd,ym,z]]:[[xd,yy,z]]),[xd,q.c,q.z],...q.tail],[...(ym?[k?15:one?18:19,17]:[18]),ym?17:18,...q.tr]),...o})};
    if(!sh){ rear('usb2a',ZB+9,-4.15,33,1.9,139.8,0,{label:'USB 2'}); rear('usb2b',ZB+9,-11.85,33,1.9,139.8,0,{label:'USB 2'});
    rear('usb3a',ZB+27,-4.15,33,2.3,k?146:145,0,{label:'USB 3'}); rear('usb3b',ZB+27,-11.85,33,2.3,k?146.8:145,0,{label:'USB 3'});
    } if(sh){ const yy=y-6.6,z=ZB+45.75,q=out('eth',1.8); // slim cable: down, a little forward, then out
      add('eth',{mouth:[88,yy,z],fwd:IN,body:24,r:1.8,where:'rear',path:fillet([[112,yy,z],[128,yy,z],[118.5,q.c,q.z],...q.tail],[14,15,...q.tr]),label:'Ethernet'}) }
    else rear('eth',ZB+45.75,-6.6,30,2.7,one?145:k?(all?141.6:141):145.5,k?(one?39.4:all?40.1:0):30.3,{label:'Ethernet'});
  });
  if(sh)R.push(...bayRoutes(ZB,'all').filter(c=>/^usb[23]/.test(c.kind)));   // never connected in the short bay
  return R;
}
// Button leads: 28 AWG pairs. Pin 5 = GPIO3, pin 9 = GND, both in the lower pin row. The switch is turned 90 degrees:
// one pole above the other, COM at y-4.7, NO in the centre.
export const BTN={x:10.35,y:6.3,z:113.6};
export function leads(){
  const L=[];
  YP.forEach((y,k)=>[[5,13.45,0],[9,18.53,-4.7]].forEach(([pin,px,dy],j)=>{
    const s=[BTN.x,BTN.y+dy,BTN.z+(k?2.415:-2.415)], z=ZB+51.23, tail=y-2.7-14, off=j*1.5;
    const mid=k?[[16.5+off,10,117.3+off*.6],[17.5+off,21,118.6-off*.5],[18+off,32,118.4-off*.5],[px+1,tail-1.5,114-off]]:[[16+j*4.5,3.8-j*1.4,111],[17+j*4.6,1.8,108.6]];
    L.push({id:`lead-${k+1}-${pin}`,pi:k+1,pin,r:.6,start:s,mid,tail:[px,tail,z],plugFwd:[0,1,0]});
  })); return L;
}
