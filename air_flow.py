"""Paths of the air through the case, for the Heat view in the viewer. Writes web/flow.json and air-flow-results.txt.
Air next to a warm surface is lighter and rises. This makes a flow that comes in through the lower holes and goes out through the roof.
The flow is solved on a 2.2 mm grid of the real parts: every hole, both boards, sleds, caps, base and cable exit. The air cannot go through a part.
This is a simple model: the speed is proportional to the force (no turbulence, no swirls). It shows the paths. The total flow comes from thermal_cap.py.
Run thermal_map.py first. Takes under a minute."""
import base64, json, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np, scipy.sparse as sp
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from scipy.sparse.linalg import cg
import case
from case import build, board, gate, set_raise, set_variant, STYLES, YP, YIN, U
H=2.2; TR=25.; FILM=5.; HOLE=.12                                          # grid, room, thickness of the warm layer on a surface (mm), how easily air goes through a hole (most of the resistance is there)
LINES={'':110,'short':120,'full':130,'free':120}; NP=36         # number of paths, points on each path
raw=lambda s:np.frombuffer(zlib.decompress(base64.b64decode(s)),np.uint8)/255*70+20
def raster(m,xs,ys,zs):               # solid or not, at each point of a grid
    o=np.zeros((len(xs),len(ys),len(zs)),bool); k=xs[1]-xs[0]
    for q,z in enumerate(zs):
        im=np.zeros((len(ys),len(xs)),bool)
        for p in m.slice(float(z)).to_polygons():
            i=Image.new('1',(len(xs),len(ys))); ImageDraw.Draw(i).polygon([((a-xs[0])/k,(b-ys[0])/k) for a,b in p],fill=1); im^=np.array(i)
        o[:,:,q]=im.T
    return o
def solve(var):
    free=var=='free'; bay='full' if free else var
    ps=build({'A':STYLES['A']},'snap','slide',bay)['A']; set_variant('slide',bay); set_raise('A'); d={n:m for n,m,_ in ps}; ZB,XR,X0,X1=case.ZB,case.XR,case.X0,case.X1
    pi=[U([v for k,v in board(y).items() if k not in('reserve','tails')]) for y in YP]; fixed=U([m for n,m in d.items() if n not in('shell','accent-button-cap','switch')]+pi+([gate('all')] if bay else []))
    lo=np.array([X0-26,-26,0.]) if free else np.array([X0-4.4,-4.4,0.]); hi=np.array([112,YIN+26,150.]) if free else np.array([XR+4.4,YIN+4.4,case.ZTOP+4.4])
    n=np.ceil((hi-lo)/H).astype(int); f=[lo[i]+H/4+H/2*np.arange(2*n[i]) for i in range(3)]      # two samples for each cell and direction
    S=raster(fixed,*f); 
    if not free: S|=raster(d['shell'],*f)
    S[:,:,f[2]<3]|=(f[0]>X0)[:,None,None]&(f[0]<X1)[:,None,None]
    B=raster(U(pi),*f); c=[lo[i]+H*(np.arange(n[i])+.5) for i in range(3)]; block=lambda a:a.reshape(n[0],2,n[1],2,n[2],2)
    op=1-block(S).mean((1,3,5)); air=op>.3                                # open share of each cell
    J=json.load(open('web/heat.json')); lv=1; Tp=raw(J['parts']).reshape(56,85,3)[...,lv]; Tb=raw(J['board']).reshape(56,85,3)[...,lv]; F=raw(J['field']).reshape(8,32,46,3)[...,lv]; dT=J['levels'][lv]['air']-TR
    X,Y,Z=np.meshgrid(*c,indexing='ij'); dist,ix=distance_transform_edt(air,sampling=H,return_indices=True)      # nearest surface and its temperature
    xs,ys,zs=[a[tuple(ix)] for a in (X,Y,Z)]; isB=(block(B).mean((1,3,5))>.2)[tuple(ix)]; i=np.clip(xs,0,84.9).astype(int); j=np.clip(zs-ZB,0,55.9).astype(int)
    lay=np.array(J['lay']); k=np.abs(ys[...,None]-lay).argmin(-1); Ts=np.where(isB,np.maximum(Tp[j,i],Tb[j,i]),F[k,np.clip(zs/4,0,31).round().astype(int),np.clip((xs+14)/4,0,45).round().astype(int)])
    base=TR+dT*np.where(X<92,np.clip((Z-20)/90,0,1),.5*np.clip((Z-20)/90,0,1))*(0 if free else 1)
    T=np.where(air,base+np.maximum(Ts-base,0)*np.exp(-np.maximum(dist-H/2,0)/FILM),TR); 
    if not free: T[(X<X0-2.5)|(Y<-3)|(Y>YIN+3)|(Z>case.ZTOP)|(X>XR+.5)]=TR
    # conductance of each face: open share of the two cells next to it; slower along a surface
    K=op*np.where(dist<H*1.1,.45,1.)
    if not free: K[(X<X0)|(X>X1)|(Y<0)|(Y>YIN)|(Z>case.ZRI)]*=HOLE
    N=n.prod(); I=np.arange(N).reshape(n); L=sp.csr_matrix((N,N)); rhs=np.zeros(N); G=[]; bu=(T-TR)
    for a in range(3):
        u,v=[np.moveaxis(q,a,0) for q in (I,I)]; Q=np.moveaxis(K,a,0); s1=np.moveaxis(S.reshape(S.shape),a,0); s=[q.reshape(-1) for q in (u[:-1],v[1:])]
        m=1-(s1[1:-1:2]|s1[2::2]); w=[n[q] for q in range(3) if q!=a]; g=m.reshape(n[a]-1,w[0],2,w[1],2).mean((2,4))*2*Q[:-1]*Q[1:]/(Q[:-1]+Q[1:]+1e-9); G.append(g)
        A=sp.coo_matrix((g.ravel(),s),(N,N)); L=L-A-A.T; L=L+sp.diags(np.bincount(s[0],g.ravel(),N)+np.bincount(s[1],g.ravel(),N))
        if a==2: b=g*(np.moveaxis(bu,2,0)[:-1]+np.moveaxis(bu,2,0)[1:])/2; np.add.at(rhs,s[0],-b.ravel()); np.add.at(rhs,s[1],b.ravel())
    e=np.zeros(n); e[0]=e[-1]=1; e[:,0]=e[:,-1]=1; e[:,:,-1]=1; e*=op*4; dg=e.ravel()+1e-9; L=(L+sp.diags(dg)).tocsr(); M=sp.diags(1/L.diagonal())      # the outside is still air
    p,info=cg(L,rhs,rtol=1e-6,maxiter=6000,M=M); assert info==0; p=p.reshape(n); V=[]
    for a in range(3):
        q=np.moveaxis(p,a,0); g=G[a]*(q[:-1]-q[1:]); 
        if a==2: g=g+G[2]*(np.moveaxis(bu,2,0)[:-1]+np.moveaxis(bu,2,0)[1:])/2
        z=np.zeros((1,*g.shape[1:])); V.append(np.moveaxis(np.concatenate([z,g,z]),0,a))
    out=e*p; V[0][0]=-out[0]; V[0][-1]=out[-1]; V[1][:,0]=-out[:,0]; V[1][:,-1]=out[:,-1]; V[2][:,:,-1]=out[:,:,-1]
    def vel(P):                                                          # exact on the cell faces, so that a path never goes through a part
        q=(P-lo)/H; i=np.clip(q.astype(int),0,n-1); r=q-i; o=[]
        for a in range(3): j=i.copy(); j[:,a]+=1; o.append(V[a][tuple(i.T)]*(1-r[:,a])+V[a][tuple(j.T)]*r[:,a])
        return np.stack(o,1)
    # start points: equal shares of the air that comes in. Follow each one until it leaves the grid
    rg=np.random.default_rng(3); m=round(LINES[var]*1.15)
    if free: w=np.maximum(V[2][:,:,int(44/H)],0)*((c[0]>-8)&(c[0]<92))[:,None]*(np.abs(c[1][None]-39.5)<36); lvl=44.
    def pick(w,k): s=np.cumsum(w.ravel()); return np.unravel_index(np.searchsorted(s,(np.arange(k)+rg.random(k))/k*s[-1]),w.shape)
    if free: a,b=pick(w,m); P=np.stack([c[0][a],c[1][b],np.full(m,lvl)],1); tot=w.sum(); src={}
    else:
        z0=c[2]<60; fa=[('front',0,int((X0-1.2-lo[0])/H),1),('side',1,int((-1.4-lo[1])/H),1),('side',1,int((YIN+1.4-lo[1])/H)+1,-1)]; W=[np.maximum(sg*np.take(V[ax],ii,ax),0)*z0 for _,ax,ii,sg in fa]; t=[q.sum() for q in W]; tot=sum(t); P=[]
        src={'front':t[0]/tot,'near side':t[1]/tot,'far side':t[2]/tot}
        for (nm,ax,ii,sg),q,k in zip(fa,W,np.round(np.array(t)/tot*m).astype(int)):
            a,b=pick(q,k); r=np.empty((k,3)); r[:,ax]=lo[ax]+ii*H; o=[x for x in range(3) if x!=ax]; r[:,o[0]]=c[o[0]][a]; r[:,o[1]]=c[o[1]][b]; P.append(r)
        P=np.concatenate(P)
    P=P+rg.uniform(-.3,.3,P.shape); paths=[]
    def follow(P,sg):
        R=[P.copy()]; live=np.ones(len(P),bool); tm=[np.zeros(len(P))]
        for _ in range(2600):
            v=sg*vel(P); s=np.linalg.norm(v,axis=1); live&=s>1e-9; h=.35*H/np.maximum(s,1e-9); mid=P+v*h[:,None]/2; v2=sg*vel(np.clip(mid,lo+1e-6,hi-1e-6)); v=np.where((np.linalg.norm(v2,axis=1)>1e-9)[:,None],v2,v); h=.35*H/np.maximum(np.linalg.norm(v,axis=1),1e-9)
            P=np.where(live[:,None],P+v*h[:,None],P); live&=((P>lo+.01)&(P<lo+n*H-.01)).all(1); R.append(P.copy()); tm.append(tm[-1]+np.where(live,h,0))
            if not live.any(): break
        return np.array(R),np.array(tm),live
    R,tm,live=follow(P,1); Rb,tb,_=follow(P,-1); keep=[]; ends={'roof':0,'upper holes':0,'other':0}; near=loops=0; end=[]
    for q in range(len(P)):
        fw=np.unique(tm[:,q],return_index=True)[1]; bw=np.unique(tb[:,q],return_index=True)[1][::-1]; r=np.concatenate([Rb[bw,q],R[fw[1:],q]]); tt=np.concatenate([-tb[bw,q],tm[fw[1:],q]])
        if live[q] or len(r)<20: ends['other']+=1; continue
        top=r[-1,2]>(140 if free else case.ZTOP); up=r[-1,2]>85; ends['roof' if top else 'upper holes' if up else 'other']+=1
        if not up: continue
        if -np.minimum(np.diff(r[:,2]),0).sum()>25: loops+=1; continue           # goes round in the cable bay first: not drawn
        i=np.clip(((r-lo)/H).astype(int),0,n-1); Tq=T[tuple(i.T)].copy(); st=np.exp(-np.linalg.norm(np.diff(r,axis=0),axis=1)/60)
        for a in range(1,len(Tq)): Tq[a]=max(Tq[a],TR+(Tq[a-1]-TR)*st[a-1])            # the air keeps its heat for a while
        end.append(Tq[-1]); hot=isB[tuple(i.T)]&(dist[tuple(i.T)]<9)&air[tuple(i.T)]; near+=hot.any()
        # outside: the air comes from around the case, and the warm air rises and draws together
        if not free:
            dr=r[0]-r[4]; dr/=np.linalg.norm(dr)+1e-9; s=np.linspace(1,0,9)[:-1,None]; pre=r[0]+dr*20*s+np.array([0,0,-9.])*s**2; pre[:,2]=np.maximum(pre[:,2],2.5); sp0=(tt[4]-tt[0])/max(np.linalg.norm(r[4]-r[0]),.1); tpre=tt[0]-20*s[:,0]*sp0*1.6; r=np.concatenate([pre,r]); tt=np.concatenate([tpre,tt]); Tq=np.concatenate([np.full(8,TR),Tq])
        dr=r[-1]-r[-5]; dr/=np.linalg.norm(dr)+1e-9; s=np.linspace(0,1,14)[1:,None]; e0=r[-1]; hh=30 if free else 46; ctr=np.array([42,39.5,0]); post=e0+dr*np.array([1,1,0])*14*(1-np.exp(-3*s))+np.array([0,0,1])*hh*(s if top else s**1.5)+(ctr-e0)*np.array([1,1,0])*.16*s**1.5; sp1=np.median(np.diff(tt[-12:]))/(.35*H); r=np.concatenate([r,post]); tt=np.concatenate([tt,tt[-1]+np.cumsum(np.full(13,hh/13*sp1))]); Tq=np.concatenate([Tq,TR+(Tq[-3:].mean()-TR)*(1-.6*s[:,0])])
        L0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))]; g=np.linspace(0,L0[-1],NP*6); r=np.stack([np.interp(g,L0,r[:,a]) for a in range(3)],1); tt=np.interp(g,L0,tt); Tq=np.interp(g,L0,Tq)
        sm=gaussian_filter1d(r,2.2,axis=0,mode='nearest'); Tq=gaussian_filter1d(Tq,3,mode='nearest'); Tq[int(NP*3):]=np.maximum(Tq[int(NP*3):],TR); j=np.linspace(0,NP*6-1,NP).round().astype(int); keep.append(np.c_[sm[j],tt[j],Tq[j]])
    A=np.array(keep); t=A[:,:,3]-A[:,:1,3]; sc=np.median(t[:,-1]); t=(t/sc).clip(0,2.5)      # 1 = the usual time for the full path
    # x, height, -y as in the viewer. 16 bits over 400 mm
    P3=np.stack([A[:,:,0],A[:,:,2],-A[:,:,1]],-1); q=np.round((P3+150)/400*65535).astype('<u2'); f=np.round(((A[:,:,4]-TR)/dT/3).clip(0,1)*255).astype(np.uint8); tb=np.round(t/2.5*65535).astype('<u2')
    bal=abs(V[0][-1].sum()-V[0][0].sum()+V[1][:,-1].sum()-V[1][:,0].sum()+V[2][:,:,-1].sum())/tot
    txt=f"{var or 'open rear':<10} {len(A)} paths, balance error {bal:.1e}, in: "+(', '.join(f'{k} {v:.0%}' for k,v in src.items()) or 'from all sides')+f"; out: "+', '.join(f'{k} {v/len(P):.0%}' for k,v in ends.items())+f"; {loops} more circle in the case; paths that touch a board {near/max(1,len(A)):.0%}; air that leaves {np.mean(end):.0f} C (thermal_cap.py: {TR+dT:.0f} C)"
    return var,dict(n=len(A),p=base64.b64encode(zlib.compress(q.transpose(2,0,1).tobytes(),9)).decode(),t=base64.b64encode(zlib.compress(tb.tobytes(),9)).decode(),f=base64.b64encode(zlib.compress(f.tobytes(),9)).decode()),txt,A
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(solve,LINES))
    json.dump(dict(np=NP,sets={r[0] or 'open':r[1] for r in R}),open('web/flow.json','w'),separators=(',',':')); s='\n'.join(r[2] for r in R); open('air-flow-results.txt','w').write(s+'\n'); print(s)
    import os; print(os.path.getsize('web/flow.json')//1024,'KB')
