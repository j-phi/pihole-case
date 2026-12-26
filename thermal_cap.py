"""Temperature of the snap caps, in the closed 125 mm case with both Pis at the same power.
Heat conduction in the board (1 mm grid) and in the cap (3D grid), joined at the contact strip and the two pads.
The uncertain inputs are fitted to measured data. The results use 300 random cases that agree with it:
  1. Thermal images of a bare Pi 4 (raspberrypi.com, "Thermal testing Raspberry Pi 4", 2019, last firmware), idle and 60 s after a CPU load starts.
     MEAS has the temperature of 14 areas, read from the colors of the images. The scale starts at 35 C, so 35 means 35 or less.
  2. The heat sink temperatures in Raspberry Pi's white paper, as in thermal.py (chip 7.7 K/W).
Above 82 C the chip slows down, so the power goes down until the chip is at 82 C. Takes about a minute."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.optimize import least_squares
from scipy.stats import norm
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
PMIC,COIL=patch(9.5,11.5,5,5),patch(14.5,15.5,4,4)      # power chip and its coil, near USB-C
# area: centre x, z, width, height, idle C, load C
MEAS=dict(chip=(29,32.5,14,14,39.5,67.5),wifi=(11,43.5,7,8,37,50),power=(10,12,3,3,38.5,60.5),coil=(14.5,15.5,2,2,37.5,61),memory=(44.75,32.5,6,10,36,48),usb_chip=(58.5,24,4,4,36.5,43.5),net_chip=(58.5,38,3,3,35,41.5),
    header_front=(12,52.5,8,3,35.5,46),header_mid=(32,52.5,8,3,35,46),header_rear=(54,52.5,6,3,35,40.5),left_of_chip=(17,25,4,4,37,53.5),below_chip=(33,12,6,5,35.5,48),camera=(48,12,2,8,35,39),before_ports=(64,30,2,8,35,38.5))
AREAS={k:((abs(X-v[0])<=v[2]/2)&(abs(Z-v[1])<=v[3]/2)) for k,v in MEAS.items()}
# inputs, lowest and highest value
RANGE=dict(k=(20,90),h=(9,22),soc=(.3,.7),idle=(.3,1),pm=(.04,.2),ram=(.01,.12),usb=(.01,.08),net=(.01,.08),rj=(.5,8),rp=(0,12),eff=(.5,.9),port=(3,10),cab=(0,.04),box=(.7,1),desk=(.05,.8),
    cap=(.8,2.2),room=(20,25),pi=(2.0,2.8),pl=(5.4,7.2),gap=(.03e-3,.15e-3),kp=(.15,.25),hc=(6,12),plume=(.1,.6),flow=(.6,1.3),U=(4,7),base=(.1,.4))
KEYS=list(RANGE); unpack=lambda u:{k:RANGE[k][0]+(RANGE[k][1]-RANGE[k][0])*norm.cdf(v) for k,v in zip(KEYS,u)}
IB=np.arange(NX*NZ).reshape(NX,NZ)
def heat(P,s):                               # the chip takes a smaller share of the power at idle
    c=s['soc']*soc_part(P,s); return P*(c*CHIP+s['ram']*SINKS[1][0]+s['net']*SINKS[2][0]+s['usb']*SINKS[3][0]+s['pm']*(.55*PMIC+.45*COIL)+max(0,1-c-s['ram']-s['net']-s['usb']-s['pm'])/(NX*NZ))
def soc_part(P,s): return s['idle']+(1-s['idle'])*np.clip((P-2.4)/3.6,0,1)
def die(B,P,s): return (B*CHIP).sum()+s['rj']*s['soc']*soc_part(P,s)*P
def surface(B,P,s): return B+s['rp']*s['pm']*P*((PMIC>0)*.55+(COIL>0)*.45)      # board as a camera sees it, without the parts that stand up from it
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
    out=[]
    for T,P in ((idle,s['pi']),(T,s['pl'])):
        S=surface(T.reshape(NX,NZ),P,s)+s['room']; v={k:S[m].mean() for k,m in AREAS.items()}; v['chip']=die(T.reshape(NX,NZ),P,s)+s['room']; out.append(v)
    return out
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
        C=np.zeros((CX,CZ)); xi,_,zi=np.nonzero(full_mask()); np.add.at(C,(xi,zi),c); m=((X>67)|(Z<5)); return surface(B,P,s),np.where(MASK,C/CY,np.nan),die(B,P,s),d,s['cab']*(B-air)[m].sum()/m.sum()
    return die(B,P,s), B[:65,-1].mean(), c.max(), c.mean(), top
CASES=[(P,Tr) for Tr in (25,30,35) for P in (2.5,3,4,5,6)]
def misfit(u):                               # in standard deviations: distance from the usual inputs, then from the measured data
    s=unpack(u); a,b=bare(s); e=lambda t,m,d: (max(0,t-m) if m<=35 else t-m)/d
    return np.r_[u,[e(a[k],v[4],1.5) for k,v in MEAS.items()],[e(b[k],v[5],2.) for k,v in MEAS.items()],((solve(6.4,23,s,False)[0]-23)/6.4-7.7)/.9]
def fit(ex,n):                               # best inputs, and n random cases around them
    k=len(KEYS)
    def jac(u): f=[ex.submit(misfit,u+.02*sg*np.eye(k)[i]) for i in range(k) for sg in (1,-1)]; f=[q.result() for q in f]; return np.array([(f[2*i]-f[2*i+1])/.04 for i in range(k)]).T
    o=least_squares(misfit,np.zeros(k),jac=jac,max_nfev=14,xtol=1e-3,ftol=1e-3); J=jac(o.x); return o.x,o.x+np.random.default_rng(1).standard_normal((n,k))@np.linalg.cholesky(np.linalg.inv(J.T@J)).T
def job(u):
    s=unpack(u)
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
    n=int(sys.argv[1]) if len(sys.argv)>1 else 300
    with ProcessPoolExecutor(8) as ex: u0,U=fit(ex,n); J=list(ex.map(job,U,chunksize=4)); S=list(ex.map(bare,map(unpack,U),chunksize=8)); sink=list(ex.map(misfit,U,chunksize=8))
    print(f'{n} random cases that agree with the measured data. Values: median [10th to 90th percentile], C')
    print(f'{"Bare board":<14} {"idle":>14} {"image":>6} {"60 s of load":>14} {"image":>6}'); q=lambda v:'{:.0f} [{:.0f}-{:.0f}]'.format(*np.percentile(v,(50,10,90))); c=lambda v:f'{v:.0f}' if v>35 else '<35'
    for k,v in MEAS.items(): print(f'{k:<14} {q([a[k] for a,_ in S]):>14} {c(v[4]):>6} {q([b[k] for _,b in S]):>14} {c(v[5]):>6}')
    print('Chip with heat sinks, K/W  {:.1f} [{:.1f}-{:.1f}]   7.7 (thermal.py)'.format(*np.percentile([7.7+.9*m[-1] for m in sink],(50,10,90)))); print('Best inputs: '+', '.join(f'{k} {v:.3g}' for k,v in unpack(u0).items()))
    R=np.array([j[1] for j in J])
    print(f'{"Pi power":>9} {"room":>5} {"chip":>14} {"board edge":>14} {"cap, hottest":>14} {"cap, mean":>14}')
    for i,(P,Tr) in enumerate(CASES):
        f=lambda j:'{:.0f} [{:.0f}-{:.0f}]'.format(*np.percentile(R[:,i,j],(50,10,90))); print(f'{P:>7} W {Tr:>5} {f(0):>14} {f(1):>14} {f(2):>14} {f(3):>14}'+(f'   slowed to {np.median(R[:,i,5]):.1f} W' if np.median(R[:,i,5])<P-.05 else ''))
