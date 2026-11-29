import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from diagram_kit import *  # noqa

# Picture questions for: mathpuzzles, cars, fluids, power, materials, micro, logicdesign, civil.

WATER = '#dbe7f5'
PALE_RED = '#f6d3cf'
YEL = '#fde9a8'


def rect(x, y, w, h, fill='#fff', sw=3, stroke=INK, rx=0, extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def circ(cx, cy, r, fill='#fff', sw=3, stroke=INK):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}"/>'


def poly(pts, fill='none', sw=3, stroke=INK, close=True, dash=''):
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + (' Z' if close else '')
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round"{da}/>'


def path(d, fill='none', sw=3, stroke=INK, extra=''):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def ang_mark(V, P, Q, r=34, lab='', d=62, color=RED, size=22):
    a1 = math.atan2(P[1] - V[1], P[0] - V[0])
    a2 = math.atan2(Q[1] - V[1], Q[0] - V[0])
    diff = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    pts = [(V[0] + r * math.cos(a1 + diff * t / 20), V[1] + r * math.sin(a1 + diff * t / 20)) for t in range(21)]
    am = a1 + diff / 2
    return curve(pts, color, 2.5) + (label(V[0] + d * math.cos(am), V[1] + d * math.sin(am), lab, size, color=color, weight='bold') if lab else '')


def tag(x, y, t, size=22, color=RED):
    """A lettered call-out: bold letter in a small white circle."""
    return circ(x, y, size * 0.75, '#fff', 2.5, color) + label(x, y + 1, t, size, color=color, weight='bold')


def dim_h(x1, x2, y, t, size=20, above=True):
    b = f'<path d="M{x1},{y} H{x2}" stroke="{INK}" stroke-width="2" marker-end="url(#ah)" marker-start="url(#ah2)"/>'
    b += line(x1, y - 8, x1, y + 8, 2) + line(x2, y - 8, x2, y + 8, 2)
    return b + label((x1 + x2) / 2, y + (-16 if above else 18), t, size)


def dim_v(x, y1, y2, t, size=20, right=True):
    b = f'<path d="M{x},{y1} V{y2}" stroke="{INK}" stroke-width="2" marker-end="url(#ah)" marker-start="url(#ah2)"/>'
    b += line(x - 8, y1, x + 8, y1, 2) + line(x - 8, y2, x + 8, y2, 2)
    return b + label(x + (12 if right else -12), (y1 + y2) / 2, t, size, 'start' if right else 'end')


AH2 = f'<defs><marker id="ah2" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M10,0 L0,5 L10,10 Z" fill="{INK}"/></marker></defs>'
AHR = f'<defs><marker id="ahr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="{RED}"/></marker></defs>'
AHB = f'<defs><marker id="ahb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="{BLUE}"/></marker></defs>'


def sv(name, w, h, body):
    svg(name, w, h, AH2 + AHR + AHB + body)


def carrow(pts, color=RED, w=4):
    mk = 'ahr' if color == RED else ('ahb' if color == BLUE else 'ah')
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linejoin="round" marker-end="url(#{mk})"/>'


# ---------- logic gates ----------
def g_and(x, y, nand=False):
    b = path(f'M{x},{y-35} H{x+40} A35,35 0 0 1 {x+40},{y+35} H{x} Z', '#fff')
    if nand:
        b += circ(x + 83, y, 8)
        return b, (x + 91, y)
    return b, (x + 75, y)


def g_or(x, y, xor=False):
    b = path(f'M{x},{y-35} Q{x+50},{y-35} {x+85},{y} Q{x+50},{y+35} {x},{y+35} Q{x+18},{y} {x},{y-35} Z', '#fff')
    if xor:
        b += path(f'M{x-12},{y-35} Q{x+6},{y} {x-12},{y+35}')
    return b, (x + 85, y)


def g_not(x, y):
    b = path(f'M{x},{y-28} L{x+56},{y} L{x},{y+28} Z', '#fff') + circ(x + 64, y, 8)
    return b, (x + 72, y)


def wire(pts):
    return poly(pts, close=False, sw=3)


def dot(x, y, r=6, color=INK):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


# ---------- electrical bits ----------
def resistor_v(x, y1, y2, lab='', side='right'):
    """Zig-zag resistor on a vertical wire from y1 to y2 (body in the middle 80 px)."""
    m = (y1 + y2) / 2
    a, bb = m - 40, m + 40
    pts = [(x, y1), (x, a)]
    for i in range(8):
        pts.append((x + (14 if i % 2 == 0 else -14), a + (i + 0.5) * 10))
    pts += [(x, bb), (x, y2)]
    out = poly(pts, close=False)
    if lab:
        out += label(x + (26 if side == 'right' else -26), m, lab, 20, 'start' if side == 'right' else 'end')
    return out


def resistor_h(x1, x2, y, lab=''):
    m = (x1 + x2) / 2
    a, bb = m - 40, m + 40
    pts = [(x1, y), (a, y)]
    for i in range(8):
        pts.append((a + (i + 0.5) * 10, y + (14 if i % 2 == 0 else -14)))
    pts += [(bb, y), (x2, y)]
    return poly(pts, close=False) + (label(m, y - 32, lab, 20) if lab else '')


def ground(x, y):
    return line(x, y, x, y + 14) + line(x - 22, y + 14, x + 22, y + 14) + line(x - 14, y + 22, x + 14, y + 22) + line(x - 6, y + 30, x + 6, y + 30)


# =====================================================================
# MATH PUZZLES
# =====================================================================
def mp():
    # magic square with a blank
    vals = [[2, 7, 6], [9, 5, 1], [4, 3, None]]
    b = ''
    for r in range(3):
        for c in range(3):
            v = vals[r][c]
            b += rect(70 + c * 90, 20 + r * 90, 90, 90, YEL if v is None else '#fff')
            b += label(115 + c * 90, 65 + r * 90, '?' if v is None else v, 40, color=RED if v is None else INK, weight='bold')
    sv('mathpuzzles-magic-square', 410, 310, b)

    # missing angle in a triangle
    A, B = (100, 370), (500, 370)
    AC = 400 * math.sin(math.radians(60)) / math.sin(math.radians(70))
    C = (A[0] + AC * math.cos(math.radians(50)), A[1] - AC * math.sin(math.radians(50)))
    b = poly([A, B, C], '#fff')
    b += ang_mark(A, B, C, 40, '50°', 80, size=28) + ang_mark(B, A, C, 40, '60°', 80, size=28) + ang_mark(C, A, B, 36, '?', 74, size=32)
    sv('mathpuzzles-missing-angle', 600, 400, b)

    # number wall (pyramid)
    def wall(name, bottom, top):
        b = ''
        bw, bh = 110, 58
        for r in range(4):
            for i in range(4 - r):
                x = 40 + r * bw / 2 + i * bw
                y = 280 - r * bh
                if r == 0:
                    t = bottom[i]
                elif r == 3:
                    t = top
                else:
                    t = ''
                q = t == '?'
                b += rect(x, y, bw, bh, YEL if q else '#fff')
                b += label(x + bw / 2, y + bh / 2, t, 30, color=RED if q else INK, weight='bold')
        sv(name, 520, 360, b)
    wall('mathpuzzles-number-wall', [3, 5, 2, 6], '?')
    wall('mathpuzzles-number-wall-base', ['?', 2, 5, 1], 40)

    # count triangles: two lines from the apex (6), plus a cross line (12)
    def tri(name, cross):
        apex, L, R = (300, 40), (60, 360), (540, 360)
        b = poly([apex, L, R])
        for bx in (220, 400):
            b += line(apex[0], apex[1], bx, 360)
        if cross:
            y = 230
            t = (y - 40) / 320
            b += line(300 + (60 - 300) * t, y, 300 + (540 - 300) * t, y)
        sv(name, 600, 400, b)
    tri('mathpuzzles-triangles-6', False)
    tri('mathpuzzles-triangles-12', True)

    # triangular dot numbers 1, 3, 6, 10, ?
    b = ''
    sp = 30
    cx_list = [50, 140, 260, 420]
    for k, cx in enumerate(cx_list, start=1):
        for row in range(k):
            for j in range(row + 1):
                x = cx + (j - row / 2) * sp
                y = 60 + row * sp * 0.9 + (4 - k) * sp * 0.9
                b += dot(x, y, 9, BLUE)
    b += label(620, 125, '?', 60, color=RED, weight='bold')
    sv('mathpuzzles-dot-triangles', 700, 200, b)

    # parallel lines and a transversal
    P = (380, 120)
    th = math.radians(65)
    t = 180 / math.sin(th)
    Q = (P[0] - t * math.cos(th), 300)
    ext = 80
    b = line(40, 120, 660, 120) + line(40, 300, 660, 300)
    b += line(P[0] + ext * math.cos(th), P[1] - ext * math.sin(th), Q[0] - ext * math.cos(th), Q[1] + ext * math.sin(th))
    for yy in (120, 300):
        b += poly([(570, yy - 12), (584, yy), (570, yy + 12)], close=False, sw=3) + poly([(586, yy - 12), (600, yy), (586, yy + 12)], close=False, sw=3)
    b += ang_mark(P, (P[0] - 50, P[1]), Q, 40, '65°', 84, size=28)
    b += ang_mark(Q, (Q[0] - 50, Q[1]), P, 40, 'x', 74, size=32)
    sv('mathpuzzles-parallel-lines', 700, 400, b)

    # count squares in a 3x3 grid
    b = ''
    for i in range(4):
        b += line(60, 30 + i * 90, 330, 30 + i * 90) + line(60 + i * 90, 30, 60 + i * 90, 300)
    sv('mathpuzzles-grid-squares', 390, 330, b)

    # square with both diagonals
    b = rect(60, 30, 280, 280, '#fff') + line(60, 30, 340, 310) + line(340, 30, 60, 310)
    sv('mathpuzzles-square-diagonals', 400, 340, b)

    # clock at 2:30
    cx, cy, R = 210, 210, 180
    b = circ(cx, cy, R, '#fff', 4)
    for i in range(60):
        a = math.radians(i * 6 - 90)
        r1 = R - (18 if i % 5 == 0 else 8)
        b += line(cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + R * math.cos(a), cy + R * math.sin(a), 3 if i % 5 == 0 else 1.5)
    for n in range(1, 13):
        a = math.radians(n * 30 - 90)
        b += label(cx + (R - 44) * math.cos(a), cy + (R - 44) * math.sin(a), n, 26, weight='bold')
    ah = math.radians(2.5 * 30 - 90)
    am = math.radians(180 - 90)
    b += line(cx, cy, cx + 95 * math.cos(ah), cy + 95 * math.sin(ah), 9, INK)
    b += line(cx, cy, cx + 112 * math.cos(am), cy + 112 * math.sin(am), 5, RED)
    b += dot(cx, cy, 9)
    sv('mathpuzzles-clock-230', 420, 420, b)

    # matchstick equation 5 + 7 = 2
    L = 64
    SEG = {'a': ((0, 0), (1, 0)), 'b': ((1, 0), (1, 1)), 'c': ((1, 1), (1, 2)), 'd': ((0, 2), (1, 2)),
           'e': ((0, 1), (0, 2)), 'f': ((0, 0), (0, 1)), 'g': ((0, 1), (1, 1))}
    DIG = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg'}

    def stick(x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy)
        ux, uy = dx / n, dy / n
        s = 7
        a = (x1 + ux * s, y1 + uy * s)
        c = (x2 - ux * s, y2 - uy * s)
        return line(a[0], a[1], c[0], c[1], 9, INK) + dot(c[0], c[1], 8, RED)

    def digit(x, y, d):
        o = ''
        for s in DIG[d]:
            (p, q) = SEG[s]
            o += stick(x + p[0] * L, y + p[1] * L, x + q[0] * L, y + q[1] * L)
        return o
    y0 = 36
    b = digit(40, y0, 5)
    b += stick(150, y0 + L, 150 + L, y0 + L) + stick(150 + L / 2, y0 + L / 2, 150 + L / 2, y0 + 1.5 * L)
    b += digit(260, y0, 7)
    b += stick(370, y0 + L - 14, 370 + L, y0 + L - 14) + stick(370, y0 + L + 14, 370 + L, y0 + L + 14)
    b += digit(480, y0, 2)
    sv('mathpuzzles-matchsticks', 590, 200, b)

    # shaded area: square minus quarter circle
    b = rect(100, 40, 300, 300, '#fff')
    b += path('M100,40 L400,40 L400,340 A300,300 0 0 0 100,40 Z', PALE_RED, 3)
    b += path('M400,340 A300,300 0 0 0 100,40', 'none', 3, RED)
    b += rect(100, 40, 300, 300, 'none')
    b += dim_h(100, 400, 372, '10 cm', 22, above=False) + dim_v(66, 40, 340, '10 cm', 22, right=False)
    sv('mathpuzzles-shaded-corner', 510, 410, '<g transform="translate(40,0)">' + b + '</g>')

    # shortest grid paths, 4 by 3 blocks
    b = ''
    c0x, c0y, s = 90, 40, 100
    for i in range(5):
        b += line(c0x + i * s, c0y, c0x + i * s, c0y + 3 * s)
    for j in range(4):
        b += line(c0x, c0y + j * s, c0x + 4 * s, c0y + j * s)
    b += dot(c0x, c0y + 3 * s, 12, RED) + label(c0x - 30, c0y + 3 * s + 10, 'A', 30, weight='bold', color=RED)
    b += dot(c0x + 4 * s, c0y, 12, BLUE) + label(c0x + 4 * s + 30, c0y - 6, 'B', 30, weight='bold', color=BLUE)
    sv('mathpuzzles-grid-paths', 560, 380, b)


# =====================================================================
# CARS
# =====================================================================
def cars():
    # H pattern
    xs = [150, 300, 450]
    b = line(150, 180, 450, 180, 8)
    for x in xs:
        b += line(x, 80, x, 280, 8)
    labs = [('1', 150, 60), ('3', 300, 60), ('5', 450, 60), ('2', 150, 300), ('?', 300, 300), ('R', 450, 300)]
    for t, x, y in labs:
        q = t == '?'
        b += circ(x, y, 32, YEL if q else '#fff', 3, RED if q else INK) + label(x, y + 1, t, 32, color=RED if q else INK, weight='bold')
    b += dot(300, 180, 14)
    sv('cars-gear-pattern', 600, 360, b)

    # rev counter
    cx, cy, R = 300, 250, 170
    b = path(f'M{cx + R*math.cos(math.radians(225))},{cy - R*math.sin(math.radians(225))} A{R},{R} 0 1 1 {cx + R*math.cos(math.radians(-45))},{cy - R*math.sin(math.radians(-45))}', 'none', 4)
    for k in range(0, 17):
        v = k / 2
        a = math.radians(225 - v * 270 / 8)
        r1 = R - (26 if k % 2 == 0 else 14)
        col = RED if v >= 6.5 else INK
        b += line(cx + r1 * math.cos(a), cy - r1 * math.sin(a), cx + R * math.cos(a), cy - R * math.sin(a), 4 if k % 2 == 0 else 2.5, col)
        if k % 2 == 0:
            b += label(cx + (R + 30) * math.cos(a), cy - (R + 30) * math.sin(a), int(v), 28, weight='bold', color=col)
    a = math.radians(225 - 3 * 270 / 8)
    b += line(cx, cy, cx + (R - 12) * math.cos(a), cy - (R - 12) * math.sin(a), 7, RED) + dot(cx, cy, 16)
    b += label(cx, cy + 80, '×1000 r/min', 24)
    sv('cars-rev-counter', 600, 420, b)

    # fuel gauge
    cx, cy, R = 300, 300, 220
    b = path(f'M{cx + R*math.cos(math.radians(150))},{cy - R*math.sin(math.radians(150))} A{R},{R} 0 0 1 {cx + R*math.cos(math.radians(30))},{cy - R*math.sin(math.radians(30))}', 'none', 4)
    for f in (0, 0.25, 0.5, 0.75, 1):
        a = math.radians(150 - 120 * f)
        r1 = R - (34 if f in (0, 0.5, 1) else 22)
        b += line(cx + r1 * math.cos(a), cy - r1 * math.sin(a), cx + R * math.cos(a), cy - R * math.sin(a), 5)
    for f, t in ((0, 'E'), (0.5, '1/2'), (1, 'F')):
        a = math.radians(150 - 120 * f)
        b += label(cx + (R - 70) * math.cos(a), cy - (R - 70) * math.sin(a), t, 32, weight='bold')
    a = math.radians(150 - 120 * 0.25)
    b += line(cx, cy, cx + (R - 20) * math.cos(a), cy - (R - 20) * math.sin(a), 7, RED) + dot(cx, cy, 16)
    sv('cars-fuel-gauge', 600, 350, b)

    # give way sign
    v = [(100, 50), (500, 50), (300, 50 + 400 * math.sqrt(3) / 2)]
    g = (300, 50 + 400 * math.sqrt(3) / 6)
    k = (400 * math.sqrt(3) / 6 - 48) / (400 * math.sqrt(3) / 6)
    vi = [(g[0] + k * (x - g[0]), g[1] + k * (y - g[1])) for x, y in v]
    b = poly(v, RED, 14, RED) + poly(vi, '#fff', 3, '#fff')
    sv('cars-sign-triangle', 600, 420, b)

    # battery warning light
    b = rect(150, 150, 300, 170, 'none', 10, RED, 12)
    b += rect(195, 112, 60, 38, RED, 4, RED, 4) + rect(345, 112, 60, 38, RED, 4, RED, 4)
    b += line(200, 235, 250, 235, 10, RED) + line(350, 235, 400, 235, 10, RED) + line(375, 210, 375, 260, 10, RED)
    sv('cars-light-battery', 600, 380, b)

    # oil pressure light
    b = path('M170,200 L330,200 L360,230 L560,160 L566,176 L380,290 L170,290 Z', 'none', 10, RED)
    b += rect(230, 172, 50, 28, 'none', 8, RED)
    b += path('M170,215 C110,215 100,280 170,280', 'none', 10, RED)
    b += path('M566,206 C552,232 548,244 548,254 A18,18 0 0 0 584,254 C584,244 580,232 566,206 Z', RED, 3, RED)
    sv('cars-light-oil', 640, 340, b)

    # coolant temperature light
    b = rect(282, 50, 36, 210, 'none', 9, RED, 18)
    b += circ(300, 272, 32, RED, 3, RED)
    b += line(300, 110, 300, 250, 12, RED)
    for y in (90, 135, 180):
        b += line(326, y, 372, y, 8, RED)
    for k2, yy in enumerate((338, 372)):
        pts = [(140 + t * 4, yy + 10 * math.sin((140 + t * 4) / 40 * math.pi)) for t in range(81)]
        b += curve(pts, RED, 9)
    sv('cars-light-coolant', 600, 400, b)

    # tyre pressure light
    b = path('M210,70 C160,140 160,230 200,290 L400,290 C440,230 440,140 390,70', 'none', 10, RED)
    for x in range(222, 390, 34):
        b += line(x, 300, x, 322, 10, RED)
    b += line(300, 120, 300, 210, 16, RED) + dot(300, 248, 11, RED)
    sv('cars-light-tyre', 600, 360, b)

    # four-stroke panels
    b = ''
    specs = [('A', 'down', 'in'), ('B', 'up', None), ('C', 'down', 'spark'), ('D', 'up', 'out')]
    for i, (L, mv, extra) in enumerate(specs):
        cx = 95 + i * 180
        top, py = 110, 205
        lv_open = extra == 'in'
        rv_open = extra == 'out'
        b += line(cx - 60, top, cx - 60, 330) + line(cx + 60, top, cx + 60, 330)
        b += line(cx - 70, top, cx - 48, top) + line(cx - 12, top, cx + 12, top) + line(cx + 48, top, cx + 70, top)
        b += line(cx - 48, top, cx - 48, top - 50) + line(cx - 12, top, cx - 12, top - 50)
        b += line(cx + 12, top, cx + 12, top - 50) + line(cx + 48, top, cx + 48, top - 50)
        for vx, op in ((cx - 30, lv_open), (cx + 30, rv_open)):
            yv = top + (20 if op else 0)
            b += line(vx, yv, vx, top - 66, 3) + line(vx - 16, yv, vx + 16, yv, 7)
        b += rect(cx - 6, top - 74, 12, 30, INK, 2) if False else ''
        b += rect(cx - 58, py, 116, 60, '#fff')
        b += line(cx - 58, py + 14, cx + 58, py + 14, 2) + line(cx - 58, py + 24, cx + 58, py + 24, 2)
        cr = (cx, 372)
        ang = math.radians(-60 if mv == 'down' else 60)
        pin = (cr[0] + 28 * math.sin(ang), cr[1] - 28 * math.cos(ang) * (1 if mv == 'up' else -1))
        b += circ(cr[0], cr[1], 30, 'none', 3) + line(cx, py + 44, pin[0], pin[1], 6) + dot(pin[0], pin[1], 6)
        if mv == 'down':
            b += carrow([(cx, py + 8 - 55 + 70), (cx, py + 55)], BLUE, 5) if False else carrow([(cx + 82, py - 10), (cx + 82, py + 60)], BLUE, 5)
        else:
            b += carrow([(cx + 82, py + 60), (cx + 82, py - 10)], BLUE, 5)
        if extra == 'in':
            b += carrow([(cx - 30, top - 80), (cx - 30, top - 52), (cx - 30, top + 40)], RED, 4) if False else carrow([(cx - 66, top - 66), (cx - 32, top - 30), (cx - 34, top + 50)], RED, 4)
        if extra == 'out':
            b += carrow([(cx + 34, top + 50), (cx + 32, top - 30), (cx + 66, top - 66)], RED, 4)
        if extra == 'spark':
            for k3 in range(8):
                a = math.radians(k3 * 45 + 22)
                b += line(cx + 8 * math.cos(a), top + 30 + 8 * math.sin(a), cx + 34 * math.cos(a), top + 30 + 34 * math.sin(a), 4, RED)
        b += line(cx, top, cx, top - 30, 8)
        b += label(cx, 430, L, 30, weight='bold')
    sv('cars-four-stroke', 730, 455, b)

    # drive layout: front engine, rear wheels driven
    b = rect(200, 60, 200, 340, '#fff', 4, INK, 40)
    b += line(170, 120, 430, 120, 3)
    b += rect(225, 85, 150, 90, '#fff', 3) + label(300, 130, 'ENGINE', 22, weight='bold')
    b += line(300, 175, 300, 335, 6) + line(170, 335, 430, 335, 6)
    for x, y, drv in ((170, 120, False), (430, 120, False), (170, 335, True), (430, 335, True)):
        b += rect(x - 18, y - 45, 36, 90, RED if drv else '#fff', 3, INK, 8)
    b += carrow([(520, 260), (520, 90)], INK, 4) + label(520, 290, 'front', 22)
    sv('cars-drive-layout', 600, 460, b)

    # tyre sidewall size marking
    cx, cy = 375, 600
    b = path(f'M{cx-520},{cy} A520,520 0 0 1 {cx+520},{cy} L{cx+360},{cy} A360,360 0 0 0 {cx-360},{cy} Z', '#e9e9e9', 4)
    for k in range(-60, 61, 4):
        a = math.radians(90 + k * 0.62)
        b += line(cx + 520 * math.cos(a), cy - 520 * math.sin(a), cx + 500 * math.cos(a), cy - 500 * math.sin(a), 3)
    b += label(cx, 160, '205/55 R16 91V', 52, weight='bold')
    sv('cars-tyre-size', 750, 300, b)

    # camber (negative): front view
    b = rect(170, 70, 260, 120, '#fff', 3, INK, 20) + line(60, 352, 540, 352, 4)
    b += line(110, 260, 490, 260, 5)
    for x, rot in ((110, 9), (490, -9)):
        b += f'<g transform="rotate({rot} {x} 270)">' + rect(x - 28, 190, 56, 160, '#fff', 4, INK, 10) + line(x, 160, x, 370, 2, RED, '8 6') + '</g>'
        b += line(x, 150, x, 380, 2, BLUE, '4 6')
    sv('cars-camber', 600, 400, b)

    # toe-in: top view
    b = rect(180, 50, 240, 380, '#fff', 3, INK, 40)
    b += carrow([(545, 300), (545, 100)], INK, 4) + label(545, 330, 'front', 22)
    for x, y, rot in ((140, 130, 10), (460, 130, -10), (140, 350, 0), (460, 350, 0)):
        b += f'<g transform="rotate({rot} {x} {y})">' + rect(x - 20, y - 55, 40, 110, RED if rot else '#fff', 3, INK, 8) + line(x, y - 90, x, y + 90, 2, BLUE, '8 6') + '</g>'
    sv('cars-toe', 600, 470, b)

    # dipstick with oil below MIN
    b = circ(55, 165, 32, 'none', 6) + line(87, 165, 120, 165, 6)
    b += rect(120, 152, 560, 26, '#fff', 3, INK, 8)
    b += rect(630, 152, 50, 26, INK, 3, INK, 8) + rect(630, 152, 20, 26, INK, 0)
    for x, t in ((480, 'MAX'), (590, 'MIN')):
        b += line(x, 140, x, 190, 4, RED) + label(x, 118, t, 24, weight='bold', color=RED)
    b += label(655, 220, 'oil', 22, color=INK)
    sv('cars-dipstick', 720, 260, b)


# =====================================================================
# FLUIDS
# =====================================================================
def fluids():
    # floating block, 60% submerged
    b = rect(80, 180, 540, 220, WATER, 0) + line(80, 180, 620, 180, 3, BLUE)
    b += line(80, 110, 80, 400) + line(80, 400, 620, 400) + line(620, 110, 620, 400)
    b += rect(250, 90, 200, 150, '#fff', 3)
    b += rect(250, 180, 200, 60, PALE_RED, 0) + rect(250, 90, 200, 150, 'none', 3)
    b += dim_v(475, 90, 240, '', 20) + label(490, 135, 'whole block', 20, 'start')
    b += carrow([(350, 340), (350, 250)], RED, 5) + label(372, 316, 'F', 28, 'start', RED, 'bold')
    b += label(350, 210, '60%', 26, weight='bold')
    sv('fluids-floating-block', 700, 420, b)

    # continuity: pipe narrows
    b = path('M40,110 H300 L400,160 H700', 'none', 4) + path('M40,270 H300 L400,220 H700', 'none', 4)
    b += rect(40, 112, 260, 156, WATER, 0) + path('M300,112 L398,162 L398,218 L300,268 Z', WATER, 0) + rect(398, 162, 302, 56, WATER, 0)
    b += carrow([(90, 190), (220, 190)], BLUE, 5) + carrow([(470, 190), (640, 190)], BLUE, 5)
    b += label(170, 70, 'd = 10 cm', 24) + label(170, 310, 'v = 2 m/s', 24)
    b += label(550, 120, 'd = 5 cm', 24) + label(550, 260, 'v = ?', 26, color=RED, weight='bold')
    sv('fluids-pipe-narrowing', 740, 350, b)

    # velocity profiles A (turbulent, flat) and B (laminar, parabolic)
    b = ''
    for i, kind in enumerate(('turb', 'lam')):
        x0 = 60 + i * 350
        b += line(x0 - 30, 60, x0 + 270, 60, 4) + line(x0 - 30, 320, x0 + 270, 320, 4)
        b += line(x0, 60, x0, 320, 2, INK, '6 6')
        pts = []
        for k in range(-13, 14):
            r = k / 13
            u = (1 - r * r) if kind == 'lam' else (1 - abs(r)) ** (1 / 7)
            pts.append((x0 + 220 * u, 190 + 130 * r))
        b += curve(pts, RED, 3.5)
        for k in range(-12, 13, 3):
            r = k / 13
            u = (1 - r * r) if kind == 'lam' else (1 - abs(r)) ** (1 / 7)
            if u > 0.08:
                b += arrow([(x0, 190 + 130 * r), (x0 + 220 * u, 190 + 130 * r)])
        b += label(x0 + 120, 365, 'AB'[i], 32, weight='bold')
    sv('fluids-velocity-profiles', 700, 395, b)

    # tank depth 5 m, point P at bottom
    b = rect(150, 110, 300, 230, WATER, 0) + line(150, 110, 450, 110, 3, BLUE)
    b += path('M150,50 V340 H450 V50', 'none', 5)
    b += dot(300, 330, 9, RED) + label(300, 305, 'P', 26, color=RED, weight='bold')
    b += dim_v(500, 110, 340, '5 m', 26)
    b += path('M280,98 L300,110 L320,98', 'none', 2.5, BLUE)
    sv('fluids-tank-depth', 600, 380, b)

    # hydraulic press
    b = path('M80,120 V330 H560 V120', 'none', 0)
    b += path('M90,150 H150 V300 H420 V150 H660 V360 H90 Z', WATER, 0)
    b += path('M90,100 V360 H660 V100 M150,100 V300 H420 V100', 'none', 4)
    b += rect(92, 130, 56, 22, INK, 2) + rect(422, 130, 236, 22, INK, 2)
    b += carrow([(120, 30), (120, 122)], RED, 5) + label(140, 60, '100 N', 24, 'start', RED, 'bold')
    b += carrow([(540, 125), (540, 40)], RED, 5) + label(560, 60, 'F = ?', 24, 'start', RED, 'bold')
    b += label(120, 400, 'area 0.01 m²', 22) + label(540, 400, 'area 0.5 m²', 22)
    sv('fluids-hydraulic-press', 740, 430, b)

    # three holes in a tank
    b = rect(100, 80, 200, 300, WATER, 0) + line(100, 80, 300, 80, 3, BLUE)
    b += path('M100,40 V380 H300 V40', 'none', 5)
    for (y, L, k) in ((150, 'A', 0.6), (230, 'B', 0.9), (310, 'C', 1.2)):
        h = (y - 80) / 100
        v = math.sqrt(h)
        pts = []
        for t in range(40):
            tt = t / 39 * 1.1
            x = 300 + 160 * v * tt * 1.6
            yy = y + 160 * tt * tt * 0.9
            if yy > 380:
                break
            pts.append((x, yy))
        b += curve(pts, BLUE, 4)
        b += label(270, y, L, 26, weight='bold', color=RED)
    b += line(280, 380, 720, 380, 3)
    sv('fluids-three-holes', 740, 410, b)

    # Torricelli: hole 5 m below surface
    b = rect(120, 90, 240, 290, WATER, 0) + line(120, 90, 360, 90, 3, BLUE)
    b += path('M120,40 V380 H360 V40', 'none', 5)
    pts = [(360 + t * 6, 300 + (t * 6) ** 2 / 400) for t in range(0, 50) if 300 + (t * 6) ** 2 / 400 < 380]
    b += curve(pts, BLUE, 5) + line(340, 380, 700, 380, 3)
    b += dim_v(80, 90, 300, '5 m', 26, right=False)
    b += line(80, 300, 360, 300, 1.5, INK, '6 6')
    b += carrow([(380, 260), (470, 260)], RED, 4) + label(495, 260, 'v = ?', 26, 'start', RED, 'bold')
    sv('fluids-torricelli', 720, 410, b)

    # pump and system curves crossing at Q = 30 L/s, H = 40 m
    x0, y0, w, h = 100, 40, 520, 300
    sx = lambda q: x0 + q / 60 * w
    sy = lambda H: y0 + h - H / 80 * h
    b = axes(x0, y0, w, h, '', '')
    b += label(x0 + w / 2, y0 + h + 58, 'flow rate Q (L/s)', 20) + label(30, y0 + h / 2, 'head\nH (m)', 20)
    for q in range(0, 61, 10):
        b += line(sx(q), y0 + h, sx(q), y0 + h + 8, 2) + label(sx(q), y0 + h + 24, q, 18)
    for H in range(0, 81, 20):
        b += line(x0 - 8, sy(H), x0, sy(H), 2) + label(x0 - 14, sy(H), H, 18, 'end')
        if H:
            b += line(x0, sy(H), x0 + w, sy(H), 1, '#bbb')
    pump = [(sx(q), sy(60 - 20 / 900 * q * q)) for q in range(0, 53)]
    sysc = [(sx(q), sy(15 + 25 / 900 * q * q)) for q in range(0, 50)]
    b += curve(pump, RED, 4) + curve(sysc, BLUE, 4)
    b += label(sx(8), sy(66), 'pump', 22, 'start', RED, 'bold') + label(sx(44), sy(76), 'system', 22, 'end', BLUE, 'bold')
    b += dot(sx(30), sy(40), 9) + label(sx(30), sy(40) + 30, 'A', 28, 'middle', INK, 'bold')
    sv('fluids-pump-curves', 700, 420, b)


# =====================================================================
# POWER
# =====================================================================
def power():
    # single-line diagram
    y = 120
    b = line(115, y, 650, y, 3)
    b += circ(80, y, 35) + path(f'M58,{y} C66,{y-22} 74,{y-22} 80,{y} S94,{y+22} 102,{y}')
    for x in (210, 530):
        b += circ(x - 14, y, 26) + circ(x + 14, y, 26, 'none')
    b += rect(318, y - 22, 44, 44)
    b += carrow([(650, y), (650, y + 70)], INK, 4)
    b += line(650, y, 690, y, 0)
    for x, t in ((80, 'A'), (210, 'B'), (340, 'C'), (440, 'D'), (530, 'E')):
        b += tag(x, 46, t, 24, RED)
    b += label(440, y + 26, '', 18)
    b += label(650, y + 110, 'load', 22)
    sv('power-single-line', 740, 260, b)

    # three-phase phasors, Va at 0 deg
    O = (300, 220)
    b = line(O[0] - 230, O[1], O[0] + 250, O[1], 1.5, '#999', '6 6')
    for t, a, col in (('Va', 0, RED), ('Vb', -120, BLUE), ('Vc', 120, INK)):
        r = math.radians(a)
        E = (O[0] + 180 * math.cos(r), O[1] - 180 * math.sin(r))
        b += carrow([O, E], col, 5) if col != INK else arrow([O, E])
        b += label(E[0] + 34 * math.cos(r), E[1] - 34 * math.sin(r), t, 26, color=col, weight='bold')
    b += dot(O[0], O[1], 7)
    sv('power-phasors', 600, 440, b)

    # transformer turns ratio
    b = ''
    def coil(x, y0, n, face):
        d = f'M{x},{y0}'
        for i in range(n):
            d += f' a20,20 0 0 {1 if face > 0 else 0} 0,40'
        return path(d, 'none', 3)
    b += coil(250, 90, 6, 1) + coil(450, 90, 6, -1)
    b += line(300, 80, 300, 340, 4) + line(400, 80, 400, 340, 4)
    b += line(250, 90, 140, 90) + line(250, 330, 140, 330) + line(450, 90, 560, 90) + line(450, 330, 560, 330)
    b += circ(140, 90, 7) + circ(140, 330, 7) + circ(560, 90, 7) + circ(560, 330, 7)
    b += label(250, 372, 'N₁ = 500', 22) + label(450, 372, 'N₂ = 50', 22)
    b += label(130, 210, 'V₁ = 230 V', 24, 'end', BLUE, 'bold') + label(570, 210, 'V₂ = ?', 24, 'start', RED, 'bold')
    sv('power-transformer-turns', 740, 400, '<g transform="translate(20,0)">' + b + '</g>')

    # power triangle P=80, Q=60
    O = (90, 340)
    sc = 5
    Pp = (O[0] + 80 * sc, O[1])
    Qp = (Pp[0], O[1] - 60 * sc)
    b = poly([O, Pp, Qp], '#fff', 4)
    b += rect(Pp[0] - 22, Pp[1] - 22, 22, 22, 'none', 2)
    b += label((O[0] + Pp[0]) / 2, O[1] + 30, 'P = 80 kW', 24, weight='bold')
    b += label(Pp[0] + 16, (Pp[1] + Qp[1]) / 2, 'Q = 60 kVAR', 24, 'start', weight='bold')
    b += label((O[0] + Qp[0]) / 2 - 30, (O[1] + Qp[1]) / 2 - 24, 'S = ?', 26, color=RED, weight='bold')
    b += ang_mark(O, Pp, Qp, 70, 'φ', 100, BLUE, 26)
    sv('power-triangle', 720, 400, b)

    # sine wave: peak 325 V, period 20 ms
    x0, y0, w, h = 100, 40, 560, 300
    mid = y0 + h / 2
    b = arrow([(x0, mid), (x0 + w + 20, mid)]) + arrow([(x0, y0 + h + 10), (x0, y0 - 14)])
    pts = [(x0 + t * 4, mid - 120 * math.sin(2 * math.pi * t * 4 / 240)) for t in range(0, 121)]
    b += curve(pts, RED, 4)
    b += line(x0, mid - 120, x0 + 60, mid - 120, 2, INK, '6 6') + label(x0 - 10, mid - 120, '325 V', 22, 'end')
    b += line(x0, mid + 120, x0 + 180, mid + 120, 2, INK, '6 6') + label(x0 - 10, mid + 120, '−325 V', 22, 'end')
    b += label(x0 - 10, mid, '0', 22, 'end')
    b += line(x0 + 240, mid - 8, x0 + 240, mid + 8, 3) + label(x0 + 248, mid + 26, '20 ms', 20, 'start')
    b += line(x0 + 480, mid - 8, x0 + 480, mid + 8, 3) + label(x0 + 488, mid + 26, '40 ms', 20, 'start')
    b += label(x0 + w + 10, mid - 22, 't', 22) + label(x0 + 20, y0 - 18, 'v', 22, 'start')
    sv('power-sine-wave', 720, 380, b)

    # daily load curve, steps 40/80/100/60 MW
    x0, y0, w, h = 100, 40, 540, 280
    sx = lambda t: x0 + t / 24 * w
    sy = lambda P: y0 + h - P / 120 * h
    b = axes(x0, y0, w, h, '', '')
    for t in range(0, 25, 6):
        b += line(sx(t), y0 + h, sx(t), y0 + h + 8, 2) + label(sx(t), y0 + h + 24, t, 18)
    for P in range(0, 121, 20):
        b += line(x0 - 8, sy(P), x0, sy(P), 2) + label(x0 - 14, sy(P), P, 18, 'end')
        if P:
            b += line(x0, sy(P), x0 + w, sy(P), 1, '#bbb')
    steps = [(0, 6, 40), (6, 12, 80), (12, 18, 100), (18, 24, 60)]
    for a, c, P in steps:
        b += rect(sx(a), sy(P), sx(c) - sx(a), sy(0) - sy(P), PALE_RED, 0)
    d = f'M{sx(0)},{sy(40)}'
    for a, c, P in steps:
        d += f' L{sx(a)},{sy(P)} L{sx(c)},{sy(P)}'
    b += path(d, 'none', 4, RED)
    b += label(x0 + w / 2, y0 + h + 56, 'hour of day', 20) + label(40, y0 + h / 2, 'load\n(MW)', 20)
    sv('power-load-curve', 700, 410, b)


# =====================================================================
# MATERIALS
# =====================================================================
def materials():
    # stress-strain with lettered points
    x0, y0, w, h = 110, 40, 560, 300
    b = axes(x0, y0, w, h, '', '') + label(x0 + w, y0 + h + 28, 'strain', 22, 'end') + label(x0 - 14, y0 + h / 2, 'stress', 22, 'end')
    Y = (x0 + 60, y0 + h - 180)
    pts = [(x0, y0 + h), Y]
    for t in range(1, 41):
        s = t / 40
        x = Y[0] + s * 300
        y = Y[1] - 90 * math.sin(s * math.pi / 2) ** 0.8
        pts.append((x, y))
    U = pts[-1]
    for t in range(1, 21):
        s = t / 20
        pts.append((U[0] + s * 150, U[1] + 70 * s * s))
    F = pts[-1]
    b += curve(pts, RED, 4)
    b += tag(Y[0] - 26, Y[1] - 22, 'A', 22, INK) + tag(U[0], U[1] - 32, 'B', 22, INK) + tag(F[0] + 30, F[1] - 18, 'C', 22, INK)
    b += path(f'M{F[0]-10},{F[1]-10} L{F[0]+10},{F[1]+10} M{F[0]+10},{F[1]-10} L{F[0]-10},{F[1]+10}', 'none', 3)
    sv('materials-ss-points', 720, 380, b)

    # elastic line, 200 MPa at strain 0.001
    x0, y0, w, h = 120, 40, 500, 280
    sx = lambda e: x0 + e / 0.002 * w
    sy = lambda s: y0 + h - s / 400 * h
    b = axes(x0, y0, w, h, '', '')
    for e in (0, 0.0005, 0.001, 0.0015, 0.002):
        b += line(sx(e), y0 + h, sx(e), y0 + h + 8, 2) + label(sx(e), y0 + h + 24, f'{e:g}', 18)
    for s in range(0, 401, 100):
        b += line(x0 - 8, sy(s), x0, sy(s), 2) + label(x0 - 14, sy(s), s, 18, 'end')
        if s:
            b += line(x0, sy(s), x0 + w, sy(s), 1, '#bbb')
    b += curve([(sx(0), sy(0)), (sx(0.0017), sy(340))], RED, 4)
    b += line(sx(0.001), sy(200), sx(0.001), sy(0), 2, BLUE, '6 6') + line(sx(0), sy(200), sx(0.001), sy(200), 2, BLUE, '6 6')
    b += dot(sx(0.001), sy(200), 7, BLUE)
    b += label(x0 + w / 2, y0 + h + 56, 'strain', 20) + label(46, y0 + h / 2, 'stress\n(MPa)', 20)
    sv('materials-elastic-line', 700, 410, b)

    # eutectic phase diagram
    x0, y0, w, h = 100, 40, 520, 300
    sx = lambda c: x0 + c / 100 * w
    sy = lambda T: y0 + h - T / 100 * h
    b = rect(x0, y0, w, h, 'none', 3)
    TA, TB, TE, CE = 85, 70, 35, 60
    liqL = [(sx(c), sy(TA - (TA - TE) * (c / CE) ** 1.1)) for c in range(0, CE + 1, 2)]
    liqR = [(sx(c), sy(TE + (TB - TE) * ((c - CE) / (100 - CE)) ** 0.9)) for c in range(CE, 101, 2)]
    b += curve(liqL, INK, 3.5) + curve(liqR, INK, 3.5)
    solA = [(sx(0), sy(TA)), (sx(15), sy(TE))]
    solB = [(sx(100), sy(TB)), (sx(90), sy(TE))]
    b += curve(solA, INK, 3) + curve(solB, INK, 3)
    b += curve([(sx(15), sy(TE)), (sx(90), sy(TE))], INK, 3.5)
    b += curve([(sx(15), sy(TE)), (sx(10), sy(0))], INK, 3) + curve([(sx(90), sy(TE)), (sx(94), sy(0))], INK, 3)
    b += dot(sx(CE), sy(TE), 8, RED) + label(sx(CE), sy(TE) - 26, 'E', 24, color=RED, weight='bold')
    b += label(sx(50), sy(80), 'A', 26, weight='bold') + label(sx(28), sy(52), 'B', 26, weight='bold')
    b += label(sx(80), sy(44), 'C', 26, weight='bold') + label(sx(52), sy(16), 'D', 26, weight='bold')
    b += label(sx(4.5), sy(20), 'α', 24) + label(sx(97), sy(20), 'β', 24)
    for c in range(0, 101, 20):
        b += line(sx(c), y0 + h, sx(c), y0 + h + 8, 2) + label(sx(c), y0 + h + 24, c, 18)
    b += label(x0 + w / 2, y0 + h + 56, '% of metal B', 20) + label(46, y0 + h / 2, 'T', 22)
    sv('materials-phase-diagram', 700, 410, b)

    # S-N curve, endurance limit 250 MPa
    x0, y0, w, h = 140, 40, 520, 280
    sx = lambda lg: x0 + (lg - 3) / 6 * w
    sy = lambda s: y0 + h - s / 600 * h
    b = axes(x0, y0, w, h, '', '')
    for lg in range(3, 10):
        b += line(sx(lg), y0 + h, sx(lg), y0 + h + 8, 2) + f'<text x="{sx(lg):.1f}" y="{y0+h+30}" font-size="18" text-anchor="middle" {T}>10<tspan dy="-8" font-size="14">{lg}</tspan></text>'
    for s in range(0, 601, 100):
        b += line(x0 - 8, sy(s), x0, sy(s), 2) + label(x0 - 14, sy(s), s, 18, 'end')
        if s:
            b += line(x0, sy(s), x0 + w, sy(s), 1, '#bbb')
    pts = []
    for k in range(0, 61):
        lg = 3 + k / 10
        s = 250 + 250 * max(0, (6.3 - lg) / 3.3) ** 1.3
        pts.append((sx(lg), sy(s)))
    b += curve(pts, RED, 4)
    b += label(x0 + w / 2, y0 + h + 60, 'number of cycles N (log scale)', 20) + label(52, y0 + h / 2, 'stress\n(MPa)', 20)
    sv('materials-sn-curve', 720, 420, b)

    # creep curve stages
    x0, y0, w, h = 110, 40, 560, 300
    b = axes(x0, y0, w, h, '', '') + label(x0 + w, y0 + h + 28, 'time', 22, 'end') + label(x0 - 14, y0 + h / 2, 'strain', 22, 'end')
    pts = []
    for k in range(0, 101):
        t = k / 100
        e = 0.12 + 0.25 * (1 - math.exp(-t / 0.05)) + 0.35 * t + 0.25 * max(0, (t - 0.7) / 0.3) ** 2.6
        pts.append((x0 + 20 + t * 480, y0 + h - 30 - e * 230))
    b += curve(pts, RED, 4)
    E = pts[-1]
    b += path(f'M{E[0]-10},{E[1]-10} L{E[0]+10},{E[1]+10} M{E[0]+10},{E[1]-10} L{E[0]-10},{E[1]+10}', 'none', 3)
    for t in (0.17, 0.7):
        xx = x0 + 20 + t * 480
        b += line(xx, y0, xx, y0 + h, 2, BLUE, '6 6')
    b += label(x0 + 20 + 0.08 * 480, y0 + 20, 'A', 26, weight='bold') + label(x0 + 20 + 0.44 * 480, y0 + 20, 'B', 26, weight='bold') + label(x0 + 20 + 0.86 * 480, y0 + 20, 'C', 26, weight='bold')
    sv('materials-creep-curve', 720, 380, b)

    # Miller plane (110) in a cube
    L = 200
    ox, oy = 210, 300

    def P(x, y, z):
        return (ox + y * L - x * 0.5 * L, oy - z * L + x * 0.38 * L)
    corners = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    b = ''
    plane = [P(1, 0, 0), P(0, 1, 0), P(0, 1, 1), P(1, 0, 1)]
    b += poly(plane, PALE_RED, 3, RED)
    for a in corners:
        for c in corners:
            if sum(abs(a[i] - c[i]) for i in range(3)) == 1 and a < c:
                hidden = a == (0, 0, 0) or c == (0, 0, 0)
                p1, p2 = P(*a), P(*c)
                b += line(p1[0], p1[1], p2[0], p2[1], 3, INK, '8 6' if hidden else '')
    O = P(0, 0, 0)
    for v, t in (((1.55, 0, 0), 'x'), ((0, 1.45, 0), 'y'), ((0, 0, 1.3), 'z')):
        E = P(*v)
        b += carrow([O, E], BLUE, 3)
        b += label(E[0] + (-18 if t == 'x' else 18 if t == 'y' else 0), E[1] + (14 if t == 'x' else 0 if t == 'y' else -18), t, 26, color=BLUE, weight='bold')
    b += dot(O[0], O[1], 6, BLUE)
    sv('materials-miller-plane', 560, 460, b)


# =====================================================================
# MICRO
# =====================================================================
def square_wave(x0, ylo, yhi, segs, sx):
    d = ''
    t = 0
    lvl = segs[0][0]
    d = f'M{sx(0)},{yhi if lvl else ylo}'
    for v, dur in segs:
        y = yhi if v else ylo
        d += f' L{sx(t)},{y} L{sx(t+dur)},{y}'
        t += dur
    return path(d, 'none', 4, RED)


def micro():
    # LED blinking 1 s on, 1 s off
    x0, w = 120, 480
    sx = lambda t: x0 + t / 4 * w
    b = arrow([(x0, 260), (x0 + w + 30, 260)])
    b += square_wave(x0, 230, 110, [(1, 1), (0, 1), (1, 1), (0, 1)], sx)
    for t in range(5):
        b += line(sx(t), 252, sx(t), 268, 2) + label(sx(t), 288, t, 20)
    b += label(x0 + w + 44, 288, 't (s)', 20) + label(x0 - 14, 110, 'ON', 22, 'end', weight='bold') + label(x0 - 14, 230, 'OFF', 22, 'end', weight='bold')
    b += line(x0, 100, x0, 260, 2)
    sv('micro-led-blink', 700, 320, b)

    # PWM 5 V, period 4 ms, high 1 ms
    x0, w = 110, 500
    sx = lambda t: x0 + t / 12 * w
    b = arrow([(x0, 260), (x0 + w + 30, 260)]) + arrow([(x0, 270), (x0, 70)])
    b += square_wave(x0, 258, 110, [(1, 1), (0, 3), (1, 1), (0, 3), (1, 1), (0, 3)], sx)
    for t in range(0, 13, 1):
        b += line(sx(t), 252, sx(t), 268, 2)
        if t % 2 == 0 or t in (1,):
            b += label(sx(t), 288, t, 18)
    b += label(x0 + w + 50, 288, 't (ms)', 20) + label(x0 - 12, 110, '5 V', 22, 'end') + label(x0 - 12, 258, '0 V', 22, 'end')
    sv('micro-pwm', 700, 320, b)

    # LED with resistor
    b = line(120, 70, 480, 70) + line(120, 330, 480, 330)
    b += circ(120, 200, 36) + label(120, 182, '+', 24) + label(120, 220, '−', 24)
    b += line(120, 70, 120, 164) + line(120, 236, 120, 330)
    b += label(70, 200, '5 V', 24, 'end', weight='bold')
    b += resistor_h(200, 400, 70, '330 Ω')
    b += line(480, 70, 480, 160)
    b += poly([(452, 160), (508, 160), (480, 210)], '#fff') + line(452, 210, 508, 210) + line(480, 210, 480, 330)
    b += carrow([(520, 168), (560, 140)], RED, 3) + carrow([(526, 196), (566, 168)], RED, 3)
    b += label(580, 210, 'LED\n2 V', 22, 'start')
    sv('micro-led-resistor', 700, 380, b)

    # pull-up resistor and button
    b = label(200, 40, '+5 V', 24, weight='bold') + line(170, 62, 230, 62, 4) + line(200, 62, 200, 90)
    b += resistor_v(200, 90, 210, 'R  10 kΩ')
    b += line(200, 210, 200, 260) + dot(200, 230, 7) + line(200, 230, 380, 230)
    b += rect(380, 200, 140, 60, '#fff') + label(450, 230, 'input pin', 20)
    b += line(200, 260, 200, 280) + dot(200, 280, 6) + line(200, 280, 236, 318, 4) + dot(200, 330, 6)
    b += line(250, 296, 290, 296, 3) + line(270, 280, 270, 296, 3)
    b += line(200, 330, 200, 350) + ground(200, 350)
    b += label(120, 305, 'button', 20, 'end')
    sv('micro-pullup', 600, 400, b)

    # voltage divider into ADC
    b = label(200, 40, '+5 V', 24, weight='bold') + line(170, 62, 230, 62, 4) + line(200, 62, 200, 80)
    b += resistor_v(200, 80, 190, '10 kΩ')
    b += dot(200, 200, 7) + line(200, 190, 200, 210) + line(200, 200, 380, 200)
    b += rect(380, 170, 150, 60, '#fff') + label(455, 200, 'ADC pin', 20)
    b += resistor_v(200, 210, 320, '10 kΩ') + ground(200, 320)
    b += label(290, 178, 'V = ?', 22, color=RED, weight='bold')
    sv('micro-divider', 600, 380, b)

    # 8 LEDs showing a byte, 10100101
    bits = [1, 0, 1, 0, 0, 1, 0, 1]
    b = ''
    for i, v in enumerate(bits):
        x = 70 + i * 80
        b += circ(x, 110, 28, RED if v else '#fff', 3, INK)
        if v:
            for k in range(8):
                a = math.radians(k * 45)
                b += line(x + 36 * math.cos(a), 110 + 36 * math.sin(a), x + 46 * math.cos(a), 110 + 46 * math.sin(a), 3, RED)
        b += label(x, 185, f'bit {7 - i}', 18, color=BLUE)
    sv('micro-led-byte', 700, 220, b)

    # UART frame
    x0 = 70
    bw = 56
    sx = lambda t: x0 + t * bw
    hi, lo = 90, 190
    segs = [(1, 1), (0, 1)]
    data = [1, 0, 1, 1, 0, 0, 1, 0]
    for v in data:
        segs.append((v, 1))
    segs += [(1, 1), (1, 0.6)]
    b = square_wave(x0, lo, hi, segs, sx)
    for t in range(1, 12):
        b += line(sx(t), 70, sx(t), 210, 1.5, '#999', '4 5')
    b += tag(sx(1.5), 240, 'A', 22, INK)
    for i in range(8):
        b += label(sx(2.5 + i), 240, f'D{i}', 18, color=BLUE)
    b += tag(sx(10.5), 240, 'B', 22, INK)
    b += label(sx(0.5), 60, 'idle', 18) + label(x0 - 12, hi, '1', 20, 'end') + label(x0 - 12, lo, '0', 20, 'end')
    sv('micro-uart-frame', 740, 280, b)

    # H-bridge
    b = line(140, 60, 560, 60, 4) + label(350, 34, '+V', 24, weight='bold')
    b += line(140, 370, 560, 370, 4) + ground(350, 370)
    for x in (140, 560):
        b += line(x, 60, x, 110) + line(x, 160, x, 260) + line(x, 310, x, 370)
        for ys in (110, 260):
            b += dot(x, ys, 6) + line(x, ys, x - 28, ys + 44, 4) + dot(x, ys + 50, 6)
    b += line(140, 210, 300, 210) + line(400, 210, 560, 210)
    b += circ(350, 210, 50) + label(350, 210, 'M', 32, weight='bold')
    for t, x, y in (('S1', 80, 135), ('S2', 620, 135), ('S3', 80, 285), ('S4', 620, 285)):
        b += label(x, y, t, 24, weight='bold', color=BLUE)
    sv('micro-h-bridge', 700, 420, b)


# =====================================================================
# LOGIC DESIGN
# =====================================================================
def logic():
    # truth table (NAND)
    rows = [('A', 'B', 'Y'), (0, 0, 1), (0, 1, 1), (1, 0, 1), (1, 1, 0)]
    b = ''
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            fill = '#eee' if r == 0 else '#fff'
            b += rect(60 + c * 100, 20 + r * 56, 100, 56, fill) + label(110 + c * 100, 48 + r * 56, v, 26, color=RED if c == 2 and r else INK, weight='bold')
    sv('logicdesign-truth-table', 420, 320, b)

    # half adder
    b = ''
    gx, ga = g_or(300, 110, xor=True)
    hx, hb = g_and(300, 270)
    b += gx + hx
    b += label(60, 92, 'A', 26, weight='bold') + label(60, 252, 'B', 26, weight='bold') if False else ''
    b += label(56, 92, 'A', 26, 'end', weight='bold') + label(56, 288, 'B', 26, 'end', weight='bold')
    b += wire([(70, 92), (304, 92)]) + wire([(70, 288), (300, 288)])
    b += wire([(150, 92), (150, 252), (300, 252)]) + dot(150, 92)
    b += wire([(210, 288), (210, 128), (304, 128)]) + dot(210, 288)
    b += wire([ga, (520, 110)]) + wire([hb, (520, 270)])
    b += label(532, 110, 'S', 26, 'start', weight='bold') + label(532, 270, 'C', 26, 'start', weight='bold')
    sv('logicdesign-half-adder', 600, 360, b)

    # 2-to-4 decoder
    b = rect(220, 50, 200, 280, '#fff', 3) + label(300, 190, '2-to-4\ndecoder', 24, weight='bold')
    for t, v, y in (('A1', 1, 140), ('A0', 0, 240)):
        b += line(120, y, 220, y) + label(110, y, f'{t} = {v}', 22, 'end', weight='bold')
    for i in range(4):
        y = 85 + i * 70
        b += line(420, y, 520, y) + label(410, y, f'Y{i}', 20, 'end') + label(530, y, '?', 24, 'start', RED, 'bold')
    sv('logicdesign-decoder', 600, 370, b)

    # 3-variable K-map, ones where C=1, one group of four
    cols = ['00', '01', '11', '10']
    km = {(0, '00'): 0, (0, '01'): 1, (0, '11'): 1, (0, '10'): 0, (1, '00'): 0, (1, '01'): 1, (1, '11'): 1, (1, '10'): 0}
    x0, y0, cw, ch = 170, 90, 100, 80
    b = label(x0 - 50, y0 - 40, 'A \\ BC', 22, weight='bold')
    for c, cv in enumerate(cols):
        b += label(x0 + c * cw + cw / 2, y0 - 22, cv, 22, color=BLUE, weight='bold')
    for r in range(2):
        b += label(x0 - 26, y0 + r * ch + ch / 2, r, 22, color=BLUE, weight='bold')
        for c, cv in enumerate(cols):
            b += rect(x0 + c * cw, y0 + r * ch, cw, ch) + label(x0 + c * cw + cw / 2, y0 + r * ch + ch / 2, km[(r, cv)], 28)
    b += rect(x0 + cw + 12, y0 + 10, 2 * cw - 24, 2 * ch - 20, 'none', 4, RED, 30)
    sv('logicdesign-kmap3', 600, 290, b)

    # 4-variable K-map, ones in four corners
    x0, y0, cw, ch = 190, 80, 90, 64
    ones = {(0, 0), (0, 3), (3, 0), (3, 3)}
    b = label(x0 - 60, y0 - 34, 'AB \\ CD', 20, weight='bold')
    for c, cv in enumerate(cols):
        b += label(x0 + c * cw + cw / 2, y0 - 20, cv, 20, color=BLUE, weight='bold')
    for r, rv in enumerate(cols):
        b += label(x0 - 30, y0 + r * ch + ch / 2, rv, 20, color=BLUE, weight='bold')
        for c in range(4):
            b += rect(x0 + c * cw, y0 + r * ch, cw, ch) + label(x0 + c * cw + cw / 2, y0 + r * ch + ch / 2, 1 if (r, c) in ones else 0, 26, color=RED if (r, c) in ones else INK, weight='bold' if (r, c) in ones else 'normal')
    sv('logicdesign-kmap4', 620, 360, b)

    # gate circuit Y = (A AND B) OR (NOT C), A=1, B=0, C=1
    b = ''
    ag, ao = g_and(200, 110)
    ng, no = g_not(210, 270)
    og, oo = g_or(400, 190)
    b += ag + ng + og
    b += wire([(90, 92), (200, 92)]) + wire([(90, 128), (200, 128)]) + wire([(90, 270), (210, 270)])
    b += label(80, 92, 'A = 1', 22, 'end', weight='bold') + label(80, 128, 'B = 0', 22, 'end', weight='bold') + label(80, 270, 'C = 1', 22, 'end', weight='bold')
    b += wire([ao, (340, 110), (340, 172), (410, 172)]) + wire([no, (340, 270), (340, 208), (410, 208)])
    b += wire([oo, (560, 190)]) + label(572, 190, 'Y', 26, 'start', RED, 'bold')
    sv('logicdesign-gate-circuit', 640, 340, b)

    # T flip-flop: Q toggles on rising edges (half clock frequency)
    x0, w = 90, 560
    sx = lambda t: x0 + t / 8 * w
    b = ''
    clk = []
    for i in range(8):
        clk += [(0, 0.5), (1, 0.5)]
    b += square_wave(x0, 140, 70, [(0, 0.5)] + [(1, 0.5), (0, 0.5)] * 7 + [(1, 0.5)], sx).replace(RED, INK)
    q = [(0, 0.5)] + [(1, 1), (0, 1)] * 3 + [(1, 1), (0, 0.5)]
    b += square_wave(x0, 290, 220, q, sx)
    b += label(x0 - 14, 105, 'CLK', 22, 'end', weight='bold') + label(x0 - 14, 255, 'Q', 22, 'end', weight='bold', color=RED)
    sv('logicdesign-toggle-timing', 700, 330, b)

    # state diagram
    S = {'S0': (130, 220), 'S1': (370, 220), 'S2': (610, 220)}
    r = 48
    b = ''
    def bez(p0, c, p1, lab, lp):
        return f'<path d="M{p0[0]:.1f},{p0[1]:.1f} Q{c[0]:.1f},{c[1]:.1f} {p1[0]:.1f},{p1[1]:.1f}" stroke="{INK}" stroke-width="3" fill="none" marker-end="url(#ah)"/>' + label(lp[0], lp[1], lab, 24, color=RED, weight='bold')
    def edge(a, c, up, lab):
        (x1, y1), (x2, y2) = S[a], S[c]
        s = -1 if up else 1
        p0 = (x1 + (r * 0.7 if x2 > x1 else -r * 0.7), y1 + s * r * 0.7)
        p1 = (x2 + (-r * 0.7 if x2 > x1 else r * 0.7), y2 + s * r * 0.7)
        cc = ((x1 + x2) / 2, y1 + s * 110)
        return bez(p0, cc, p1, lab, ((x1 + x2) / 2, y1 + s * 78))
    def loop(a, lab):
        x, y = S[a]
        return f'<path d="M{x-24},{y-r+6} C{x-60},{y-150} {x+60},{y-150} {x+24},{y-r+6}" stroke="{INK}" stroke-width="3" fill="none" marker-end="url(#ah)"/>' + label(x, y - 136, lab, 24, color=RED, weight='bold')
    b += edge('S0', 'S1', True, '1') + edge('S1', 'S0', False, '0') + edge('S1', 'S2', True, '1') + edge('S2', 'S1', False, '0')
    b += loop('S0', '0') + loop('S2', '1')
    b += arrow([(20, 220), (130 - r, 220)])
    for k, (x, y) in S.items():
        b += circ(x, y, r) + label(x, y, k, 26, weight='bold')
    sv('logicdesign-state-diagram', 740, 360, b)


# =====================================================================
# CIVIL
# =====================================================================
def simple_supports(xa, xb, y):
    b = poly([(xa, y), (xa - 22, y + 36), (xa + 22, y + 36)], '#fff') + line(xa - 34, y + 36, xa + 34, y + 36)
    b += circ(xb, y + 16, 15) + line(xb - 34, y + 32, xb + 34, y + 32)
    return b


def civil():
    # contour map of a hill
    b = ''
    cx, cy = 340, 210
    for i, (rx, ry, v) in enumerate(((270, 170, 100), (200, 125, 110), (130, 82, 120), (62, 40, 130))):
        b += f'<ellipse cx="{cx + i*10}" cy="{cy - i*4}" rx="{rx}" ry="{ry}" stroke="{INK}" stroke-width="3" fill="none"/>'
        lx = cx + i * 10 + rx
        b += rect(lx - 26, cy - i * 4 - 15, 52, 30, '#fff', 0) + label(lx, cy - i * 4, v, 20, color=BLUE, weight='bold')
    b += path(f'M{cx+30-9},{cy-12-9} l18,18 m0,-18 l-18,18', 'none', 3, RED)
    b += label(640, 404, 'heights in metres', 18, 'end')
    sv('civil-contours', 700, 420, b)

    # steel sections A I-beam, B channel, C angle
    b = ''
    b += path('M50,60 H190 V88 H134 V252 H190 V280 H50 V252 H106 V88 H50 Z', '#ddd')
    b += path('M280,60 H400 V88 H312 V252 H400 V280 H280 Z', '#ddd')
    b += path('M500,60 H530 V250 H660 V280 H500 Z', '#ddd')
    for x, t in ((120, 'A'), (340, 'B'), (580, 'C')):
        b += label(x, 320, t, 30, weight='bold')
    sv('civil-steel-sections', 710, 350, b)

    # road grade
    b = poly([(80, 300), (620, 300), (620, 150)], PALE_RED, 3)
    b += label(350, 330, '60 m (horizontal)', 22) + label(636, 225, '3 m', 24, 'start', weight='bold')
    b += rect(598, 278, 22, 22, 'none', 2)
    b += path('M80,300 L620,150', 'none', 6) + label(320, 200, 'road', 22, color=INK)
    sv('civil-road-grade', 720, 360, b)

    # simply supported beam, 30 kN at 2 m on a 6 m span
    xa, xb, y = 100, 640, 160
    sc = (xb - xa) / 6
    b = rect(xa - 10, y - 14, xb - xa + 20, 28, '#fff') + simple_supports(xa, xb, y + 14)
    xp = xa + 2 * sc
    b += carrow([(xp, 40), (xp, y - 16)], RED, 5) + label(xp + 14, 60, '30 kN', 24, 'start', RED, 'bold')
    b += label(xa, y + 82, 'A', 26, weight='bold') + label(xb, y + 82, 'B', 26, weight='bold')
    b += dim_h(xa, xp, 290, '2 m', 22) + dim_h(xp, xb, 290, '4 m', 22)
    sv('civil-beam-point-load', 740, 330, b)

    # cantilever with tip load
    b = rect(60, 60, 40, 220, '#ccc', 3)
    for k in range(6):
        b += line(60, 80 + k * 36, 40, 100 + k * 36, 2)
    b += rect(100, 150, 460, 30, '#fff')
    b += carrow([(560, 50), (560, 148)], RED, 5) + label(574, 72, '10 kN', 24, 'start', RED, 'bold')
    b += dim_h(100, 560, 240, '3 m', 22)
    sv('civil-cantilever-tip-load', 700, 300, b)

    # UDL beam 8 m, 5 kN/m
    xa, xb, y = 100, 620, 170
    b = rect(xa - 10, y - 14, xb - xa + 20, 28, '#fff') + simple_supports(xa, xb, y + 14)
    b += line(xa, 90, xb, 90, 3, RED)
    for k in range(11):
        xx = xa + k * (xb - xa) / 10
        b += carrow([(xx, 90), (xx, y - 16)], RED, 3)
    b += label((xa + xb) / 2, 62, '5 kN/m', 24, color=RED, weight='bold')
    b += dim_h(xa, xb, 290, '8 m', 22)
    sv('civil-beam-udl', 720, 330, b)

    # zero-force member joint
    J = (350, 260)
    b = line(60, 260, J[0], 260, 10) + line(J[0], 260, 640, 260, 10) + line(J[0], 260, J[0], 60, 10)
    b += circ(J[0], J[1], 14, '#fff', 4)
    b += label(200, 300, 'A', 28, weight='bold') + label(500, 300, 'B', 28, weight='bold') + label(380, 150, 'C', 28, 'start', weight='bold')
    b += label(350, 340, 'no load at this joint', 20)
    sv('civil-truss-joint', 700, 370, b)

    # levelling: BS on A (RL 100.00 m), FS on B
    b = path('M30,330 L250,320 L470,350 L700,365', 'none', 3)
    b += rect(80, 90, 34, 238, '#fff') + rect(600, 90, 34, 272, '#fff')
    for yy in range(100, 330, 20):
        b += line(80, yy, 92, yy, 2)
    for yy in range(100, 362, 20):
        b += line(600, yy, 612, yy, 2)
    # instrument
    b += poly([(340, 230), (300, 330), (340, 230), (380, 335), (340, 230), (345, 338)], close=False, sw=3)
    b += rect(305, 196, 70, 30, '#fff', 3, INK, 6) + rect(320, 226, 40, 10, INK, 0)
    b += line(114, 211, 305, 211, 2.5, BLUE, '8 6') + line(375, 211, 600, 211, 2.5, BLUE, '8 6')
    b += label(97, 60, 'A', 26, weight='bold') + label(617, 60, 'B', 26, weight='bold')
    b += label(130, 250, 'BS = 1.50 m', 22, 'start', BLUE, 'bold') + label(590, 250, 'FS = 2.30 m', 22, 'end', BLUE, 'bold')
    b += label(130, 290, 'RL = 100.00 m', 20, 'start')
    sv('civil-levelling', 720, 400, b)


mp(); cars(); fluids(); power(); materials(); micro(); logic(); civil()
done('geneng')
