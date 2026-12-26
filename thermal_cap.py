"""Temperature of the snap caps, in the closed 125 mm case with both Pis at the same power.
Heat conduction in the board (1 mm grid) and in the cap (3D grid), joined at the contact strip and the two pads.
Uncertain inputs vary at random. Only the cases that agree with measured data stay:
  1. Thermal images of a bare Pi 4 (raspberrypi.com, "Thermal testing Raspberry Pi 4", 2019, last firmware). Idle: chip about 40 C, header edge below 35 C.
     60 s after a CPU load starts: chip 64.8 C, header edge about 40 C, board at the rear mounting hole below 36 C.
  2. The heat sink temperatures in Raspberry Pi's white paper, as in thermal.py (chip 7.7 K/W).
Above 82 C the chip slows down, so the power goes down until the chip is at 82 C. Takes about a minute."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
from thermal import A, REAR
NX,NZ=85,56; T_PCB=1.4e-3; LIMIT=82
CX,CY,CZ=66,3,14; DZ=.6                      # cap grid: 1 x 1 x 0.6 mm, from x=0, z=50.6
def capmask():
    x=np.arange(CX)+.5; z=50.6+DZ*(np.arange(CZ)+.5); m=np.zeros((CX,CZ),bool)
    m|=((x>.4)&(x<65.4))[:,None]&((z>55.4)&(z<57.2)); m|=(((x>.4)&(x<6.6))|((x>58.6)&(x<65.4)))[:,None]&(z<57.2); m|=((x>28)&(x<42))[:,None]&(z>55.4)
    for h in (3.5,61.5): m&=~(((x[:,None]-h)**2+(z-52.5)**2)<1.35**2)      # pin holes
    return m
MASK=capmask()
def full_mask(): return np.repeat(MASK[:,None,:],CY,1)
X,Z=np.meshgrid(np.arange(NX)+.5,np.arange(NZ)+.5,indexing='ij')
def patch(cx,cz,w,d): m=((abs(X-cx)<w/2)&(abs(Z-cz)<d/2)).astype(float); return m/m.sum()
CHIP=patch(29.25,32.5,14,14); SINKS=[(CHIP,14*14,1700),(patch(44.75,32.5,10,14),140,1200),(patch(58.5,38,9,9),81,700),(patch(59.5,24,9,9),81,700)]
def sample(r): return dict(k=np.exp(r.uniform(np.log(25),np.log(70))),h=r.uniform(12,20),soc=r.uniform(.35,.6),rj=r.uniform(1,8),eff=r.uniform(.5,.9),port=r.uniform(4,9),cab=r.uniform(0,.04),box=r.uniform(.7,1),desk=r.uniform(.15,.6),
    cap=r.uniform(1.1,2.2),room=r.uniform(20,24),pi=r.uniform(2.0,2.4),pl=r.uniform(5.6,6.6),
    gap=r.uniform(.03,.15)*1e-3,kp=r.uniform(.15,.25),hc=r.uniform(6,12),plume=r.uniform(.1,.6),flow=r.uniform(.6,1.3),U=r.uniform(4,7),base=r.uniform(.1,.4))
IB=np.arange(NX*NZ).reshape(NX,NZ)
def heat(P,s): return P*(s['soc']*CHIP+.06*SINKS[1][0]+.06*SINKS[2][0]+.04*SINKS[3][0]+.12*patch(10,14,11,9)+(.72-s['soc'])/(NX*NZ))      # power chip near USB-C
def loss(P,s,sinks,back,box=1):
    h=s['h']*box*(P/6.4)**.2; g=np.full((NX,NZ),(1+back)*h*1e-6)+(X>67)*(s['port']-1)*h*1e-6+((Z>47)&(X>7)&(X<59))*.8*h*1e-6      # USB and Ethernet housings, GPIO pins
    g+=s['cab']*((X>67)|(Z<5))/((X>67)|(Z<5)).sum()                                          # heat that leaves through the cables
    for m,a,w in SINKS if sinks else (): g+=m*(w*s['eff']-a)*h*1e-6
    return g
def bare(s):                                 # flat on a desk, no heat sinks: steady idle, then 60 s of load
    n=NX*NZ; kt=s['k']*T_PCB; e=np.concatenate([IB[1:].ravel(),IB[:,1:].ravel()]); f=np.concatenate([IB[:-1].ravel(),IB[:,:-1].ravel()])
    L=sp.coo_matrix((np.full(2*len(e),-kt),(np.r_[e,f],np.r_[f,e])),(n,n)).tocsc(); L=L-sp.diags(np.asarray(L.sum(0)).ravel())
    g=loss(2.2,s,False,s['desk']).ravel(); T=splu((L+sp.diags(g)).tocsc()).solve(heat(s['pi'],s).ravel()); idle=T.copy()
    g=loss(6.,s,False,s['desk']).ravel(); C=(1.9e6*T_PCB*1e-6*s['cap']+(X>67)*11./((X>67).sum())+CHIP*1.5).ravel(); dt=5; lu=splu((L+sp.diags(g+C/dt)).tocsc()); q=heat(s['pl'],s).ravel()
    for _ in range(12): T=lu.solve(q+C/dt*T)
    c=CHIP.ravel(); f=lambda T,P:(s['room']+T@c+s['rj']*s['soc']*P, s['room']+T.reshape(NX,NZ)[7:59,-3:].mean(), s['room']+T.reshape(NX,NZ)[60:64,51:54].mean()); return f(idle,s['pi'])+f(T,s['pl'])
def rise(P,Tr,flow,U,s='A+full'):            # air temperature rise at the roof vents, as in thermal.py
    ai=(A[s+'_low']+REAR(s))*1e-6; ao=(A[s+'_roof']+A[s+'_up'])*1e-6; Ae=1/np.sqrt(1/ai**2+1/ao**2); lo,hi=0.,150.
    for _ in range(50):
        d=(lo+hi)/2; q=1130*flow*.6*Ae*np.sqrt(2*9.81*.075*.7*d/(Tr+285))*d+U*.050*.6*d; lo,hi=(d,hi) if q<2*P else (lo,d)
    return d
def solve(P,Tr,s,case=True,maps=False):                 # returns chip, board top edge (mean), cap maximum, cap mean, cap air
    n=NX*NZ; idc=-np.ones((CX,CY,CZ),int); full=np.repeat(MASK[:,None,:],CY,1); idc[full]=n+np.arange(full.sum()); N=n+full.sum()
    I,J,V=[],[],[]; b=np.zeros(N); dg=np.zeros(N)
    def link(i,j,g): i=np.ravel(i); j=np.ravel(j); g=np.broadcast_to(g,i.shape); I.extend((i,j)); J.extend((j,i)); V.extend((-g,-g)); np.add.at(dg,i,g); np.add.at(dg,j,g)
    ib=np.arange(n).reshape(NX,NZ); link(ib[1:],ib[:-1],s['k']*T_PCB); link(ib[:,1:],ib[:,:-1],s['k']*T_PCB)
    d=rise(P,Tr,s['flow'],s['U']) if case else 0; air=Tr+d*(s['base']+(1-s['base'])*Z/NZ); top=Tr+d
    g=loss(P,s,True,1,s['box'] if case else 1);          # in the case, the walls and the other board are warm
    q=heat(P,s)
    dg[:n]+=g.ravel(); b[:n]+=(g*air+q).ravel()
    if case:
        for ax,area,dist in ((0,DZ*1e-6,1e-3),(1,DZ*1e-6,1e-3),(2,1e-6,DZ*1e-3)):
            a=np.moveaxis(idc,ax,0); u,v=a[1:],a[:-1]; o=(u>=0)&(v>=0); link(u[o],v[o],s['kp']*area/dist)
            p=np.pad(a,((1,1),(0,0),(0,0)),constant_values=-1)               # free faces: to air that the board has heated
            for sh in (0,2):
                e=(a>=0)&(p[sh:sh+a.shape[0]]<0)
                if ax==1 and sh==2: zc=50.6+DZ*(np.arange(CZ)+.5); e=e&~np.broadcast_to((zc<56)[None,None,:],e.shape)      # contact faces
                i=a[e]; g1=s['hc']*area; ix=np.nonzero(e); xs=(np.arange(CX) if ax else None)
                xi=np.argwhere(idc>=0)[i-n][:,0]; j=ib[xi,NZ-1]
                dg[i]+=0; np.add.at(dg,i,g1); np.add.at(b,i,g1*(1-s['plume'])*top); I.append(i); J.append(j); V.append(np.full(len(i),-g1*s['plume']))
        zc=50.6+DZ*(np.arange(CZ)+.5); c=(idc[:,2,:]>=0)&(zc<56)[None,:]; xi,zi=np.nonzero(c); link(idc[xi,2,zi],ib[xi,zc[zi].astype(int)],DZ*1e-6/(s['gap']/.027+.5e-3/s['kp']))
    else: dg[n:]=1
    M=sp.csc_matrix((np.concatenate([*map(np.ravel,V),dg]),(np.concatenate([*map(np.ravel,I),np.arange(N)]),np.concatenate([*map(np.ravel,J),np.arange(N)]))),(N,N)); T=splu(M).solve(b)
    B=T[:n].reshape(NX,NZ); c=T[n:]
    if maps:                                 # fields for the viewer (thermal_map.py): board, cap by x and z, chip, air rise, heat into the cables
        C=np.zeros((CX,CZ)); xi,_,zi=np.nonzero(full_mask()); np.add.at(C,(xi,zi),c); m=((X>67)|(Z<5)); return B,np.where(MASK,C/CY,np.nan),(B*CHIP).sum()+s['rj']*s['soc']*P,d,s['cab']*(B-air)[m].sum()/m.sum()
    return (B*CHIP).sum()+s['rj']*s['soc']*P, B[:65,-1].mean(), c.max(), c.mean(), top
CASES=[(P,Tr) for Tr in (25,30,35) for P in (2.5,3,4,5,6)]
def fit(seed):                               # misfit to the measured data, in standard deviations
    s=sample(np.random.default_rng(seed)); a=bare(s); r=(solve(6.4,23,s,False)[0]-23)/6.4
    return (*a,r,((a[0]-40)/2)**2+(max(0,a[1]-35)/1.5)**2+((a[3]-64.8)/3)**2+((a[4]-40)/2)**2+(max(0,a[5]-36)/1.5)**2+((r-7.7)/.9)**2)
def job(seed):
    s=sample(np.random.default_rng(seed))
    out=[]
    for P,Tr in CASES:
        t=solve(P,Tr,s)
        if t[0]>LIMIT:
            lo,hi=.5,P
            for _ in range(7): m=(lo+hi)/2; lo,hi=(m,hi) if solve(m,Tr,s)[0]<LIMIT else (lo,m)
            P=lo; t=solve(P,Tr,s)
        out.append((*t,P))
    return s,out
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 8000
    with ProcessPoolExecutor(8) as ex:
        F=np.array(list(ex.map(fit,range(n),chunksize=25))); w=np.exp(-F[:,7]/2); w/=w.sum(); pick=np.random.default_rng(1).choice(n,300,p=w); u,c=np.unique(pick,return_counts=True)
        J=list(ex.map(job,map(int,u),chunksize=4))
    q=lambda v:'{:.0f} [{:.0f}-{:.0f}]'.format(*np.percentile(v,(50,10,90)))
    print(f'{n} random cases, {1/(w**2).sum():.0f} effective after the fit to the measured data. Values: median [10th to 90th percentile], C')
    print('Bare board, model and measured:'); [print(f'  {t:<34}{q(F[pick,i]):>14}   {m}') for i,t,m in ((0,'idle, chip','about 40'),(1,'idle, header edge','below 35'),(3,'60 s of load, chip','64.8'),(4,'60 s of load, header edge','about 40'),(5,'60 s of load, rear hole','below 36'))]
    print('  with heat sinks, chip, K/W        {:.1f} [{:.1f}-{:.1f}]   7.7 (thermal.py)'.format(*np.percentile(F[pick,6],(50,10,90)))); print('  board conductivity, W/mK          '+q([j[0]['k'] for j in J]))
    R=np.repeat(np.array([j[1] for j in J]),c,0)
    print(f'{"Pi power":>9} {"room":>5} {"chip":>14} {"board edge":>14} {"cap, hottest":>14} {"cap, mean":>14}')
    for i,(P,Tr) in enumerate(CASES):
        f=lambda j:'{:.0f} [{:.0f}-{:.0f}]'.format(*np.percentile(R[:,i,j],(50,10,90))); print(f'{P:>7} W {Tr:>5} {f(0):>14} {f(1):>14} {f(2):>14} {f(3):>14}'+(f'   slowed to {np.median(R[:,i,5]):.1f} W' if np.median(R[:,i,5])<P-.05 else ''))
