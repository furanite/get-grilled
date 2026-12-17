import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from diagram_kit import *  # noqa

# Picture questions for: circuits, statics, thermo, code.

PALE = '#f2f2f2'
YEL = '#fde9a8'
AHR = f'<defs><marker id="ahr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="{RED}"/></marker></defs>'
AHB = f'<defs><marker id="ahb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="{BLUE}"/></marker></defs>'
AH2 = f'<defs><marker id="ah2" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M10,0 L0,5 L10,10 Z" fill="{INK}"/></marker></defs>'


def sv(name, w, h, body):
    svg(name, w, h, AHR + AHB + AH2 + body)


def rect(x, y, w, h, fill='#fff', sw=3, stroke=INK, rx=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}"/>'


def circ(cx, cy, r, fill='#fff', sw=3, stroke=INK):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}"/>'


def poly(pts, fill='none', sw=3, stroke=INK, close=True, dash=''):
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + (' Z' if close else '')
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round"{da}/>'


def carrow(pts, color=RED, w=4):
    mk = 'ahr' if color == RED else ('ahb' if color == BLUE else 'ah')
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linejoin="round" marker-end="url(#{mk})"/>'


def tag(x, y, t, size=22, color=RED):
    return circ(x, y, size * 0.75, '#fff', 2.5, color) + label(x, y + 1, t, size, color=color, weight='bold')


def dim_h(x1, x2, y, t, size=20, above=True):
    b = f'<path d="M{x1},{y} H{x2}" stroke="{INK}" stroke-width="2" marker-end="url(#ah)" marker-start="url(#ah2)"/>'
    b += line(x1, y - 8, x1, y + 8, 2) + line(x2, y - 8, x2, y + 8, 2)
    return b + label((x1 + x2) / 2, y + (-16 if above else 18), t, size)


def dim_v(x, y1, y2, t, size=20, right=True):
    b = f'<path d="M{x},{y1} V{y2}" stroke="{INK}" stroke-width="2" marker-end="url(#ah)" marker-start="url(#ah2)"/>'
    b += line(x - 8, y1, x + 8, y1, 2) + line(x - 8, y2, x + 8, y2, 2)
    return b + label(x + (12 if right else -12), (y1 + y2) / 2, t, size, 'start' if right else 'end')


def ang_mark(V, P, Q, r=34, lab='', d=62, color=RED, size=22):
    a1 = math.atan2(P[1] - V[1], P[0] - V[0])
    a2 = math.atan2(Q[1] - V[1], Q[0] - V[0])
    diff = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    pts = [(V[0] + r * math.cos(a1 + diff * t / 20), V[1] + r * math.sin(a1 + diff * t / 20)) for t in range(21)]
    am = a1 + diff / 2
    return curve(pts, color, 2.5) + (label(V[0] + d * math.cos(am), V[1] + d * math.sin(am), lab, size, color=color, weight='bold') if lab else '')


def axes2(x0, y0, w, h, xl, yl):
    return axes(x0, y0, w, h, '', '') + label(x0 + w + 22, y0 + h + 22, xl, 22, weight='bold') + label(x0 + 14, y0 - 12, yl, 22, 'start', weight='bold')


def wire(*pts):
    return poly(pts, close=False)


def dot(x, y, r=6):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/>'


# ---------- circuit symbols ----------
def res(p, q, lab='', side=1, size=22, n=6, amp=11, body=70):
    """Zigzag resistor between p and q (leads fill the rest)."""
    (x1, y1), (x2, y2) = p, q
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    nx, ny = -uy, ux
    a = (L - body) / 2
    pts = [(x1, y1), (x1 + ux * a, y1 + uy * a)]
    for i in range(n):
        t = a + body * (i + 0.5) / n
        s = amp if i % 2 == 0 else -amp
        pts.append((x1 + ux * t + nx * s, y1 + uy * t + ny * s))
    pts += [(x1 + ux * (a + body), y1 + uy * (a + body)), (x2, y2)]
    b = poly(pts, close=False)
    if lab:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        off = 34 * side
        lx, ly = mx + nx * off, my + ny * off
        anchor = 'middle'
        if abs(nx) > 0.7:
            anchor = 'start' if nx * side > 0 else 'end'
            lx = mx + nx * (22 * side)
        b += label(lx, ly, lab, size, anchor)
    return b


def battery_v(x, y1, y2, lab='', left=True, plus=True):
    """Vertical cell, positive (long plate) on top. y1 < y2."""
    m = (y1 + y2) / 2
    b = line(x, y1, x, m - 7) + line(x, m + 7, x, y2)
    b += line(x - 26, m - 7, x + 26, m - 7, 3) + line(x - 14, m + 7, x + 14, m + 7, 6)
    if plus:
        b += label(x + (34 if left else -34), m - 20, '+', 22, color=RED, weight='bold')
    if lab:
        b += label(x + (-36 if left else 36), m, lab, 22, 'end' if left else 'start')
    return b


def cap_h(x, y, gap=14, h=48):
    return (line(x - 50, y, x - gap / 2, y) + line(x + gap / 2, y, x + 50, y)
            + line(x - gap / 2, y - h / 2, x - gap / 2, y + h / 2, 4) + line(x + gap / 2, y - h / 2, x + gap / 2, y + h / 2, 4))


def ind_h(x, y, n=4, r=12):
    x0 = x - n * r
    d = f'M{x0 - 20},{y} H{x0}'
    for i in range(n):
        d += f' A{r},{r} 0 0 1 {x0 + (i + 1) * 2 * r},{y}'
    d += f' H{x + n * r + 20}'
    return f'<path d="{d}" stroke="{INK}" stroke-width="3" fill="none"/>'


def diode_h(x, y, s=22):
    return (line(x - 60, y, x + 60, y) + poly([(x - s, y - s), (x - s, y + s), (x + s, y)], '#fff')
            + line(x + s, y - s, x + s, y + s, 4))


# =====================================================================
# CIRCUITS
# =====================================================================
# Series: 12 V, 2 + 4 + 6 ohm
b = battery_v(90, 175, 285, '12 V')
b += wire((90, 175), (90, 110), (170, 110)) + res((170, 110), (310, 110), '2 Ω', -1) + wire((310, 110), (390, 110))
b += res((390, 110), (530, 110), '4 Ω', -1) + wire((530, 110), (610, 110), (610, 160)) + res((610, 160), (610, 290), '6 Ω', -1)
b += wire((610, 290), (610, 340), (90, 340), (90, 285))
sv('circuits-series', 700, 400, b)

# Parallel: 12 V, 6 ohm || 3 ohm
b = battery_v(90, 165, 275, '12 V')
b += wire((90, 165), (90, 90), (580, 90), (580, 150)) + wire((580, 290), (580, 350), (90, 350), (90, 275))
b += wire((380, 90), (380, 150)) + wire((380, 290), (380, 350)) + dot(380, 90) + dot(380, 350)
b += res((380, 150), (380, 290), '6 Ω', -1) + res((580, 150), (580, 290), '3 Ω', -1)
sv('circuits-parallel', 680, 420, b)

# Mixed: 24 V, 4 ohm in series with (6 || 12)
b = battery_v(90, 165, 275, '24 V')
b += wire((90, 165), (90, 90), (190, 90)) + res((190, 90), (330, 90), '4 Ω', -1) + wire((330, 90), (620, 90), (620, 150))
b += wire((620, 290), (620, 350), (90, 350), (90, 275))
b += wire((440, 90), (440, 150)) + wire((440, 290), (440, 350)) + dot(440, 90) + dot(440, 350)
b += res((440, 150), (440, 290), '6 Ω', -1) + res((620, 150), (620, 290), '12 Ω', -1)
sv('circuits-mixed', 720, 420, b)

# Symbols lettered A..C
b = f'<g transform="translate(130,150) scale(1.3) translate(-130,-150)">{cap_h(130, 150)}</g>'
b += f'<g transform="translate(375,150) scale(1.3) translate(-375,-150)">{ind_h(375, 156)}</g>'
b += f'<g transform="translate(620,150) scale(1.3) translate(-620,-150)">{diode_h(620, 150)}</g>'
b += tag(130, 250, 'A') + tag(375, 250, 'B') + tag(620, 250, 'C')
sv('circuits-symbols', 750, 300, b)

# KCL node
cx, cy = 360, 210
b = dot(cx, cy, 9)
b += carrow([(110, 210), (cx - 14, cy)], INK, 3.5) + label(150, 185, '5 A', 24, weight='bold')
b += carrow([(cx, 30), (cx, cy - 14)], INK, 3.5) + label(cx + 16, 70, '3 A', 24, 'start', weight='bold')
b += carrow([(cx + 14, cy), (610, 210)], INK, 3.5) + label(570, 185, '2 A', 24, weight='bold')
b += carrow([(cx, cy + 14), (cx, 390)], RED, 3.5) + label(cx + 16, 350, 'I', 28, 'start', RED, 'bold')
sv('circuits-kcl', 720, 420, b)

# KVL loop: 12 V and 4 V opposing, two 2 ohm
b = battery_v(90, 165, 275, '12 V') + battery_v(590, 165, 275, '4 V', left=False)
b += wire((90, 165), (90, 90), (270, 90)) + res((270, 90), (410, 90), '2 Ω', -1) + wire((410, 90), (590, 90), (590, 165))
b += wire((590, 275), (590, 350), (410, 350)) + res((270, 350), (410, 350), '2 Ω', 1) + wire((270, 350), (90, 350), (90, 275))
sv('circuits-kvl', 680, 430, b)

# RC charging curve: V = 10(1 - e^-t), tau = 1 s
x0, y0, w, h = 100, 70, 540, 280
sx, sy = w / 5, h / 10
b = axes(x0, y0, w, h, '', '')
for t in range(1, 6):
    b += line(x0 + t * sx, y0 + h, x0 + t * sx, y0 + h + 8, 2) + label(x0 + t * sx, y0 + h + 24, t, 18)
for v in range(0, 11, 2):
    b += line(x0 - 8, y0 + h - v * sy, x0, y0 + h - v * sy, 2) + label(x0 - 14, y0 + h - v * sy, v, 18, 'end')
    if v:
        b += line(x0, y0 + h - v * sy, x0 + w, y0 + h - v * sy, 1, '#bbb')
for t in range(1, 6):
    b += line(x0 + t * sx, y0, x0 + t * sx, y0 + h, 1, '#bbb')
b += line(x0, y0, x0 + w, y0, 2, BLUE, '8 6')
b += curve([(x0 + t / 50 * sx, y0 + h - 10 * (1 - math.exp(-t / 50)) * sy) for t in range(0, 251)])
b += label(x0 + w / 2, y0 + h + 52, 'time t (s)', 20) + label(x0 - 60, y0 - 34, 'capacitor voltage (V)', 20, 'start')
b += label(x0 + w - 10, y0 + h - 4 * sy, 'R = 10 kΩ\nC = 100 µF', 20, 'end')
sv('circuits-rc-charge', 700, 430, b)

# Wheatstone bridge
T, Lt, Rt, Bm = (300, 70), (150, 220), (450, 220), (300, 370)
b = res(T, Lt, '', 1) + res(T, Rt, '', 1) + res(Lt, Bm, '', 1) + res(Rt, Bm, '', 1)
b += label(205, 118, 'R₁ = 100 Ω', 20, 'end') + label(395, 118, 'R₂ = 200 Ω', 20, 'start')
b += label(205, 322, 'R₃ = 150 Ω', 20, 'end') + label(395, 322, 'Rₓ', 24, 'start', weight='bold')
b += wire(Lt, (262, 220)) + wire((338, 220), Rt) + circ(300, 220, 38) + label(300, 221, 'G', 26, weight='bold')
b += label(300, 140, 'G reads 0', 18, color=BLUE)
b += wire(T, (300, 30), (620, 30), (620, 165)) + wire((620, 275), (620, 410), (300, 410), Bm)
b += battery_v(620, 165, 275, '', left=False)
for p in (T, Lt, Rt, Bm):
    b += dot(*p)
sv('circuits-wheatstone', 700, 440, b)

# =====================================================================
# STATICS
# =====================================================================
# Block on a 30 degree ramp, forces lettered
th = math.radians(30)
O = (60, 400)
Lr = 600
top = (O[0] + Lr, O[1] - Lr * math.tan(th))
b = poly([O, (top[0], O[1]), top], '#f4f4f4')
u = (math.cos(th), -math.sin(th))
n = (-math.sin(th), -math.cos(th))
s0, hs = 300, 62
P = (O[0] + u[0] * s0, O[1] + u[1] * s0)
C = (P[0] + n[0] * hs, P[1] + n[1] * hs)
corners = [(C[0] + u[0] * a * hs + n[0] * bb * hs, C[1] + u[1] * a * hs + n[1] * bb * hs) for a, bb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
b += poly(corners, '#fff')
b += carrow([C, (C[0] + n[0] * 150, C[1] + n[1] * 150)], BLUE)
b += tag(C[0] + n[0] * 150 - 26, C[1] + n[1] * 150 - 10, 'A', color=BLUE)
fr0 = (C[0] + u[0] * hs + n[0] * (-hs + 4), C[1] + u[1] * hs + n[1] * (-hs + 4))
b += carrow([fr0, (fr0[0] + u[0] * 130, fr0[1] + u[1] * 130)], BLUE)
b += tag(fr0[0] + u[0] * 130 + 22, fr0[1] + u[1] * 130 + 24, 'B', color=BLUE)
b += carrow([C, (C[0], C[1] + 170)], RED)
b += tag(C[0] + 30, C[1] + 150, 'C')
b += label(C[0] + 56, C[1] + 150, 'W = 100 N', 22, 'start', RED, 'bold')
b += ang_mark(O, (O[0] + 100, O[1]), top, 80, '30°', 112)
sv('statics-ramp', 700, 430, b)

# Two perpendicular forces and resultant
O = (180, 370)
k = 35
E, Nn = (O[0] + 6 * k, O[1]), (O[0], O[1] - 8 * k)
Rr = (O[0] + 6 * k, O[1] - 8 * k)
b = line(E[0], E[1], Rr[0], Rr[1], 2, INK, '8 6') + line(Nn[0], Nn[1], Rr[0], Rr[1], 2, INK, '8 6')
b += carrow([O, E], INK, 4) + carrow([O, Nn], INK, 4) + carrow([O, Rr], RED, 4)
b += label(O[0] + 3 * k, O[1] + 26, '6 kN', 22, weight='bold') + label(O[0] - 16, O[1] - 4 * k, '8 kN', 22, 'end', weight='bold')
b += label(O[0] + 3 * k - 18, O[1] - 4 * k - 22, 'R', 28, 'end', RED, 'bold')
b += ang_mark(O, E, Rr, 60, 'θ', 84)
b += f'<path d="M{O[0]+18},{O[1]} V{O[1]-18} H{O[0]}" stroke="{INK}" stroke-width="2" fill="none"/>'
sv('statics-resultant', 520, 420, b)

# See-saw balance
px, by = 380, 200
k = 85
b = rect(80, by - 10, 600, 20, '#fff')
b += poly([(px, by + 10), (px - 40, by + 80), (px + 40, by + 80)], '#f4f4f4')
b += line(px - 70, by + 80, px + 70, by + 80, 3)
xl, xr = px - 2 * k, px + 3 * k
b += carrow([(xl, by - 120), (xl, by - 14)], INK) + label(xl, by - 140, '600 N', 22, weight='bold')
b += carrow([(xr, by - 120), (xr, by - 14)], RED) + label(xr, by - 140, 'F', 26, color=RED, weight='bold')
b += dim_h(xl, px, by + 120, '2 m', 22, above=False) + dim_h(px, xr, by + 120, '3 m', 22, above=False)
b += line(xl, by + 12, xl, by + 112, 1.5, INK, '5 5') + line(xr, by + 12, xr, by + 112, 1.5, INK, '5 5') + line(px, by + 82, px, by + 112, 1.5, INK, '5 5')
sv('statics-seesaw', 760, 360, b)

# Spanner: 40 N at 0.25 m
cx, cy = 140, 210
hexp = [(cx + 34 * math.cos(math.radians(60 * i + 30)), cy + 34 * math.sin(math.radians(60 * i + 30))) for i in range(6)]
b = circ(cx, cy, 58, '#f4f4f4') + poly(hexp, '#fff') + dot(cx, cy, 5)
b += f'<path d="M{cx+50},{cy-20} L560,{cy-16} A16,16 0 0 1 560,{cy+16} L{cx+50},{cy+20} Z" stroke="{INK}" stroke-width="3" fill="#f4f4f4"/>'
b += carrow([(560, cy + 20), (560, cy + 150)], RED) + label(576, cy + 110, '40 N', 22, 'start', RED, 'bold')
b += dim_h(cx, 560, cy - 90, '0.25 m') + line(cx, cy - 60, cx, cy - 100, 1.5, INK, '5 5') + line(560, cy - 18, 560, cy - 100, 1.5, INK, '5 5')
sv('statics-spanner', 680, 400, b)

# Couple on a bar: 50 N each, 0.4 m apart
b = rect(150, 190, 400, 30, '#f4f4f4') + dot(350, 205, 5)
b += carrow([(170, 100), (170, 188)], RED) + label(184, 116, '50 N', 22, 'start', RED, 'bold')
b += carrow([(530, 310), (530, 222)], RED) + label(516, 296, '50 N', 22, 'end', RED, 'bold')
b += dim_h(170, 530, 360, '0.4 m', above=False)
b += line(170, 222, 170, 370, 1.5, INK, '5 5') + line(530, 312, 530, 370, 1.5, INK, '5 5')
sv('statics-couple', 700, 410, b)

# Weight hung by two cables at 30 degrees to the horizontal
ring = (360, 230)
dx = 150 * math.sqrt(3)
A, Bp = (ring[0] - dx, 80), (ring[0] + dx, 80)
b = line(40, 80, 680, 80, 4)
for x in range(50, 690, 26):
    b += line(x, 80, x + 16, 62, 2)
b += line(A[0], A[1], ring[0], ring[1]) + line(Bp[0], Bp[1], ring[0], ring[1])
b += circ(ring[0], ring[1], 8) + line(ring[0], ring[1] + 8, ring[0], 300)
b += rect(ring[0] - 60, 300, 120, 80, '#f4f4f4') + label(ring[0], 340, '500 N', 22, weight='bold')
b += ang_mark(A, (A[0] + 100, A[1]), ring, 70, '30°', 98) + ang_mark(Bp, (Bp[0] - 100, Bp[1]), ring, 70, '30°', 98)
b += label((A[0] + ring[0]) / 2 - 14, (A[1] + ring[1]) / 2 + 18, 'T', 24, 'end', BLUE, 'bold')
b += label((Bp[0] + ring[0]) / 2 + 14, (Bp[1] + ring[1]) / 2 + 18, 'T', 24, 'start', BLUE, 'bold')
sv('statics-two-cables', 720, 400, b)

# Block and tackle: 4 supporting segments
r = 30
b = line(160, 50, 560, 50, 4)
for x in range(170, 570, 26):
    b += line(x, 50, x + 16, 32, 2)
ub = [(310, 130), (430, 130)]
lb = [(250, 280), (370, 280)]
for (x, y) in ub:
    b += line(x, 50, x, y) + circ(x, y, r) + dot(x, y, 5)
segs = [220, 280, 340, 400, 460]
b += line(220, 50, 220, 280) + dot(220, 50, 5)
b += f'<path d="M220,280 A30,30 0 0 0 280,280" stroke="{INK}" stroke-width="3" fill="none"/>'
b += line(280, 280, 280, 130) + f'<path d="M280,130 A30,30 0 0 1 340,130" stroke="{INK}" stroke-width="3" fill="none"/>'
b += line(340, 130, 340, 280) + f'<path d="M340,280 A30,30 0 0 0 400,280" stroke="{INK}" stroke-width="3" fill="none"/>'
b += line(400, 280, 400, 130) + f'<path d="M400,130 A30,30 0 0 1 460,130" stroke="{INK}" stroke-width="3" fill="none"/>'
b += line(460, 130, 460, 300)
for (x, y) in lb:
    b += circ(x, y, r) + dot(x, y, 5)
b += line(250, 280, 370, 280, 5) + line(310, 280, 310, 330)
b += rect(250, 330, 120, 70, '#f4f4f4') + label(310, 365, '800 N', 22, weight='bold')
b += carrow([(460, 300), (460, 390)], RED) + label(476, 370, 'E', 26, 'start', RED, 'bold')
sv('statics-pulleys', 640, 420, b)

# Centroid of an L shape (units)
k = 38
ox, oy = 170, 372
shape = [(0, 0), (6, 0), (6, 2), (2, 2), (2, 8), (0, 8)]
b = ''
for i in range(0, 9):
    b += line(ox, oy - i * k, ox + 6 * k, oy - i * k, 1, '#ccc')
for i in range(0, 7):
    b += line(ox + i * k, oy, ox + i * k, oy - 8 * k, 1, '#ccc')
b += poly([(ox + x * k, oy - y * k) for x, y in shape], 'rgba(44,93,158,0.15)', 3.5, BLUE)
b += axes2(ox, oy - 8 * k - 10, 6 * k + 50, 8 * k + 10, 'x', 'y')
b += label(ox - 14, oy + 14, '0', 18, 'end')
b += dim_h(ox, ox + 6 * k, oy + 36, '6', above=False)
b += dim_v(ox + 6 * k + 30, oy, oy - 2 * k, '2')
b += dim_v(ox - 60, oy, oy - 8 * k, '8', right=False)
b += dim_h(ox, ox + 2 * k, oy - 6 * k, '2')
b += label(ox + 6 * k + 40, oy - 6 * k, 'all lengths\nin metres', 20, 'start')
sv('statics-centroid', 560, 450, b)

# =====================================================================
# THERMO
# =====================================================================
# P-V processes from one state
x0, y0, w, h = 100, 60, 520, 320
def X(V): return x0 + 20 + (V - 1) * 100 + 80
def Y(P): return y0 + h - P * 250
b = axes2(x0, y0, w, h, 'V', 'P')
p1 = (X(1), Y(1))
b += carrow([p1, (X(4.4), Y(1))], INK, 3.5)
b += carrow([p1, (X(1), Y(0.22))], INK, 3.5)
b += curve([(X(1 + i / 50 * 3.4), Y(1 / (1 + i / 50 * 3.4))) for i in range(51)], BLUE)
b += curve([(X(1 + i / 50 * 3.4), Y((1 + i / 50 * 3.4) ** -1.4)) for i in range(51)], RED)
b += dot(*p1, 7) + label(p1[0] - 14, p1[1] - 20, '1', 22, 'end', weight='bold')
b += tag(X(4.4) + 28, Y(1), 'A', color=INK)
b += tag(X(1) - 30, Y(0.3), 'B', color=INK)
b += tag(X(3.3) + 20, Y(1 / 3.3) - 26, 'C', color=BLUE)
b += tag(X(2.3) - 20, Y(2.3 ** -1.4) + 30, 'D', color=RED)
sv('thermo-pv-processes', 700, 420, b)

# Rectangular cycle on P-V: 100-300 kPa, 0.1-0.4 m3
x0, y0, w, h = 110, 50, 500, 300
def X(V): return x0 + V / 0.5 * w
def Y(P): return y0 + h - P / 350 * h
b = axes(x0, y0, w, h, '', '')
for V in (0.1, 0.2, 0.3, 0.4):
    b += line(X(V), y0 + h, X(V), y0 + h + 8, 2) + label(X(V), y0 + h + 24, V, 18)
for P in (100, 200, 300):
    b += line(x0 - 8, Y(P), x0, Y(P), 2) + label(x0 - 14, Y(P), P, 18, 'end')
b += line(X(0.1), Y(100), X(0.1), y0 + h, 1.5, '#999', '5 5') + line(X(0.4), Y(100), X(0.4), y0 + h, 1.5, '#999', '5 5')
b += carrow([(X(0.1), Y(300)), (X(0.4), Y(300))], RED) + carrow([(X(0.4), Y(300)), (X(0.4), Y(100))], RED)
b += carrow([(X(0.4), Y(100)), (X(0.1), Y(100))], RED) + carrow([(X(0.1), Y(100)), (X(0.1), Y(300))], RED)
for (V, P, t, dx, dy) in ((0.1, 300, '1', -16, -16), (0.4, 300, '2', 16, -16), (0.4, 100, '3', 16, 18), (0.1, 100, '4', -16, 18)):
    b += dot(X(V), Y(P), 6) + label(X(V) + dx, Y(P) + dy, t, 22, 'middle', weight='bold')
b += label(x0 + w / 2, y0 + h + 54, 'V (m³)', 20) + label(x0 - 10, y0 - 30, 'P (kPa)', 20)
sv('thermo-pv-cycle', 680, 430, b)

# Heat engine energy flow
b = rect(200, 30, 300, 70, '#f6d3cf') + label(350, 65, 'Hot reservoir', 22, weight='bold')
b += rect(200, 340, 300, 70, '#dbe7f5') + label(350, 375, 'Cold reservoir', 22, weight='bold')
b += circ(350, 220, 60, '#fff') + label(350, 220, 'Engine', 22)
b += carrow([(350, 100), (350, 158)], RED, 5) + label(366, 128, 'Qʜ = 1000 kJ', 22, 'start', RED, 'bold')
b += carrow([(350, 280), (350, 338)], BLUE, 5) + label(366, 310, 'Qᴄ = 600 kJ', 22, 'start', BLUE, 'bold')
b += carrow([(410, 220), (560, 220)], INK, 5) + label(580, 220, 'W', 26, 'start', weight='bold')
sv('thermo-heat-engine', 700, 440, b)

# Carnot cycle on T-s
x0, y0, w, h = 120, 50, 480, 300
def Y(T): return y0 + h - T / 1000 * h
s1, s2 = x0 + 120, x0 + 380
b = axes2(x0, y0, w, h, 's', 'T')
b += carrow([(s1, Y(800)), (s2, Y(800))], RED) + carrow([(s2, Y(800)), (s2, Y(300))], RED)
b += carrow([(s2, Y(300)), (s1, Y(300))], RED) + carrow([(s1, Y(300)), (s1, Y(800))], RED)
b += line(x0, Y(800), s1, Y(800), 1.5, '#999', '5 5') + line(x0, Y(300), s1, Y(300), 1.5, '#999', '5 5')
b += label(x0 - 12, Y(800), '800 K', 20, 'end') + label(x0 - 12, Y(300), '300 K', 20, 'end')
b += line(s1, Y(300), s1, y0 + h, 1.5, '#999', '5 5') + line(s2, Y(300), s2, y0 + h, 1.5, '#999', '5 5')
b += dim_h(s1, s2, y0 + h + 40, 'Δs = 2 kJ/K', above=False)
sv('thermo-carnot-ts', 680, 440, b)

# Water phase diagram (not to scale)
x0, y0, w, h = 90, 40, 560, 330
b = axes2(x0, y0, w, h, 'T', 'P')
tp = (300, 270)
cp = (560, 110)
b += f'<path d="M{x0 + 10},{y0 + h - 8} Q230,335 {tp[0]},{tp[1]}" stroke="{INK}" stroke-width="3.5" fill="none"/>'
b += f'<path d="M{tp[0]},{tp[1]} Q450,240 {cp[0]},{cp[1]}" stroke="{INK}" stroke-width="3.5" fill="none"/>'
b += curve([tp, (280, y0 + 10)], INK, 3.5)
b += dot(*tp, 8) + dot(*cp, 8)
b += tag(tp[0] + 22, tp[1] + 26, 'D') + tag(cp[0] + 26, cp[1] - 20, 'E')
b += tag(170, 160, 'A', 26, BLUE) + tag(420, 120, 'B', 26, BLUE) + tag(480, 320, 'C', 26, BLUE)
b += label(x0 + w - 10, y0 + 10, 'not to scale', 18, 'end', '#666')
sv('thermo-water-phase', 700, 420, b)

# Plane wall conduction
b = rect(250, 70, 200, 280, '#e8e8e8')
b += curve([(250, 110), (450, 300)], RED, 4)
b += label(240, 110, 'T₁ = 25 °C', 22, 'end', RED, 'bold') + label(460, 300, 'T₂ = 5 °C', 22, 'start', RED, 'bold')
b += dim_h(250, 450, 385, 'L = 0.2 m', above=False)
b += label(350, 40, 'k = 0.8 W/(m·K),  A = 10 m²', 22)
b += carrow([(470, 190), (600, 190)], INK, 4) + label(535, 165, 'Q̇', 26, weight='bold')
sv('thermo-wall', 700, 430, b)

# =====================================================================
# CODE
# =====================================================================
def code_box(name, lines, W=None, size=24):
    lh = size * 1.45
    cw = size * 0.6
    W = W or max(360, int(max(len(s) for s in lines) * cw + 80))
    H = int(len(lines) * lh + 50)
    b = rect(6, 6, W - 12, H - 12, PALE, 2.5, '#999', 10)
    for i, s in enumerate(lines):
        ind = len(s) - len(s.lstrip(' '))
        b += label(36 + ind * cw, 25 + lh / 2 + i * lh, s.strip(), size, 'start', mono=True)
    sv(name, W, H, b)


code_box('code-loop-squares', ['total = 0', 'for i in range(1, 5):', '    total += i * i', 'print(total)'])
code_box('code-slice', ['s = "ENGINEER"', 'print(s[2:5])'])
code_box('code-halving', ['n = 10', 'count = 0', 'while n > 1:', '    n = n // 2', '    count += 1', 'print(count)'])
code_box('code-alias', ['a = [1, 2, 3]', 'b = a', 'b.append(4)', 'print(len(a))'])
code_box('code-add-remove', ['add(2)', 'add(5)', 'add(7)', 'remove()', 'add(9)', 'remove()'], W=360)

# Big-O curves
x0, y0, w, h = 90, 40, 520, 330
def X(nv): return x0 + nv / 10 * w
def Y(v): return y0 + h - min(v, 42) / 42 * h
b = axes2(x0, y0, w, h, 'n', 'time')
fns = [('A', lambda v: v * v, BLUE), ('B', lambda v: 4 * math.log2(v), INK),
       ('C', lambda v: 2 ** v, RED), ('D', lambda v: 3 * v, INK), ('E', lambda v: 4, BLUE)]
for lt, f, col in fns:
    pts = []
    for i in range(0 if lt != 'B' else 20, 201):
        nv = i / 20
        if f(nv) > 42:
            break
        pts.append((X(nv), Y(f(nv))))
    b += curve(pts, col)
    ex, ey = pts[-1]
    if ey < y0 + 10:
        b += tag(ex, ey - 26, lt, color=col)
    else:
        b += tag(ex + 28, ey, lt, color=col)
sv('code-bigo', 700, 410, b)

# Fibonacci call tree for fib(4)
nodes = {'4': (375, 50), '3': (210, 150), '2r': (560, 150), '2l': (110, 250), '1a': (310, 250),
         '1b': (480, 250), '0a': (640, 250), '1c': (50, 350), '0b': (170, 350)}
lab = {'4': 'fib(4)', '3': 'fib(3)', '2r': 'fib(2)', '2l': 'fib(2)', '1a': 'fib(1)', '1b': 'fib(1)',
       '0a': 'fib(0)', '1c': 'fib(1)', '0b': 'fib(0)'}
edges = [('4', '3'), ('4', '2r'), ('3', '2l'), ('3', '1a'), ('2r', '1b'), ('2r', '0a'), ('2l', '1c'), ('2l', '0b')]
b = ''
for a_, c_ in edges:
    (xa, ya), (xc, yc) = nodes[a_], nodes[c_]
    b += line(xa, ya + 22, xc, yc - 22, 2.5)
for kk, (x, y) in nodes.items():
    b += rect(x - 48, y - 22, 96, 44, '#fff', 2.5, INK, 8) + label(x, y, lab[kk], 20, mono=True)
code_lines = ['def fib(n):', '  if n < 2:', '    return n', '  return fib(n-1)+fib(n-2)']
for i, s in enumerate(code_lines):
    ind = len(s) - len(s.lstrip(' '))
    b += label(320 + ind * 10.8, 318 + i * 24, s.strip(), 18, 'start', mono=True, color=BLUE)
sv('code-fib-tree', 720, 400, b)

# Binary search on sorted array
arr = [2, 5, 8, 12, 16, 23, 38, 45, 56, 72, 91]
b = label(375, 40, 'target = 72', 24, mono=True, weight='bold')
b += cells(45, 90, arr, idx=list(range(11)), cw=60, ch=60)
b += label(375, 210, 'mid = (lo + hi) // 2', 22, mono=True, color=BLUE)
sv('code-binary-search', 750, 250, b)

# Bit patterns
a_bits, b_bits = '11001010', '10100110'
b = cells(150, 40, list(a_bits), cw=56, ch=56, name='a') + cells(150, 130, list(b_bits), cw=56, ch=56, name='b')
for i in range(8):
    b += label(150 + i * 56 + 28, 210, 7 - i, 16, color=BLUE)
b += label(150 + 4 * 56, 240, 'bit position', 16, color=BLUE)
sv('code-bits', 660, 260, b)

done('areng')
