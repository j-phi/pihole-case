"""Outlines of the engraved lettering and icons. Writes engrave.json, which case.py cuts into the parts.
Run only when you change the artwork: .venv/bin/python engrave.py
Needs Gotham Book and Medium in ~/Library/Fonts (or FONT_DIR). Only the outlines of the used words are saved.
Icons: arrows from Lucide (ISC licence), microSD card and tau mark drawn to match."""
import json, math, os
import numpy as np
from manifold3d import CrossSection as CS, OpType
from matplotlib.path import Path
from matplotlib.textpath import TextPath, text_to_path
from matplotlib.font_manager import FontProperties

DIR = os.environ.get('FONT_DIR', os.path.expanduser('~/Library/Fonts'))
BOOK, MED = (FontProperties(fname=f'{DIR}/Gotham-{w}.otf') for w in ('Book', 'Medium'))

# ---- basics. Local coordinates: x right, y up, mm. No curve is more than TOL from its polygon, thus no flat parts show
TOL = .003
def union(l): return CS.batch_boolean(l, OpType.Add)
def curve(p):                # points of a Bezier curve of any degree, without the first point
    p = np.array(p, float); n = len(p)-1
    if n == 1: return [tuple(p[1])]
    d = np.abs(np.linalg.norm(p[2:]-2*p[1:-1]+p[:-2], axis=1)).max()*n*(n-1); k = max(4, math.ceil(math.sqrt(d/(8*TOL)))); out = []
    for t in np.linspace(0, 1, k+1)[1:]:
        q = p
        while len(q) > 1: q = q[:-1]*(1-t)+q[1:]*t
        out.append(tuple(q[0]))
    return out
def outlines(c, size, f):    # the true curves of one letter
    out = []
    for v, code in TextPath((0, 0), c, size=size, prop=f).iter_segments(simplify=False, curves=True):
        v = np.reshape(v, (-1, 2))
        if code == Path.MOVETO: out.append([tuple(v[0])])
        elif code != Path.CLOSEPOLY: out[-1] += curve([out[-1][-1], *v])
    return [np.array(o[:-1] if np.allclose(o[0], o[-1]) else o) for o in out if len(o) > 2]
def rect(x0, x1, y0, y1): return CS.square((x1-x0, y1-y0)).translate((x0, y0))
def stroke(pts, t):          # a line with round ends and joins
    dot = CS.circle(t/2, 64)
    return union([CS.batch_hull([dot.translate(tuple(a)), dot.translate(tuple(b))]) for a, b in zip(pts, pts[1:])])

# ---- type. Text starts at x, the capitals are centred on y, tracking is a part of the cap height
def capk(f): return TextPath((0, 0), 'H', size=100, prop=f).get_extents().height/100
def advance(c, size, f):
    p = f.copy(); p.set_size(size); return text_to_path.get_text_width_height_descent(c, p, False)[0]
def width(s, cap, f, tr): return sum(advance(c, cap/capk(f), f)+tr*cap for c in s)-tr*cap
def text(s, cap, f=MED, tr=.14, x=0, y=0):
    size, out = cap/capk(f), []
    for c in s:
        if c != ' ':
            out.append(CS.even_odd(outlines(c, size, f)).translate((x, y-cap/2)))
        x += advance(c, size, f)+tr*cap
    return union(out)

# ---- icons, drawn on a 24 x 24 grid with y down (the Lucide grid)
def icon(lines, size, sw, x=0, y=0):
    return union([stroke([(x+(px-12)*size/24, y-(py-12)*size/24) for px, py in l], sw*size/24) for l in lines])
def arc(cx, cy, r, a0, a1): return [(cx+r*np.cos(a), cy+r*np.sin(a)) for a in np.radians(np.linspace(a0, a1, 1+math.ceil(abs(a1-a0)/2.5)))]
def bez(*p):
    p = np.array(p, float); t = np.linspace(0, 1, 48)[:, None]
    return list(map(tuple, (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t**2*p[2]+t**3*p[3]))
ARROW_TO_LINE = [[(3, 19), (3, 5)], [(13, 6), (7, 12), (13, 18)], [(7, 12), (21, 12)]]
ARROW = {'down': [[(12, 5), (12, 19)], [(19, 12), (12, 19), (5, 12)]],
         'left': [[(12, 19), (5, 12), (12, 5)], [(19, 12), (5, 12)]],
         'right': [[(5, 12), (19, 12)], [(12, 5), (19, 12), (12, 19)]]}
CARD = [[(8, 2), (17, 2)]+arc(17, 4, 2, -90, 0)+arc(17, 20, 2, 0, 90)+arc(7, 20, 2, 90, 180)+[(5, 12), (7, 10), (7, 8), (6, 7)]
        + arc(8, 4, 2, 180, 270)] + [[(x, 6), (x, 9)] for x in (10, 13, 16)]
TAU = [arc(12, 12, 10, 0, 90)+arc(12, 12, 10, 90, 180)+arc(12, 12, 10, 180, 270)+arc(12, 12, 10, 270, 360),
       bez((7.5, 9), (8.1, 8.3), (8.8, 8), (9.7, 8))+[(16.5, 8)],
       [(12, 8)]+bez((12, 14.5), (12, 15.9), (12.8, 16.5), (14.2, 16.2))]

# ---- artwork
def underside():             # mark, upright rule, TAU CASE over 2 x (RASPBERRY) PI. 96 mm wide: fits the shortest base
    cap, sub, ms = 7.7, 3.3, 17
    w = width('TAU CASE', cap, BOOK, .14); x = -(ms+12.6+w)/2; tx = x+ms+12.6
    st = cap*.113            # ring stroke = letter stem
    ring = union([stroke([(x+ms/2+(px-12)*(ms-st)/20, -(py-12)*(ms-st)/20) for px, py in l], st) for l in TAU])
    rule = rect(x+ms+6, x+ms+6.6, -ms/2, ms/2)
    k = sub*.62              # the times sign is drawn
    fixed = width('2', sub, MED, 0)+2*sub*.55+k+width('(RASPBERRY) PI', sub, MED, 0)
    tr = (w-fixed)/(sub*(len('(RASPBERRY) PI')+1))
    gap = sub*(.55+tr); a = tx+width('2', sub, MED, 0)+gap; y = -6
    times = stroke([(a, y+k/2), (a+k, y-k/2)], sub*.17)+stroke([(a, y-k/2), (a+k, y+k/2)], sub*.17)
    return union([ring, rule, text('TAU CASE', cap, BOOK, .14, tx, 3.8), text('2', sub, x=tx, y=y), times,
                  text('(RASPBERRY) PI', sub, MED, tr, a+k+gap, y)])
def stack(ms, cap=4.2):     # the same mark above TAU, for the floor of the cable bay. Lettering as PRIMARY and SECONDARY. The centre of the full height is at 0
    st, g = cap*.15, cap*.95; y = (ms+g+cap)/2      # ring stroke = letter stem
    ring = union([stroke([((px-12)*(ms-st)/20, y-ms/2-(py-12)*(ms-st)/20) for px, py in l], st) for l in TAU])
    return union([ring, name('TAU').translate((0, cap/2-y))])
def name(s): return text(s, 4.2, MED, .2, -width(s, 4.2, MED, .2)/2)
def lock():                  # read from the front of the case. The arrows point at the reader: that is the way the cover slides
    s, cap, size, gap = 'SLIDE TO LOCK', 3.0, 4.8, 2.6
    down = [[(py, 24-px) for px, py in l] for l in ARROW_TO_LINE]
    w = width(s, cap, MED, .09); x = w/2+gap+size*.3
    return union([icon(down, size, 2.6, -x), text(s, cap, MED, .09, -w/2), icon(down, size, 2.6, x)])
def card(): return icon(CARD, 6.8, 2.5).rotate(180)                                  # contacts down, as it nests
def row(parts, cap=3.3, tr=.09, size=5.6, gap=3.4):     # words and arrows in one line, centred
    w = [size if p in ARROW else width(p, cap, MED, tr) for p in parts]
    x, out = -(sum(w)+gap*(len(parts)-1))/2, []
    for p, wi in zip(parts, w):
        out.append(icon(ARROW[p], size, 2.5, x+size/2) if p in ARROW else text(p, cap, MED, tr, x)); x += wi+gap
    return union(out)

A, B = 'LOWER ONTO BASE', 'AND PULL FORWARD TO LOCK'
def art():
    d = dict(underside=underside(), primary=name('PRIMARY'), secondary=name('SECONDARY'), top=name('TOP'), lock=lock(), card=card(), stack=stack(27), stack_s=stack(14))
    # the steps to close the shell. "close" points to -X on the far wall, "close_r" is for the near wall (read from inside)
    for sfx, end in (('', 'left'), ('_r', 'right')):
        d['close'+sfx] = row(['down', A, 'down', B, end])                              # full cable bay
        d['close2'+sfx] = row(['down', A, 'down']).translate((0, 3.4))+row([B, end]).translate((0, -3.4))   # shorter shells
        back = 'right' if end == 'left' else 'left'; P = 'AND PUSH BACK TO LOCK'                 # corner lock: the cover moves the other way
        d['push'+sfx] = row(['down', A, 'down', P, back])
        d['push2'+sfx] = row(['down', A, 'down']).translate((0, 3.4))+row([P, back]).translate((0, -3.4))
    return d

if __name__ == '__main__':
    d = art()
    json.dump({k: [np.round(p, 4).tolist() for p in v.simplify(.001).to_polygons()] for k, v in d.items()}, open('engrave.json', 'w'), separators=(',', ':'))
    for k, v in d.items():
        b = v.bounds(); print(f'{k:10s} {b[2]-b[0]:6.1f} x {b[3]-b[1]:4.1f} mm')
