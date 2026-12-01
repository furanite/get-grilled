import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from diagram_kit import *  # noqa

# Picture questions for: science, space, body, geography, sports, animals.

PALE_RED = '#f6d3cf'
PALE_BLUE = '#dbe7f5'
YEL = '#fde9a8'
GREY = '#d9d9d9'
DARK = '#555'

AH2 = f'<defs><marker id="ah2" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M10,0 L0,5 L10,10 Z" fill="{INK}"/></marker></defs>'
AHR = f'<defs><marker id="ahr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="{RED}"/></marker></defs>'
AHB = f'<defs><marker id="ahb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="{BLUE}"/></marker></defs>'


def pic(name, w, h, body):
    svg(name, w, h, AH2 + AHR + AHB + body)


def rect(x, y, w, h, fill='#fff', sw=3, stroke=INK, rx=0, extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def circ(cx, cy, r, fill='#fff', sw=3, stroke=INK, extra=''):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def ell(cx, cy, rx, ry, fill='#fff', sw=3, stroke=INK, rot=0):
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" transform="rotate({rot} {cx:.1f} {cy:.1f})"/>'


def poly(pts, fill='none', sw=3, stroke=INK, close=True, dash=''):
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + (' Z' if close else '')
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round"{da}/>'


def path(d, fill='none', sw=3, stroke=INK, extra=''):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def tag(x, y, t, size=22, color=RED):
    return circ(x, y, size * 0.75, '#fff', 2.5, color) + label(x, y + 1, t, size, color=color, weight='bold')


def lead(x, y, px, py, t, size=22, color=RED):
    """Tag at (x,y) with a leader line to the point (px,py)."""
    d = math.hypot(px - x, py - y) or 1
    r = size * 0.75
    sx, sy = x + (px - x) / d * r, y + (py - y) / d * r
    return line(sx, sy, px, py, 2, color) + circ(px, py, 3.5, color, 0) + tag(x, y, t, size, color)


def dim_h(x1, x2, y, t='', size=22, above=True, color=INK):
    b = f'<path d="M{x1},{y} H{x2}" stroke="{color}" stroke-width="2.5" marker-end="url(#ah)" marker-start="url(#ah2)"/>'
    return b + (label((x1 + x2) / 2, y + (-18 if above else 18), t, size, weight='bold', color=RED) if t else '')


def dim_v(x, y1, y2, t='', size=22, right=True):
    b = f'<path d="M{x},{y1} V{y2}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)" marker-start="url(#ah2)"/>'
    return b + (label(x + (16 if right else -16), (y1 + y2) / 2, t, size, 'start' if right else 'end', weight='bold', color=RED) if t else '')


def arc_pts(cx, cy, r, a1, a2, n=40):
    return [(cx + r * math.cos(math.radians(a1 + (a2 - a1) * i / n)), cy - r * math.sin(math.radians(a1 + (a2 - a1) * i / n))) for i in range(n + 1)]


# =====================================================================
# SCIENCE
# =====================================================================

def science():
    # pH scale
    b = ''
    x0, cw, y = 30, 44, 110
    for i in range(15):
        t = i / 14
        if t < 0.5:
            k = t / 0.5
            col = (int(192 + (255 - 192) * k), int(57 + (255 - 57) * k), int(43 + (255 - 43) * k))
        else:
            k = (t - 0.5) / 0.5
            col = (int(255 + (44 - 255) * k), int(255 + (93 - 255) * k), int(255 + (158 - 255) * k))
        b += rect(x0 + i * cw, y, cw, 60, 'rgb(%d,%d,%d)' % col, 2)
        b += label(x0 + i * cw + cw / 2, y + 85, i, 20, weight='bold')
    b += label(360, 232, 'pH', 22, weight='bold')
    for ph, t in ((2, 'A'), (7, 'B'), (12, 'C')):
        x = x0 + ph * cw + cw / 2
        b += arrow([(x, 50), (x, 104)]) + label(x, 30, t, 24, weight='bold', color=RED)
    pic('science-ph-scale', 720, 255, b)

    # Wave parts
    b = ''
    cy, A, lam, xs = 190, 90, 280, 70
    pts = [(xs + i, cy - A * math.sin(2 * math.pi * i / lam)) for i in range(0, 2 * lam + 1, 4)]
    b += line(40, cy, 670, cy, 2, '#888', '8 6')
    b += curve(pts, BLUE, 4)
    c1, c2 = xs + lam / 4, xs + lam / 4 + lam
    b += line(c1, cy - A, c1, cy - A - 50, 2, '#888', '4 4') + line(c2, cy - A, c2, cy - A - 50, 2, '#888', '4 4')
    b += dim_h(c1, c2, cy - A - 40, 'A')
    tr = xs + 3 * lam / 4
    b += dim_v(tr + 26, cy, cy + A, 'B')
    b += line(tr, cy + A, tr + 40, cy + A, 2, '#888', '4 4')
    pic('science-wave-parts', 700, 330, b)

    # Wave speed with distance scale
    b = ''
    x0, sc, cy, A = 60, 80, 150, 80
    pts = [(x0 + i, cy - A * math.sin(2 * math.pi * (i / sc) / 4)) for i in range(0, 8 * sc + 1, 4)]
    b += line(x0, cy, x0 + 8 * sc, cy, 2, '#888', '8 6') + curve(pts, BLUE, 4)
    ya = 290
    b += f'<path d="M{x0},{ya} H{x0 + 8 * sc + 14}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
    for m in range(9):
        b += line(x0 + m * sc, ya - 8, x0 + m * sc, ya + 8, 2.5) + label(x0 + m * sc, ya + 26, m, 20)
    b += label(x0 + 4 * sc, ya + 56, 'distance (m)', 20)
    for m in range(9):
        b += line(x0 + m * sc, cy + A + 12, x0 + m * sc, ya - 10, 1, '#bbb', '3 5')
    pic('science-wave-speed', 720, 370, b)

    # Atoms: electron shells
    def atom(name, shells):
        cx = cy = 200
        bb = circ(cx, cy, 26, PALE_RED, 3)
        radii = [70, 120, 170][:len(shells)]
        for r, n in zip(radii, shells):
            bb += circ(cx, cy, r, 'none', 2.5)
            for k in range(n):
                a = math.radians(90 + 360 * k / n)
                bb += circ(cx + r * math.cos(a), cy - r * math.sin(a), 9, BLUE, 0)
        pic(name, 400, 400, bb)
    atom('science-atom-carbon', [2, 4])
    atom('science-atom-sodium', [2, 8, 1])

    # Periodic table blocks
    b = ''
    x0, y0, cw, ch = 36, 40, 36, 32
    fills = {'s': PALE_RED, 'd': PALE_BLUE, 'p': YEL, 'n': '#fff', 'f': GREY}

    def blk(c):
        return 's' if c <= 2 else 'd' if c <= 12 else 'p' if c <= 17 else 'n'
    for r in range(1, 8):
        for c in range(1, 19):
            if r == 1 and c not in (1, 18):
                continue
            if r in (2, 3) and 3 <= c <= 12:
                continue
            k = blk(c)
            b += rect(x0 + (c - 1) * cw, y0 + (r - 1) * ch, cw, ch, fills[k], 1.5)
    for r in range(2):
        for c in range(14):
            b += rect(x0 + (c + 2) * cw, 300 + r * ch, cw, ch, fills['f'], 1.5)
    b += label(x0 + cw, y0 + 4.5 * ch, 'A', 30, weight='bold', color=RED)
    b += label(x0 + 7 * cw, y0 + 5 * ch, 'B', 30, weight='bold', color=RED)
    b += label(x0 + 14.5 * cw, y0 + 4.5 * ch, 'C', 30, weight='bold', color=RED)
    b += label(x0 + 9 * cw, 300 + ch, 'D', 30, weight='bold', color=RED)
    b += label(x0 + 17.5 * cw, y0 + 7 * ch + 26, 'E', 30, weight='bold', color=RED)
    b += line(x0 + 17.5 * cw, y0 + 7 * ch + 10, x0 + 17.5 * cw, y0 + 7 * ch, 2, RED)
    pic('science-periodic-blocks', 720, 380, b)

    # Heating curve of water
    b = f'<path d="M80,350 H690" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/><path d="M80,350 V30" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
    b += label(680, 374, 'time', 20, 'end') + label(50, 190, 'temperature', 20).replace('<text', '<text transform="rotate(-90 50 190)"')
    P = [(80, 330), (160, 260), (280, 260), (380, 120), (590, 120), (670, 50)]
    b += curve(P, RED, 4)
    for (xa, ya), (xb, yb), t in zip(P, P[1:], 'ABCDE'):
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        off = -28 if ya == yb else 0
        dx = -26 if ya != yb else 0
        if t == 'A':
            mx, my = mx + 40, my + 16
        b += label(mx + dx, my + off, t, 24, weight='bold', color=BLUE)
    pic('science-heating-curve', 720, 390, b)

    # Reflection: angle with the mirror given
    b = ''
    mx, my = 300, 300
    b += f'<path d="M80,{my} H520" stroke="{INK}" stroke-width="5"/>'
    for x in range(90, 521, 22):
        b += line(x, my + 3, x - 14, my + 20, 2)
    b += line(mx, my, mx, 60, 2.5, INK, '8 6')
    th = math.radians(35)  # angle from the normal
    L = 230
    P0 = (mx - L * math.sin(th), my - L * math.cos(th))
    P1 = (mx + L * math.sin(th), my - L * math.cos(th))
    b += arrow([P0, (mx - L * math.sin(th) / 2, my - L * math.cos(th) / 2)], RED) + line(P0[0], P0[1], mx, my, 3.5, RED)
    b += line(mx, my, P1[0], P1[1], 3.5, RED) + arrow([(mx, my), (mx + L * math.sin(th) * 0.6, my - L * math.cos(th) * 0.6)], RED)
    # 55 deg between incident ray and mirror (left side)
    a_ray = 180 - 55
    b += curve(arc_pts(mx, my, 70, 180, a_ray), BLUE, 2.5) + label(mx - 110, my - 30, '55°', 22, weight='bold', color=BLUE)
    b += curve(arc_pts(mx, my, 80, 90, 90 - 35), BLUE, 2.5) + label(mx + 34, my - 112, '?', 26, weight='bold', color=BLUE)
    b += label(mx, 42, 'normal', 18)
    b += label(450, my + 40, 'mirror', 18)
    pic('science-reflection', 600, 360, b)

    # Prism dispersion
    b = ''
    A_, B_, C_ = (300, 60), (150, 320), (450, 320)
    b += poly([A_, B_, C_], PALE_BLUE)
    entry = (225 + 0, 190)
    b += line(40, 250, entry[0], entry[1], 4) + label(60, 280, 'white light', 20, 'start')
    ex_top, ex_bot = (365, 180), (385, 215)
    b += poly([entry, ex_top, ex_bot], '#eef3fa', 1.5, '#888')
    b += line(ex_top[0], ex_top[1], 660, 215, 3) + line(ex_bot[0], ex_bot[1], 640, 340, 3)
    for k in (0.25, 0.5, 0.75):
        sx, sy = ex_top[0] + (ex_bot[0] - ex_top[0]) * k, ex_top[1] + (ex_bot[1] - ex_top[1]) * k
        ex, ey = 660 + (640 - 660) * k, 215 + (340 - 215) * k
        b += line(sx, sy, ex, ey, 1.5, '#888')
    b += label(685, 215, 'A', 24, weight='bold', color=RED) + label(665, 350, 'B', 24, weight='bold', color=RED)
    pic('science-prism', 720, 380, b)

    # Half-life decay graph
    b = ''
    gx, gy, gw, gh = 90, 30, 560, 320
    for m in range(0, 81, 10):
        y = gy + gh - gh * m / 80
        b += line(gx, y, gx + gw, y, 1, '#ccc') + label(gx - 12, y, m, 18, 'end')
    for d in range(0, 25, 6):
        x = gx + gw * d / 24
        b += line(x, gy, x, gy + gh, 1, '#ccc') + label(x, gy + gh + 22, d, 18)
    b += axes(gx, gy, gw, gh, '', '')
    b += label(gx + gw / 2, gy + gh + 52, 'time (days)', 20) + label(26, gy + gh / 2, 'mass (g)', 20, color=INK).replace('<text', f'<text transform="rotate(-90 26 {gy + gh / 2})"')
    pts = [(gx + gw * t / 24, gy + gh - gh * (80 * 0.5 ** (t / 6)) / 80) for t in [i * 0.2 for i in range(121)]]
    b += curve(pts, RED, 4)
    pic('science-half-life', 700, 420, b)


# =====================================================================
# SPACE
# =====================================================================

def space():
    # Solar system order
    b = circ(-40, 130, 120, YEL, 3)
    planets = [(130, 8), (172, 13), (220, 14), (264, 10), (338, 36), (458, 29), (568, 20), (660, 19)]
    for i, (x, r) in enumerate(planets):
        if i == 5:
            b += ell(x, 130, r * 1.85, r * 0.5, 'none', 3, INK, -12)
            b += circ(x, 130, r, '#fff', 3)
            b += path(f'M{x - r * 1.85 * math.cos(math.radians(12)):.1f},{130 + r * 1.85 * math.sin(math.radians(12)):.1f} A{r * 1.85:.1f},{r * 0.5:.1f} -12 0 0 {x + r * 1.85 * math.cos(math.radians(12)):.1f},{130 - r * 1.85 * math.sin(math.radians(12)):.1f}', 'none', 3)
        else:
            b += circ(x, 130, r, '#fff', 3)
        b += label(x, 215, 'ABCDEFGH'[i], 24, weight='bold', color=RED)
    b += label(40, 130, 'Sun', 20, weight='bold')
    pic('space-solar-order', 720, 250, b)

    # Moon phases (Northern Hemisphere view)
    b = ''
    r, cy = 50, 105

    def moon(cx, k):
        """k: 0 new, 1 full; lit on the right while waxing."""
        s = circ(cx, cy, r, DARK, 3)
        if k <= 0:
            return s
        if k >= 1:
            return circ(cx, cy, r, '#fff', 3)
        rx = abs(1 - 2 * k) * r
        sweep = 0 if k < 0.5 else 1
        s += path(f'M{cx},{cy - r} A{r},{r} 0 0 1 {cx},{cy + r} A{max(rx, 0.01):.1f},{r} 0 0 {sweep} {cx},{cy - r} Z', '#fff', 0)
        return s + circ(cx, cy, r, 'none', 3)
    for i, k in enumerate([0, 0.22, 0.5, 0.78, 1]):
        cx = 80 + i * 140
        b += moon(cx, k) + label(cx, 195, 'ABCDE'[i], 24, weight='bold', color=RED)
    pic('space-moon-phases', 720, 225, b)

    # Lunar eclipse
    b = ''
    S, Rs = (90, 150), 70
    E, Re = (420, 150), 34
    M, Rm = (630, 150), 15
    # Earth's umbra cone
    d = E[0] - S[0]
    apex = E[0] + Re * d / (Rs - Re)
    b += poly([(E[0], E[1] - Re), (apex, E[1]), (E[0], E[1] + Re)], '#9a9a9a', 0)
    b += line(S[0], S[1] - Rs, apex, E[1], 1.5, '#666', '6 5') + line(S[0], S[1] + Rs, apex, E[1], 1.5, '#666', '6 5')
    b += circ(*S, Rs, YEL) + circ(*E, Re, PALE_BLUE) + circ(*M, Rm, DARK)
    b += label(S[0], S[1], 'Sun', 22, weight='bold') + label(E[0], E[1] + Re + 30, 'Earth', 22, weight='bold') + label(M[0], M[1] + 46, 'Moon', 22, weight='bold')
    pic('space-eclipse-lunar', 720, 300, b)

    # Solar eclipse: umbra and penumbra
    b = ''
    b += poly([(400, 140), (400, 200), (612, 268), (612, 72)], '#cfcfcf', 0)
    b += poly([(400, 140), (400, 200), (614, 180), (614, 160)], '#4a4a4a', 0)
    b += circ(90, 170, 70, YEL)
    b += circ(930, 170, 320, PALE_BLUE, 0)
    b += f'<clipPath id="earthclip"><circle cx="930" cy="170" r="320"/></clipPath>'
    b += f'<g clip-path="url(#earthclip)">' + poly([(612, 72), (680, 50), (680, 290), (612, 268)], 'rgba(0,0,0,0.12)', 0) + poly([(612, 160), (680, 158), (680, 182), (612, 180)], 'rgba(0,0,0,0.5)', 0) + '</g>'
    b += circ(930, 170, 320, 'none', 3)
    b += circ(400, 170, 30, DARK)
    b += label(90, 170, 'Sun', 22, weight='bold') + label(400, 230, 'Moon', 22, weight='bold') + label(712, 330, 'Earth', 22, 'end', weight='bold')
    b += lead(540, 60, 600, 170, 'A') + lead(520, 300, 600, 245, 'B')
    pic('space-eclipse-shadows', 720, 350, b)

    # Seasons
    b = ell(360, 185, 270, 70, 'none', 2, '#888')
    b = b.replace('<ellipse', '<ellipse stroke-dasharray="8 6"')
    b += circ(360, 185, 48, YEL) + label(360, 185, 'Sun', 20, weight='bold')
    tilt = math.radians(23.5)
    for cx, t, night_left in ((90, 'A', True), (630, 'B', False)):
        cy, R = 185, 42
        # night half (away from the Sun)
        if night_left:
            b += path(f'M{cx},{cy - R} A{R},{R} 0 0 0 {cx},{cy + R} Z', DARK, 0)
        else:
            b += path(f'M{cx},{cy - R} A{R},{R} 0 0 1 {cx},{cy + R} Z', DARK, 0)
        b += circ(cx, cy, R, 'none', 3)
        ux, uy = math.sin(tilt), -math.cos(tilt)  # axis leaning right (towards +x)
        b += line(cx - ux * (R + 22), cy - uy * (R + 22), cx + ux * (R + 22), cy + uy * (R + 22), 3, RED)
        b += label(cx + ux * (R + 38), cy + uy * (R + 38), 'N', 20, weight='bold', color=RED)
        ex, ey = math.cos(tilt), math.sin(tilt)
        b += line(cx - ex * R, cy - ey * R, cx + ex * R, cy + ey * R, 2, BLUE, '5 4')
        b += label(cx, cy + R + 50, t, 26, weight='bold', color=RED)
    pic('space-seasons', 720, 300, b)

    # Hertzsprung-Russell diagram
    b = ''
    gx, gy, gw, gh = 100, 30, 560, 330
    b += f'<path d="M{gx},{gy + gh} H{gx + gw}" stroke="{INK}" stroke-width="2.5"/><path d="M{gx},{gy + gh} V{gy - 10}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
    b += label(gx + gw / 2, gy + gh + 28, 'temperature', 20) + label(gx + 10, gy + gh + 28, 'hot', 20, 'start', BLUE, 'bold') + label(gx + gw - 10, gy + gh + 28, 'cool', 20, 'end', RED, 'bold')
    b += label(44, gy + gh / 2, 'brightness', 20).replace('<text', f'<text transform="rotate(-90 44 {gy + gh / 2})"')
    b += label(gx - 12, gy + 10, 'bright', 18, 'end') + label(gx - 12, gy + gh - 12, 'dim', 18, 'end')
    # main sequence band
    b += f'<path d="M{gx + 40},{gy + 40} C{gx + 200},{gy + 120} {gx + 330},{gy + 200} {gx + 520},{gy + 300}" stroke="#bbb" stroke-width="44" fill="none" stroke-linecap="round"/>'
    b += ell(gx + 420, gy + 120, 80, 40, '#e8b8b2', 0)
    b += ell(gx + 300, gy + 30, 200, 18, '#e8d9a8', 0)
    b += ell(gx + 120, gy + 285, 70, 26, '#b8c8e0', 0)
    b += label(gx + 255, gy + 178, 'A', 26, weight='bold', color=INK)
    b += label(gx + 420, gy + 120, 'B', 26, weight='bold', color=INK)
    b += label(gx + 120, gy + 285, 'C', 26, weight='bold', color=INK)
    b += label(gx + 300, gy + 30, 'D', 26, weight='bold', color=INK)
    pic('space-hr-diagram', 700, 400, b)

    # Transit light curve
    b = ''
    gx, gy, gw, gh = 110, 40, 560, 260
    for d in range(0, 11):
        x = gx + gw * d / 10
        b += line(x, gy, x, gy + gh, 1, '#ddd') + label(x, gy + gh + 22, d, 18)
    yhi, ylo = gy + 60, gy + 200
    b += line(gx, yhi, gx + gw, yhi, 1, '#ccc', '4 4') + line(gx, ylo, gx + gw, ylo, 1, '#ccc', '4 4')
    b += label(gx - 12, yhi, '100%', 18, 'end') + label(gx - 12, ylo, '99%', 18, 'end')
    b += axes(gx, gy, gw, gh, '', '')
    b += label(gx + gw / 2, gy + gh + 50, 'time (days)', 20) + label(gx - 12, gy - 18, 'star brightness', 18, 'start')
    pts = []
    for i in range(0, 1001):
        t = 10 * i / 1000
        f = yhi
        for c in (2, 5, 8):
            dt = abs(t - c)
            if dt < 0.25:
                f = ylo
            elif dt < 0.4:
                f = ylo + (yhi - ylo) * (dt - 0.25) / 0.15
        pts.append((gx + gw * t / 10, f))
    b += curve(pts, RED, 3.5)
    pic('space-transit', 700, 360, b)


# =====================================================================
# BODY
# =====================================================================

def body():
    # Heart (front view): four chambers
    b = ''
    outer = 'M150,120 C120,120 95,150 100,200 C105,280 190,360 280,420 C370,360 440,280 440,200 C440,150 420,120 390,120 Z'
    b += path(outer, PALE_RED, 3)
    # vessels
    b += path('M300,120 C300,40 400,30 420,90', 'none', 18, INK) + path('M300,120 C300,40 400,30 420,90', 'none', 12, PALE_RED)
    b += rect(150, 40, 34, 82, PALE_BLUE, 3)
    b += rect(150, 300, 0, 0)
    # chambers
    b += ell(190, 175, 65, 42, '#fff')
    b += ell(355, 175, 58, 40, '#fff')
    b += path('M140,235 L250,235 L262,360 C215,330 160,290 140,235 Z', '#fff')
    b += path('M300,240 L385,240 C380,285 345,330 300,360 Z', '#fff')
    b += line(270, 130, 275, 405, 3)
    b += label(190, 175, 'A', 26, weight='bold', color=RED)
    b += label(205, 280, 'B', 26, weight='bold', color=RED)
    b += label(355, 175, 'C', 26, weight='bold', color=RED)
    b += label(330, 280, 'D', 26, weight='bold', color=RED)
    pic('body-heart', 540, 440, b)

    # Eye cross-section
    b = ''
    cx, cy, R = 380, 210, 150
    b += circ(cx, cy, R, '#fff', 3)
    # retina along the back
    b += curve(arc_pts(cx, cy, R - 9, -65, 65), RED, 6)
    # optic nerve
    b += path(f'M{cx + R - 6},{cy - 18} L640,{cy - 22} L640,{cy + 22} L{cx + R - 6},{cy + 18}', '#f1e3c8', 3)
    # cornea bulge
    ca = 38
    p1 = (cx - R * math.cos(math.radians(ca)), cy - R * math.sin(math.radians(ca)))
    p2 = (p1[0], cy + R * math.sin(math.radians(ca)))
    b += path(f'M{p1[0]:.1f},{p1[1]:.1f} A120,120 0 0 0 {p2[0]:.1f},{p2[1]:.1f}', PALE_BLUE, 3)
    # iris and lens
    ix = p1[0] + 22
    b += line(ix, p1[1] + 6, ix, cy - 32, 9, BLUE) + line(ix, cy + 32, ix, p2[1] - 6, 9, BLUE)
    b += ell(ix + 26, cy, 18, 58, '#fde9a8')
    # labels
    b += lead(160, 90, p1[0] - 22, cy - 50, 'A')
    b += lead(250, 40, ix, p1[1] + 20, 'B')
    b += lead(300, 400, ix + 30, cy + 40, 'C')
    b += lead(560, 60, cx + R * math.cos(math.radians(40)) - 9, cy - (R - 9) * math.sin(math.radians(40)), 'D')
    b += lead(620, 130, 610, cy - 22, 'E')
    pic('body-eye', 680, 430, b)

    # Ear (no face, just the ear structures)
    b = ''
    b += path('M120,60 C40,60 30,140 70,170 C90,185 80,210 60,230 C40,260 70,320 130,300', 'none', 4)
    b += path('M120,60 C160,60 170,110 150,150', 'none', 4)
    b += path('M100,170 L300,160 M100,206 L300,214', 'none', 3)
    b += ell(305, 187, 7, 32, PALE_RED, 3)
    # ossicles
    b += path('M318,170 C338,160 348,180 336,190 L330,210', 'none', 6, BLUE)
    b += path('M336,190 C352,196 360,186 372,190', 'none', 6, BLUE)
    b += path('M372,182 L392,182 L392,198 L372,198', 'none', 5, BLUE)
    # semicircular canals
    for (ex, ey, rx, ry, rot) in ((420, 110, 30, 22, 0), (450, 100, 18, 34, 20), (470, 125, 30, 16, -30)):
        b += ell(ex, ey, rx, ry, 'none', 5, INK, rot)
    # cochlea spiral
    sp = []
    for i in range(0, 361):
        a = math.radians(i * 2.4)
        r = 40 - i * 0.1
        sp.append((470 + r * math.cos(a), 210 + r * math.sin(a)))
    b += path('M400,190 C410,150 430,140 440,150', 'none', 5) + path('M400,190 C410,210 425,210 430,210', 'none', 5)
    b += curve(sp, INK, 5)
    # nerve
    b += path('M505,200 C560,180 600,190 660,160', 'none', 5)
    b += lead(250, 280, 305, 215, 'A')
    b += lead(380, 280, 360, 192, 'B')
    b += lead(580, 270, 488, 238, 'C')
    b += lead(580, 50, 480, 92, 'D')
    pic('body-ear', 700, 320, b)

    # Neuron
    b = ''
    cx, cy = 140, 160
    import random
    rnd = random.Random(3)
    for k in range(7):
        a = math.radians(100 + k * 30)
        x1, y1 = cx + 46 * math.cos(a), cy - 46 * math.sin(a)
        x2, y2 = cx + 95 * math.cos(a), cy - 95 * math.sin(a)
        b += line(x1, y1, x2, y2, 4)
        for s in (-25, 25):
            a2 = a + math.radians(s)
            b += line(x2, y2, x2 + 26 * math.cos(a2), y2 - 26 * math.sin(a2), 3)
    b += circ(cx, cy, 48, PALE_RED, 3) + circ(cx, cy, 16, BLUE, 0)
    b += line(cx + 48, cy, 610, cy, 4)
    for x in range(260, 580, 64):
        b += rect(x, cy - 15, 54, 30, YEL, 3, INK, 14)
    for k in (-50, -20, 15, 45):
        a = math.radians(k)
        x2, y2 = 610 + 70 * math.cos(a), cy - 70 * math.sin(a)
        b += line(610, cy, x2, y2, 3) + circ(x2, y2, 7, INK, 0)
    b += lead(70, 290, cx - 60, cy + 60, 'A')
    b += lead(215, 290, cx + 8, cy + 10, 'B')
    b += lead(230, 60, 222, cy, 'C')
    b += lead(420, 280, 420, cy + 15, 'D')
    b += lead(660, 290, 650, cy + 35, 'E')
    pic('body-neuron', 720, 330, b)

    # Digestive tract organs (schematic, no body outline)
    b = ''
    # large intestine frame
    b += path('M160,410 L160,200 L470,200 L470,400 C470,420 440,425 400,420', 'none', 26, INK)
    b += path('M160,410 L160,200 L470,200 L470,400 C470,420 440,425 400,420', 'none', 20, '#efe2cf')
    # small intestine coils
    sm = 'M210,240 '
    for i, y in enumerate(range(250, 380, 26)):
        sm += f'L420,{y} ' if i % 2 == 0 else f'L210,{y} '
    b += path(sm, 'none', 14, INK) + path(sm, 'none', 9, PALE_RED)
    # liver
    b += path('M90,120 C110,70 260,60 320,90 C300,140 220,170 120,170 C95,165 85,145 90,120 Z', '#c99a8f', 3)
    # oesophagus and stomach
    b += path('M330,10 L330,100', 'none', 20, INK) + path('M330,10 L330,100', 'none', 14, '#efe2cf')
    b += path('M322,96 C320,130 330,170 390,175 C450,180 480,130 455,90 C440,65 400,70 395,95 C390,115 345,110 340,95 Z', PALE_BLUE, 3)
    b += lead(60, 70, 140, 120, 'A')
    b += lead(520, 60, 440, 120, 'B')
    b += lead(530, 270, 472, 280, 'C')
    b += lead(300, 440, 300, 380, 'D')
    b += lead(410, 30, 336, 40, 'E')
    pic('body-digestive', 580, 470, b)

    # Plant cell
    b = ''
    b += rect(70, 50, 460, 300, '#fff', 8, INK, 26)
    b += rect(84, 64, 432, 272, '#fff', 2, INK, 18)
    b += rect(170, 100, 230, 190, PALE_BLUE, 2.5, BLUE, 40)
    b += circ(460, 130, 34, PALE_RED, 3) + circ(466, 126, 11, INK, 0)
    for (x, y, rot) in ((120, 110, 20), (120, 280, -15), (450, 290, 10), (380, 315, 0), (450, 210, 80), (240, 80, 0)):
        b += ell(x, y, 26, 13, '#fff', 2.5, INK, rot)
        for d in (-10, 0, 10):
            rr = math.radians(rot)
            b += line(x + d * math.cos(rr) - 6 * math.sin(rr), y + d * math.sin(rr) + 6 * math.cos(rr), x + d * math.cos(rr) + 6 * math.sin(rr), y + d * math.sin(rr) - 6 * math.cos(rr), 2)
    b += lead(40, 400, 72, 330, 'A')
    b += lead(150, 400, 120, 290, 'B')
    b += lead(280, 400, 285, 250, 'C')
    b += lead(570, 120, 492, 128, 'D')
    pic('body-plant-cell', 600, 430, b)


# =====================================================================
# GEOGRAPHY
# =====================================================================

def geography():
    # Compass rose
    b = ''
    cx, cy = 230, 220
    for k in range(8):
        a = math.radians(90 - 45 * k)
        L = 150 if k % 2 == 0 else 95
        tip = (cx + L * math.cos(a), cy - L * math.sin(a))
        lft = (cx + 22 * math.cos(a + math.pi / 2), cy - 22 * math.sin(a + math.pi / 2))
        rgt = (cx + 22 * math.cos(a - math.pi / 2), cy - 22 * math.sin(a - math.pi / 2))
        b += poly([lft, tip, (cx, cy)], INK if k % 2 == 0 else '#fff', 2.5)
        b += poly([rgt, tip, (cx, cy)], '#fff' if k % 2 == 0 else INK, 2.5)
    b += circ(cx, cy, 8, '#fff', 2.5)
    b += label(cx, cy - 178, 'N', 30, weight='bold')
    b += label(cx + 178, cy, 'A', 28, weight='bold', color=RED)
    b += label(cx - 95 * math.cos(math.radians(45)) - 26, cy + 95 * math.sin(math.radians(45)) + 26, 'B', 28, weight='bold', color=RED)
    pic('geography-compass', 460, 420, b)

    # Layers of the Earth
    b = ''
    cx, cy = 230, 220
    b += circ(cx, cy, 190, '#c9b8a6', 3)  # crust edge
    b += circ(cx, cy, 178, PALE_RED, 2)
    b += circ(cx, cy, 105, YEL, 2)
    b += circ(cx, cy, 52, '#e59a8e', 2)
    # cut-away wedge to show it as a cross-section look
    b += lead(500, 40, cx + 184 * math.cos(math.radians(40)), cy - 184 * math.sin(math.radians(40)), 'A')
    b += lead(520, 150, cx + 140 * math.cos(math.radians(15)), cy - 140 * math.sin(math.radians(15)), 'B')
    b += lead(520, 280, cx + 78 * math.cos(math.radians(-25)), cy - 78 * math.sin(math.radians(-25)), 'C')
    b += lead(470, 390, cx + 20, cy + 20, 'D')
    pic('geography-earth-layers', 580, 430, b)

    # Globe: equator and prime meridian
    b = ''
    cx, cy, R = 300, 210, 180
    b += circ(cx, cy, R, PALE_BLUE, 3)
    for lat in (-60, -30, 30, 60):
        y = cy - R * math.sin(math.radians(lat))
        hw = R * math.cos(math.radians(lat))
        b += path(f'M{cx - hw:.1f},{y:.1f} Q{cx},{y + 18 * math.cos(math.radians(lat)):.1f} {cx + hw:.1f},{y:.1f}', 'none', 1.5, '#555')
    for lon in (-60, -30, 30, 60):
        rx = abs(R * math.sin(math.radians(lon)))
        sweep = 1 if lon > 0 else 0
        b += path(f'M{cx},{cy - R} A{rx:.1f},{R} 0 0 {sweep} {cx},{cy + R}', 'none', 1.5, '#555')
    b += path(f'M{cx - R},{cy} Q{cx},{cy + 36} {cx + R},{cy}', 'none', 4.5, RED)
    b += line(cx, cy - R, cx, cy + R, 4.5, BLUE)
    b += label(cx + R + 30, cy + 4, 'B', 28, weight='bold', color=RED)
    b += label(cx + 24, cy - R - 16, 'C', 28, weight='bold', color=BLUE)
    pic('geography-globe-lines', 600, 420, b)

    # Latitude/longitude grid with a point
    b = ''
    gx, gy, cw, ch = 110, 40, 120, 90
    lons = ['30°W', '0°', '30°E', '60°E', '90°E']
    lats = ['60°N', '30°N', '0°', '30°S']
    for i, t in enumerate(lons):
        x = gx + i * cw
        b += line(x, gy, x, gy + 3 * ch, 2, INK if t != '0°' else BLUE) + label(x, gy + 3 * ch + 24, t, 20)
    for j, t in enumerate(lats):
        y = gy + j * ch
        b += line(gx, y, gx + 4 * cw, y, 2, INK if t != '0°' else RED) + label(gx - 14, y, t, 20, 'end')
    b += circ(gx + 3 * cw, gy + 1 * ch, 9, RED, 0) + label(gx + 3 * cw + 24, gy + ch - 22, 'A', 26, weight='bold', color=RED)
    b += circ(gx + 0 * cw, gy + 3 * ch, 9, BLUE, 0) + label(gx + 22, gy + 3 * ch - 22, 'B', 26, weight='bold', color=BLUE)
    pic('geography-grid', 640, 360, b)

    # Time zones on a UTC offset line
    b = ''
    x0, sp, y = 40, 40, 110
    b += line(x0 - 10, y, x0 + 16 * sp + 10, y, 3)
    for k in range(-8, 9):
        x = x0 + (k + 8) * sp
        b += line(x, y - 10, x, y + 10, 2.5) + label(x, y + 32, ('+' if k > 0 else '') + str(k) if k else '0', 18)
    b += label(x0 + 8 * sp, y + 66, 'hours from UTC', 20)
    for k, t, col in ((3, 'A', RED), (-5, 'B', BLUE)):
        x = x0 + (k + 8) * sp
        b += circ(x, y, 9, col, 0) + label(x, y - 40, t, 26, weight='bold', color=col)
    pic('geography-time-zones', 720, 200, b)

    # Water cycle
    b = ''
    b += path('M0,330 L320,330 L320,420 L0,420 Z', PALE_BLUE, 0) + line(0, 330, 320, 330, 3, BLUE)
    b += path('M320,330 L430,330 L560,170 L640,250 L720,210 L720,420 L320,420 Z', '#efe2cf', 3)
    b += circ(70, 70, 40, YEL, 3)
    for k in range(8):
        a = math.radians(k * 45)
        b += line(70 + 50 * math.cos(a), 70 + 50 * math.sin(a), 70 + 64 * math.cos(a), 70 + 64 * math.sin(a), 3)
    cloud = 'M330,110 C320,80 360,60 385,80 C400,50 450,50 460,80 C490,70 520,95 505,115 C520,135 490,150 470,140 L350,140 C320,145 310,120 330,110 Z'
    b += path(cloud, '#fff', 3)
    # evaporation: wavy arrows up
    for x in (130, 200, 270):
        pts = [(x + 10 * math.sin(i / 3), 320 - i * 6) for i in range(30)]
        b += curve(pts, RED, 3) + arrow([pts[-2], (pts[-1][0], pts[-1][1] - 6)], RED)
    b += label(200, 120, 'A', 28, weight='bold', color=RED)
    b += label(415, 108, 'B', 28, weight='bold', color=RED)
    for x in range(470, 560, 22):
        b += line(x, 155, x - 12, 205, 2.5, BLUE)
    b += label(600, 120, 'C', 28, weight='bold', color=RED)
    b += arrow([(500, 260), (450, 320), (360, 335), (300, 345)], BLUE)
    b += label(460, 365, 'D', 28, weight='bold', color=RED)
    pic('geography-water-cycle', 720, 420, b)

    # Climate graph
    b = ''
    rain = [80, 70, 55, 40, 20, 5, 0, 5, 15, 50, 75, 90]
    temp = [10, 12, 15, 18, 23, 27, 30, 30, 27, 21, 15, 11]
    gx, gy, gw, gh = 90, 30, 540, 300
    for v in range(0, 101, 20):
        y = gy + gh - gh * v / 100
        b += line(gx, y, gx + gw, y, 1, '#ccc') + label(gx - 10, y, v, 18, 'end', BLUE)
    for v in range(0, 36, 5):
        y = gy + gh - gh * v / 35
        b += label(gx + gw + 10, y, v, 18, 'start', RED)
        b += line(gx + gw - 6, y, gx + gw, y, 2, RED)
    bw = gw / 12
    for i, r in enumerate(rain):
        h = gh * r / 100
        if h:
            b += rect(gx + i * bw + 7, gy + gh - h, bw - 14, h, '#9bb6db', 1.5, BLUE)
        b += label(gx + i * bw + bw / 2, gy + gh + 22, 'JFMAMJJASOND'[i], 18, weight='bold')
    pts = [(gx + i * bw + bw / 2, gy + gh - gh * t / 35) for i, t in enumerate(temp)]
    b += curve(pts, RED, 3.5) + ''.join(circ(x, y, 5, RED, 0) for x, y in pts)
    b += line(gx, gy, gx, gy + gh, 2.5) + line(gx + gw, gy, gx + gw, gy + gh, 2.5, RED) + line(gx, gy + gh, gx + gw, gy + gh, 2.5)
    b += label(30, gy + gh / 2, 'rainfall (mm)', 18, color=BLUE).replace('<text', f'<text transform="rotate(-90 30 {gy + gh / 2})"')
    b += label(690, gy + gh / 2, 'temperature (°C)', 18, color=RED).replace('<text', f'<text transform="rotate(90 690 {gy + gh / 2})"')
    pic('geography-climate-graph', 720, 370, b)


# =====================================================================
# SPORTS
# =====================================================================

def sports():
    # Football pitch, 105 m x 68 m
    s = 6.4
    x0, y0 = 34, 14
    W, H = 105 * s, 68 * s
    my = y0 + H / 2
    G = '#e3efdc'
    b = rect(x0, y0, W, H, G, 3)
    b += line(x0 + W / 2, y0, x0 + W / 2, y0 + H, 3)
    b += circ(x0 + W / 2, my, 9.15 * s, 'none', 3) + circ(x0 + W / 2, my, 3, INK, 0)
    for side in (0, 1):
        gl = x0 if side == 0 else x0 + W
        d = 1 if side == 0 else -1
        pa_w, pa_h = 16.5 * s, 40.32 * s
        ga_w, ga_h = 5.5 * s, 18.32 * s
        b += rect(min(gl, gl + d * pa_w), my - pa_h / 2, pa_w, pa_h, 'none', 3)
        b += rect(min(gl, gl + d * ga_w), my - ga_h / 2, ga_w, ga_h, 'none', 3)
        ps = gl + d * 11 * s
        b += circ(ps, my, 3.5, INK, 0)
        # penalty arc: the part of the 9.15 m circle outside the area
        dx = 16.5 - 11
        ang = math.degrees(math.acos(dx / 9.15))
        p1 = (ps + d * dx * s, my - 9.15 * s * math.sin(math.radians(ang)))
        p2 = (ps + d * dx * s, my + 9.15 * s * math.sin(math.radians(ang)))
        b += path(f'M{p1[0]:.1f},{p1[1]:.1f} A{9.15 * s:.1f},{9.15 * s:.1f} 0 0 {1 if side == 0 else 0} {p2[0]:.1f},{p2[1]:.1f}', 'none', 3)
        b += rect(min(gl, gl - d * 12), my - 3.66 * s, 12, 7.32 * s, '#fff', 3)
    for (cx, cy, a1) in ((x0, y0, 270), (x0 + W, y0, 180), (x0, y0 + H, 0), (x0 + W, y0 + H, 90)):
        b += curve(arc_pts(cx, cy, 14, a1, a1 + 90), INK, 3)
    b += label(x0 + 11 * s, my - 110, 'A', 26, weight='bold', color=RED)
    b += label(x0 + W - 2.75 * s, my + 34, 'B', 22, weight='bold', color=RED)
    b += lead(x0 + 11 * s + 2, my + 80, x0 + 11 * s, my, 'C')
    b += label(x0 + W / 2 + 34, my - 34, 'D', 26, weight='bold', color=RED)
    b += lead(x0 + 54, y0 + H - 50, x0 + 10, y0 + H - 10, 'E')
    pic('sports-football-pitch', 740, 465, b)

    # Basketball half court (FIBA), basket at the bottom
    s = 26
    x0, yb = 85, 400
    W = 15 * s
    b = rect(x0, yb - 14 * s, W, 14 * s, '#f3e6d4', 3)
    cx = x0 + W / 2
    by = yb - 1.575 * s
    kw = 4.9 * s
    b += rect(cx - kw / 2, yb - 5.8 * s, kw, 5.8 * s, PALE_BLUE, 3)
    b += line(cx - kw / 2, yb - 5.8 * s, cx + kw / 2, yb - 5.8 * s, 5, RED)
    b += path(f'M{cx - 1.8 * s},{yb - 5.8 * s} A{1.8 * s},{1.8 * s} 0 0 1 {cx + 1.8 * s},{yb - 5.8 * s}', 'none', 3)
    # three-point line
    xs = 6.6 * s
    yy = by - math.sqrt(6.75 ** 2 - 6.6 ** 2) * s
    b += path(f'M{cx - xs},{yb} L{cx - xs},{yy:.1f} A{6.75 * s},{6.75 * s} 0 0 1 {cx + xs},{yy:.1f} L{cx + xs},{yb}', 'none', 4, BLUE)
    b += line(cx - 0.9 * s, yb - 1.2 * s, cx + 0.9 * s, yb - 1.2 * s, 4) + circ(cx, by, 0.23 * s, 'none', 3)
    b += path(f'M{x0},{yb - 14 * s} L{x0 + W},{yb - 14 * s}', 'none', 3)
    b += path(f'M{cx - 1.8 * s},{yb - 14 * s} A{1.8 * s},{1.8 * s} 0 0 0 {cx + 1.8 * s},{yb - 14 * s}', 'none', 3)
    b += lead(x0 + W + 50, by - 6.75 * s * 0.75, cx + 6.75 * s * math.sin(math.radians(48)), by - 6.75 * s * math.cos(math.radians(48)), 'A')
    b += lead(x0 - 45, yb - 5.8 * s - 30, cx - kw / 2 + 10, yb - 5.8 * s, 'B')
    b += label(cx, yb - 3.2 * s, 'C', 26, weight='bold', color=RED)
    pic('sports-basketball-court', 560, 420, b)

    # Tennis court from above
    s = 26
    L, Wd, Ws, sl = 23.77 * s, 10.97 * s, 8.23 * s, 6.40 * s
    x0, y0 = 60, 50
    cy = y0 + Wd / 2
    b = rect(x0, y0, L, Wd, '#e3efdc', 3)
    al = (Wd - Ws) / 2
    b += rect(x0, y0, L, al, '#cfe0c4', 0) + rect(x0, y0 + Wd - al, L, al, '#cfe0c4', 0)
    b += rect(x0, y0, L, Wd, 'none', 3)
    b += line(x0, y0 + al, x0 + L, y0 + al, 3) + line(x0, y0 + Wd - al, x0 + L, y0 + Wd - al, 3)
    nx = x0 + L / 2
    b += line(nx - sl, y0 + al, nx - sl, y0 + Wd - al, 3) + line(nx + sl, y0 + al, nx + sl, y0 + Wd - al, 3)
    b += line(nx - sl, cy, nx + sl, cy, 3)
    b += line(nx, y0 - 14, nx, y0 + Wd + 14, 5, '#777')
    b += label(nx, y0 + Wd + 32, 'net', 18)
    b += line(x0 + L, y0, x0 + L, y0 + Wd, 6, RED)
    b += lead(x0 + L - 30, y0 + Wd + 44, x0 + L, y0 + Wd - 30, 'A')
    b += line(nx - sl, y0 + al, nx - sl, y0 + Wd - al, 6, BLUE)
    b += lead(nx - sl - 60, y0 + Wd + 40, nx - sl, y0 + Wd - al - 20, 'B')
    b += label(x0 + L * 0.3, y0 + al / 2, 'D', 20, weight='bold', color=RED)
    pic('sports-tennis-court', 720, 400, b)

    # Running track with 400 m staggered start
    b = ''
    cx, cy, half, r0, lw, n = 360, 225, 130, 70, 18, 8

    def stadium(r):
        return (f'M{cx - half},{cy + r} L{cx + half},{cy + r} A{r},{r} 0 0 0 {cx + half},{cy - r} '
                f'L{cx - half},{cy - r} A{r},{r} 0 0 0 {cx - half},{cy + r} Z')
    b += path(stadium(r0 + n * lw), '#f2d7cf', 3)
    b += path(stadium(r0), '#e3efdc', 3)
    for i in range(1, n):
        b += path(stadium(r0 + i * lw), 'none', 1.5)
    # finish line at the end of the home straight (bottom), runners go anticlockwise
    b += line(cx + half, cy + r0, cx + half, cy + r0 + n * lw, 4)
    for i in range(n):
        rr = r0 + i * lw + 0.3  # running line approx
        r_in, r_out = r0 + i * lw, r0 + (i + 1) * lw
        ang = math.radians(9.5 * i)  # about 53 m of stagger for lane 8 on a real track
        a = -math.pi / 2 + ang  # measured from the bottom, going up the right bend
        c, s_ = math.cos(a), math.sin(a)
        b += line(cx + half + r_in * c, cy - r_in * s_, cx + half + r_out * c, cy - r_out * s_, 4, RED)
    b += label(cx + half - 10, cy + r0 - 18, 'finish', 18, 'end')
    pic('sports-track-stagger', 720, 450, b)

    # League table
    b = ''
    head = ['Team', 'P', 'W', 'D', 'L', 'GF', 'GA', 'Pts']
    rows = [['North', 12, 7, 3, 2, 25, 13, '?'], ['East', 12, 7, 2, 3, 22, 15, 23],
            ['South', 12, 6, 4, 2, 20, 14, 22], ['West', 12, 3, 1, 8, 10, 27, 10]]
    for r in rows[1:]:
        assert r[2] * 3 + r[3] == r[7] and r[2] + r[3] + r[4] == r[1]
    assert rows[0][2] + rows[0][3] + rows[0][4] == 12
    xs = [30, 190, 260, 330, 400, 470, 550, 630]
    ws = [160, 70, 70, 70, 70, 80, 80, 70]
    y0, rh = 30, 56
    for j, (h, x, w) in enumerate(zip(head, xs, ws)):
        b += rect(x, y0, w, rh, PALE_BLUE, 2) + label(x + w / 2, y0 + rh / 2, h, 20, weight='bold')
    for i, row in enumerate(rows):
        for j, (v, x, w) in enumerate(zip(row, xs, ws)):
            b += rect(x, y0 + (i + 1) * rh, w, rh, YEL if v == '?' else '#fff', 2)
            b += label(x + w / 2, y0 + (i + 1.5) * rh, v, 20, color=RED if v == '?' else INK, weight='bold' if v == '?' else 'normal')
    pic('sports-league-table', 730, 320, b)


# =====================================================================
# ANIMALS
# =====================================================================

def animals():
    def cycle(name, pos, shapes, letters):
        b = ''
        cx, cy, R = 300, 225, 140
        pts = [(cx + R * math.cos(math.radians(a)), cy - R * math.sin(math.radians(a))) for a in pos]
        for i in range(4):
            a1 = pos[i] - 28
            a2 = pos[(i + 1) % 4] + 28 - (360 if pos[(i + 1) % 4] > pos[i] else 0)
            ap = arc_pts(cx, cy, R, a1, a2, 30)
            b += curve(ap[:-1], INK, 3) + arrow(ap[-3:])
        for (x, y), sh, t in zip(pts, shapes, letters):
            b += sh(x, y)
        for (x, y), t, a in zip(pts, letters, pos):
            lx, ly = x + 78 * math.cos(math.radians(a)), y - 66 * math.sin(math.radians(a))
            b += label(lx, ly, t, 26, weight='bold', color=RED)
        pic(name, 600, 450, b)

    # frog: eggs, tadpole, froglet, adult
    def spawn(x, y):
        s = ''
        for dx, dy in ((-24, -8), (0, -14), (24, -6), (-12, 12), (12, 14), (-30, 16), (32, 18)):
            s += circ(x + dx, y + dy, 11, PALE_BLUE, 2) + circ(x + dx, y + dy, 3.5, INK, 0)
        return s

    def tadpole(x, y):
        return path(f'M{x + 10},{y} C{x - 10},{y - 18} {x - 30},{y + 14} {x - 50},{y - 4}', 'none', 4) + ell(x + 16, y, 22, 15, INK, 0)

    def froglet(x, y):
        s = path(f'M{x - 10},{y} C{x - 30},{y - 10} {x - 40},{y + 8} {x - 52},{y}', 'none', 4)
        s += path(f'M{x},{y + 10} L{x - 8},{y + 26} L{x - 18},{y + 28}', 'none', 3) + path(f'M{x + 18},{y + 10} L{x + 26},{y + 26} L{x + 34},{y + 28}', 'none', 3)
        return s + ell(x + 8, y, 24, 15, INK, 0)

    def frog(x, y):
        s = path(f'M{x - 26},{y + 6} C{x - 52},{y + 4} {x - 50},{y + 30} {x - 30},{y + 28} L{x - 44},{y + 34}', 'none', 4)
        s += path(f'M{x + 26},{y + 6} C{x + 52},{y + 4} {x + 50},{y + 30} {x + 30},{y + 28} L{x + 44},{y + 34}', 'none', 4)
        s += ell(x, y, 34, 24, '#fff', 3) + circ(x - 15, y - 22, 9, '#fff', 3) + circ(x + 15, y - 22, 9, '#fff', 3)
        return s + circ(x - 15, y - 22, 3.5, INK, 0) + circ(x + 15, y - 22, 3.5, INK, 0) + path(f'M{x - 12},{y + 4} Q{x},{y + 12} {x + 12},{y + 4}', 'none', 2.5)
    cycle('animals-frog-cycle', [90, 0, 270, 180], [spawn, tadpole, froglet, frog], 'ABCD')

    # butterfly: egg, caterpillar, chrysalis, adult
    def egg(x, y):
        return line(x - 40, y + 14, x + 40, y + 14, 3, '#6a8f4e') + ell(x, y, 9, 13, '#fff', 3)

    def caterpillar(x, y):
        s = ''
        for k in range(6):
            s += circ(x - 40 + k * 15, y + (4 if k % 2 else 0), 10, '#fff', 3)
        return s + circ(x + 42, y - 6, 12, '#fff', 3)

    def chrysalis(x, y):
        return line(x - 30, y - 34, x + 30, y - 34, 3, '#6a8f4e') + line(x, y - 34, x, y - 24, 3) + path(f'M{x},{y - 24} C{x + 22},{y - 14} {x + 18},{y + 26} {x},{y + 36} C{x - 18},{y + 26} {x - 22},{y - 14} {x},{y - 24} Z', '#fff', 3)

    def butterfly(x, y):
        s = path(f'M{x},{y - 4} C{x - 30},{y - 44} {x - 56},{y - 20} {x - 44},{y} C{x - 30},{y + 6} {x - 10},{y} {x},{y - 4} Z', '#fff', 3)
        s += path(f'M{x},{y - 4} C{x + 30},{y - 44} {x + 56},{y - 20} {x + 44},{y} C{x + 30},{y + 6} {x + 10},{y} {x},{y - 4} Z', '#fff', 3)
        s += path(f'M{x},{y + 2} C{x - 30},{y + 6} {x - 36},{y + 34} {x - 14},{y + 30} Z', '#fff', 3)
        s += path(f'M{x},{y + 2} C{x + 30},{y + 6} {x + 36},{y + 34} {x + 14},{y + 30} Z', '#fff', 3)
        return s + ell(x, y + 6, 5, 24, INK, 0) + path(f'M{x - 2},{y - 16} L{x - 12},{y - 34} M{x + 2},{y - 16} L{x + 12},{y - 34}', 'none', 2)
    cycle('animals-butterfly-cycle', [90, 0, 270, 180], [egg, caterpillar, chrysalis, butterfly], 'ABCD')

    # Food web (words only)
    nodes = {'Hawk': (360, 50), 'Snake': (140, 180), 'Frog': (360, 190), 'Bird': (590, 190),
             'Rabbit': (200, 300), 'Grasshopper': (530, 300), 'Grass': (360, 405)}
    eats = [('Grass', 'Rabbit'), ('Grass', 'Grasshopper'), ('Grasshopper', 'Frog'), ('Grasshopper', 'Bird'),
            ('Frog', 'Snake'), ('Rabbit', 'Snake'), ('Bird', 'Hawk'), ('Snake', 'Hawk'), ('Rabbit', 'Hawk')]
    box = {k: (tw(k, 22) / 2 + 16, 22) for k in nodes}

    def edge_pt(k, tx, ty):
        x, y = nodes[k]
        hw, hh = box[k]
        dx, dy = tx - x, ty - y
        t = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
        return x + dx * t, y + dy * t
    b = ''
    for a, c in eats:
        p0 = edge_pt(a, *nodes[c])
        p1 = edge_pt(c, *nodes[a])
        b += arrow([p0, p1])
    for k, (x, y) in nodes.items():
        hw, hh = box[k]
        b += rect(x - hw, y - hh, 2 * hw, 2 * hh, '#fff', 3, INK, 10) + label(x, y, k, 22)
    b += label(690, 425, 'arrow = "is eaten by"', 18, 'end', BLUE)
    pic('animals-food-web', 720, 445, b)

    # Vertebrate key
    flowchart('animals-vertebrate-key', {
        'q1': ('dec', 'Feathers?', 300, 50),
        'q2': ('dec', 'Fur or hair?', 300, 168),
        'q3': ('dec', 'Gills all\nits life?', 300, 290),
        'q4': ('dec', 'Dry, scaly\nskin?', 300, 415),
        'A': ('term', 'A', 590, 50), 'B': ('term', 'B', 590, 168),
        'C': ('term', 'C', 590, 290), 'D': ('term', 'D', 590, 415), 'E': ('term', 'E', 75, 415),
    }, [('q1', 'r', 'A', 'l', 'Yes'), ('q1', 'b', 'q2', 't', 'No'), ('q2', 'r', 'B', 'l', 'Yes'), ('q2', 'b', 'q3', 't', 'No'),
        ('q3', 'r', 'C', 'l', 'Yes'), ('q3', 'b', 'q4', 't', 'No'), ('q4', 'r', 'D', 'l', 'Yes'), ('q4', 'l', 'E', 'r', 'No')], 680, 465)


science()
space()
body()
geography()
sports()
animals()
done('argen')
