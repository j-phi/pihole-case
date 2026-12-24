"""Snap sled: can the board go in under the fixed hooks and swing down over the pins, and can the cap go on?"""
from case import *
import sys
set_raise('A'); yp=YA; s=sled(yp,'snap'); B=board(yp); b=B['pcb']+B['metal']+B['dark']+B['chips']; bad=0
def at(m,a,dy,dz):   # tilt about the lower rear edge of the board, then shift
    return m.translate((0,-(yp+PCB_T),-ZB)).rotate((a,0,0)).translate((0,yp+PCB_T+dy,ZB+dz))
prev=(0,0)
for a in (0,1,2,3,4,5,6,8,10,12,15,20,25,30):
    best=min(((s^at(b,a,dy,dz)).volume(),abs(dy-prev[0])+abs(dz-prev[1]),dy,dz) for dy in np.arange(-1.2,.31,.1) for dz in np.arange(-.3,1.3,.1))
    ok=best[0]<.02; bad+=not ok; prev=best[2:]; print(f'tilt {a:2d} deg: overlap {best[0]:.3f} mm3 at dy {best[2]:.1f} dz {best[3]:.1f}','ok' if ok else 'FAIL')
c=cap(yp); y0=yp-CAP_T-.15
arm=U([box(x-.1,x+ARM_W+.1,y0-3,y0+.1,ZB+50,ZB+60) for x in ARM_X])
for d in (0,.05,.5,1,1.5,2,3,4,6):       # push the cap on: only the arm catches may touch it, by less than they can bend
    o=s^c.translate((0,-d,0)); r=(o-arm).volume(); h=o.bounding_box(); w=(h[5]-h[2]) if o.volume()>1e-4 else 0
    ok=r<.01 and w<.65 and (d or w==0); bad+=not ok; print(f'cap {d} mm above seat: arm must bend {w:.2f} mm, other contact {r:.3f}','ok' if ok else 'FAIL')
L=PCB_T+STANDOFF+CAP_T+.15; print(f'arm strain at .6 mm: {1.5*ARM_T*.6/L**2*100:.1f} %'); print('SNAP FAILURES',bad); sys.exit(bad>0)
