// Viewer motion test. Run it in the page: load this file, then motionTest(). Every mode and shell switch, complete and interrupted.
// A move is one continuous rise or fall of the shell. Jumps are moves of more than 12 mm up or .5 mm sideways in one 20 ms frame.
window.motionTest=(opt={})=>{ const a=__app,dt=.02,R=a.R.render,click=q=>document.querySelector(q).click(); a.R.render=()=>{};
  const go={closed:()=>{if(a.S.mode!='closed')a.setMode('closed')},explode:()=>{if(a.S.mode!='explode')a.setMode('explode')},wiring:()=>{if(a.S.mode!='wiring')a.setMode('wiring')},solid:()=>click('[data-shell=solid]'),ghost:()=>click('[data-shell=ghost]'),off:()=>click('[data-shell=off]'),button:()=>click('[data-view=button]')};
  const seen=()=>{let n=0;a.SCR.forEach(s=>{let v=1,o=s.out;while(o){v=v&&o.visible;o=o.parent}n+=v?1:0});return n};
  const run=(T,full)=>{const p=a.G.shell.position;let x=p.x,y=p.y,dir=0,ref=y,mv='',jump=0,both=0,scr=0,cap=a.G.cap.position.x;for(let t=0;t<T;t+=dt){a.frame(dt);const dy=p.y-y,dx=p.x-x;if(Math.abs(dy)>12||Math.abs(dx)>.5)jump++;if(Math.abs(dy)>.05&&Math.abs(dx)>.01)both++;
      if(Math.abs(p.y-ref)>3){const d=Math.sign(p.y-ref);if(d!=dir){dir=d;mv+=d>0?'U':'D'}ref=p.y}else if(dir&&(p.y-ref)*dir>0)ref=p.y; x=p.x;y=p.y;scr=Math.max(scr,seen()); if(full&&t>1&&!a.live.size)break}return{mv,jump,both,scr}};
  const reset=()=>{a.S.keep=null;if(a.S.mode!='closed'){a.setMode('closed');run(25,1)}go.solid();run(8,1)};
  const st={C:[],Cg:['ghost'],Co:['off'],E:['explode'],W:['wiring'],Ws:['wiring','solid'],Wo:['wiring','off'],oW:['off','wiring'],oE:['off','explode'],B:['button']}, act=['closed','explode','wiring','solid','ghost','off','button'], out=[];
  for(const s in st)for(const k of act){ if(opt.only&&!opt.only.includes(s))continue; reset(); for(const q of st[s]){go[q]();run(25,1)} const m0=a.S.mode; if(m0=='explode'&&['solid','ghost','off'].includes(k))continue;
    if(opt.cut)for(const c of opt.cut){ reset();for(const q of st[s]){go[q]();run(25,1)} go[k]();const r1=run(c);const back=opt.then??'wiring';go[back]();const r2=run(25,1);out.push([s,k+'@'+c+'>'+back,r1.mv+'|'+r2.mv,r1.jump+r2.jump,r1.both+r2.both,a.S.mode+'/'+a.S.shell]) }
    else{ go[k]();const r=run(25,1);out.push([s,k,r.mv,r.jump,r.both,a.S.mode+'/'+a.S.shell,r.scr]) } }
  a.R.render=R; a.wake(); return out.map(o=>o.join(' ')).join('\n') };
