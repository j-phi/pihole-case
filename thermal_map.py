"""Temperature of every part, for the heat view in the viewer. Writes web/heat.json and thermal-map-results.txt. Takes under a minute.
Board, cap, chip and air rise come from thermal_cap.py: the median of the random cases that agree with Raspberry Pi's thermal images.
Shell, sleds and base: a heat balance at each point, from the air next to it and the heat that the boards radiate to it.
This is an estimate. The plastic parts have no measured data to compare with.
Case with full cable bay, 125 mm, both Pis at the same power, room at 25 C."""
import base64, json, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import gaussian_filter
from thermal_cap import fit, unpack, solve, LIMIT, NX, NZ, CX, CZ, DZ, X as BX, Z as BZ
TR=25.; LV=(('Idle',2.5),('Typical',4.),('Full load',6.)); ZB=56; YP=(22,57)
GX=np.arange(46)*4.-14; GZ=np.arange(32)*4.; LAY=(-1.5,11,21,30,45,56,65,73.5)       # grid of the field, and the Y position of each layer
HR,HI,HO,GAP=6.3,4.,10.,.027/.005     # W/m2K: radiation, air inside, air and radiation outside, air gap between board and sled
def job(u):
    s=unpack(u); out=[]
    for _,P in LV:
        r=solve(P,TR,s,maps=True)
        if r[2]>LIMIT:                # the chip slows down
            lo,hi=.5,P
            for _ in range(7): m=(lo+hi)/2; lo,hi=(m,hi) if solve(m,TR,s)[0]<LIMIT else (lo,m)
            P=lo; r=solve(P,TR,s,maps=True)
        wall=s['U']*.05*.6*r[3]       # heat through the shell, as in rise()
        out.append((*r,P,wall,s['base']))
    return out
def parts(B,chip,air):                 # surface of the parts that stand up from the board: heat sinks, sockets and pins
    P=B.copy(); on=lambda x0,x1,z0,z1: (BX>x0)&(BX<x1)&(BZ>z0)&(BZ<z1)
    P[on(20,38,23,42)]=chip                            # the heat sink on the processor is almost as hot as the chip
    for x0,x1,z0,z1 in ((38,51.5,23,42),(53,65,32,44),(53,65,18,30)): P[on(x0,x1,z0,z1)]=B[on(x0,x1,z0,z1)].mean()
    for q,f in ((on(65.5,85,36.5,56),.65),(on(68,85,0,36.5),.65),(on(5.5,17,0,7.5),.85),(on(21.5,44,0,7.5),.85),(on(49.5,58.5,0,14),.8),(on(44,49.5,0,24),.85),(on(0,6,16,40),.85)): P[q]=air+f*(P[q]-air)      # ASSUMED: metal and plastic sockets lose heat to the air. In the images they are cooler than the board
    return P
def view(src,dist):                   # share of the radiation from a source plane that each grid point sees, and its mean temperature
    xs,zs=np.arange(NX)[::4]+1.5,np.arange(NZ)[::4]+1.5+ZB; X,Z,A,B=np.meshgrid(GX,GZ,xs,zs,indexing='ij'); r2=(X-A)**2+(Z-B)**2+dist**2; F=dist**2/(np.pi*r2**2)*16; f=F.sum((2,3)).clip(0,1)
    t=src[:len(xs)*4,:len(zs)*4]; t=np.array([[src[i:i+4,j:j+4].mean() for j in range(0,NZ,4)] for i in range(0,NX,4)]); return f,(F*t).sum((2,3))/F.sum((2,3))
def fields(B,C,d,base):
    X,Z=np.meshgrid(GX,GZ,indexing='ij'); up=((Z-ZB)/NZ).clip(0,1); air=TR+d*np.where(Z<ZB,base*Z/ZB,base+(1-base)*up); air=TR+(air-TR)*(1-.4*((X-80)/36).clip(0,1))
    def over(src,fill):               # board or sled temperature on the grid; outside the board it fades to the air
        i=np.clip(X.astype(int),0,NX-1); j=np.clip((Z-ZB).astype(int),0,NZ-1); q=np.hypot(X-np.clip(X,0,NX),Z-ZB-np.clip(Z-ZB,0,NZ)); return fill+(src[i,j]-fill)*np.exp(-q/5)
    def wall(src,dist): f,t=view(src,dist); return (HI*air+HR*(f*t+(1-f)*air)+HO*TR)/(HI+HR+HO)
    near=wall(B,18.); f,t=view(B,22.); sl=lambda other: gaussian_filter(((HR+GAP)*over(B,air)+(3+HR)*other)/(3+2*HR+GAP),1.2)
    s1,s2=sl((3*air+HR*(f*t+(1-f)*air))/(3+HR)),sl(air); far=(HI*air+HR*(.8*s2+.2*air)+HO*TR)/(HI+HR+HO)
    ok=~np.isnan(C).all(1); cx=np.nanmean(C[ok],1); cap=over(B,air); k=(Z>102)&(X>-1)&(X<CX+1); cap[k]=np.interp(X[k],np.flatnonzero(ok)+.5,cx)
    roof=(8*(TR+d)+HR*.3*(B[:,-1].mean())+HO*TR)/(8+HR*.3+HO); L=np.stack([near,(near+air)/2,cap,s1,(s1+air)/2,cap,s2,far]); m=(Z>=112); L[:,m]=(TR+(roof-TR)*(1-.4*((X-80)/36).clip(0,1)))[m]; return L
q8=lambda a: np.round((a-20)/70*255).clip(0,255).astype(np.uint8)
z=lambda a: base64.b64encode(zlib.compress(a.tobytes(),9)).decode()
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex: _,U=fit(ex,80); J=list(ex.map(job,U))
    out=dict(tr=TR,x=[-14,4,46],z=[0,4,32],lay=LAY,levels=[]); BO,PA,FI=[],[],[]; txt=[f'Both Pis at the same power, {TR:.0f} C room. Median of the cases that agree with the measured data, C']
    for i,(n,P) in enumerate(LV):
        g=lambda k: np.median(np.array([j[i][k] for j in J]),0); B,C=g(0),np.median(np.array([j[i][1] for j in J]),0); d=g(3); L=fields(B,C,d,g(7)); BO.append(q8(B)); PA.append(q8(parts(B,g(2),TR+.6*d))); FI.append(q8(L))
        X=GX[:,None]; Z=GZ[None]; on=(X>0)&(X<85)&(Z>ZB)&(Z<108); wall,cab=g(6),2*g(4); tot=2*g(5); sh=wall/tot; ca=cab/tot
        r=dict(n=n,w=round(float(g(5)),1),chip=g(2),board=[B.min(),B.max()],cap=np.nanmax(C),sled=[L[3][on].min(),L[3][on].max()],shell=[L[[0,7]][:,:,1:].min(),L[[0,7]].max()],roof=L[0][2,29],base=L[3][5,1],air=TR+d,flow=dict(air=1-sh-ca,shell=sh,cables=ca))
        r=json.loads(json.dumps(r,default=lambda v: round(float(v),3))); r={k:([round(x) for x in v] if isinstance(v,list) else round(v) if k in('chip','cap','roof','base','air') else {a:round(b,2) for a,b in v.items()} if k=='flow' else v) for k,v in r.items()}
        out['levels'].append(r); txt.append(f"{n:<10}"+', '.join(f'{k} {v}' for k,v in r.items() if k!='n'))
    out['board']=z(np.stack(BO,-1).transpose(1,0,2)); out['parts']=z(np.stack(PA,-1).transpose(1,0,2)); out['field']=z(np.stack(FI,-1).transpose(0,2,1,3))      # x changes fastest, then z, then the layer
    json.dump(out,open('web/heat.json','w'),separators=(',',':')); open('thermal-map-results.txt','w').write('\n'.join(txt)+'\n'); print('\n'.join(txt)); import os; print(os.path.getsize('web/heat.json')//1024,'KB')
