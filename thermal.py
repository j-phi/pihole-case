"""Steady-state estimate. chip = room + local case-air rise + R(P)*P"""
import numpy as np, json
A=json.load(open('models/vent_area_mm2.json')); rng=np.random.default_rng(1); N=4000
REAR=lambda s:0 if '+' in s else 2*21.6*(45+(8 if s=='A' else 0))*0.7     # open area under the ports, 30 % lost to cables. The cable bay closes it
def solve(P,Tr,s,R0=7.7,flow=1.,frac=.6,U=5.):
    ai=(A[s+'_low']+REAR(s))*1e-6; ao=(A[s+'_roof']+A[s+'_up'])*1e-6
    Ae=1/np.sqrt(1/ai**2+1/ao**2); lo,hi=np.zeros_like(R0*1.),np.full_like(R0*1.,120.)
    for _ in range(45):                      # exhaust rise dT: buoyant flow + wall loss = 2P
        d=(lo+hi)/2; q=1130*flow*.6*Ae*np.sqrt(2*9.81*.075*.7*d/(Tr+285))*d+U*.050*.6*d
        lo=np.where(q<2*P,d,lo); hi=np.where(q<2*P,hi,d)
    air=frac*d; return Tr+air+R0*(P/6.4)**-.2*P, air
if __name__=='__main__':
    mc=dict(R0=rng.normal(7.7,.9,N).clip(5.5,10),flow=rng.uniform(.6,1.3,N),frac=rng.uniform(.45,.85,N),U=rng.uniform(4,7,N))
    for s in ('A','A+short','A+full','A-117mm','A-117mm+short','A-117mm+full','B','C'):
        ai=A[s+'_low']+REAR(s); ao=A[s+'_roof']+A[s+'_up']
        print(f'Style {s}'+(' (125 mm)' if s.split('+')[0]=='A' else '')+f': intake {ai/100:.0f} cm2, exhaust {ao/100:.0f} cm2')
        for Tr in (25,30):
            row=[]
            for P in (3,3.5,4,6,7,8):
                t,a=solve(P,Tr,s); m,_=solve(P,Tr,s,**mc); row.append(f'{P}W {t:.0f} [{np.percentile(m,10):.0f}-{np.percentile(m,90):.0f}] air+{a:.0f}')
            f=lambda R:next(p for p in np.arange(9,2,-.05) if solve(p,Tr,s,R0=R)[0]<=80)
            print(f'  {Tr}C:',' | '.join(row),f'| max W for 80C: {f(7.7):.1f} ({f(8.85):.1f}-{f(6.55):.1f})')
