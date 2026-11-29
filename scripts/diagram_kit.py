# Shared drawing helpers for the question diagrams (black on white, Arial, no fonts to load).
# Used by make-course-diagrams.py and the scripts in scripts/diagrams/.
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'questions', 'img')
os.makedirs(OUT, exist_ok=True)
INK = '#111'
RED = '#c0392b'
BLUE = '#2c5d9e'
S = f'stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"'
FILL = f'stroke="{INK}" stroke-width="3" fill="#fff" stroke-linejoin="round"'
T = f'font-family="Arial,Helvetica,sans-serif" fill="{INK}"'
AH = f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="{INK}"/></marker></defs>'
made = []


def svg(name, w, h, body):
    made.append(name)
    with open(os.path.join(OUT, name + '.svg'), 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w*2:.0f}" height="{h*2:.0f}"><rect width="{w:.0f}" height="{h:.0f}" fill="#fff"/>{AH}{body}</svg>')


def esc(t):
    return str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def label(x, y, t, size=20, anchor='middle', color=INK, weight='normal', mono=False):
    fam = 'font-family="Courier New,Courier,monospace"' if mono else 'font-family="Arial,Helvetica,sans-serif"'
    lines = str(t).split('\n')
    y0 = y - (len(lines) - 1) * size * 0.6
    out = ''
    for i, ln in enumerate(lines):
        out += f'<text x="{x:.1f}" y="{y0 + i * size * 1.2:.1f}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="central" {fam} fill="{color}" font-weight="{weight}">{esc(ln)}</text>'
    return out


def tw(t, size=22):
    return max(len(s) for s in str(t).split('\n')) * size * 0.56


def arrow(pts, color=INK):
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return f'<path d="{d}" stroke="{color}" stroke-width="3" fill="none" stroke-linejoin="round" marker-end="url(#ah)"/>'


def line(x1, y1, x2, y2, w=3, color=INK, dash=''):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"{da}/>'


# ---------- Flowcharts ----------
class Node:
    def __init__(self, kind, text, x, y):
        self.kind, self.text, self.x, self.y = kind, text, x, y
        n = len(str(text).split('\n'))
        if kind == 'dec':
            self.w = max(150, tw(text) * 1.45 + 40)
            self.h = max(84, 60 + n * 24)
        elif kind == 'conn':
            self.w = self.h = 46
        else:
            self.w = max(120, tw(text) + (64 if kind == 'io' else 40))
            self.h = 32 + n * 26

    def side(self, s):
        return {'t': (self.x, self.y - self.h / 2), 'b': (self.x, self.y + self.h / 2),
                'l': (self.x - self.w / 2, self.y), 'r': (self.x + self.w / 2, self.y)}[s]

    def draw(self):
        x, y, w, h = self.x, self.y, self.w, self.h
        if self.kind == 'term':
            s = f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" {FILL}/>'
        elif self.kind == 'proc':
            s = f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" {FILL}/>'
        elif self.kind == 'io':
            k = 16
            s = f'<path d="M{x-w/2+k:.1f},{y-h/2:.1f} H{x+w/2+k:.1f} L{x+w/2-k:.1f},{y+h/2:.1f} H{x-w/2-k:.1f} Z" {FILL}/>'
        elif self.kind == 'dec':
            s = f'<path d="M{x:.1f},{y-h/2:.1f} L{x+w/2:.1f},{y:.1f} L{x:.1f},{y+h/2:.1f} L{x-w/2:.1f},{y:.1f} Z" {FILL}/>'
        else:
            s = f'<circle cx="{x}" cy="{y}" r="{w/2}" {FILL}/>'
        return s + label(x, y, self.text, 22)


def flowchart(name, nodes, edges, W, H, notes=()):
    """nodes: {id: (kind, text, x, y)}; edges: (from, side, to, side, label, via points)."""
    N = {k: Node(*v) for k, v in nodes.items()}
    b = ''
    for e in edges:
        a, sa, c, sc = e[:4]
        lab = e[4] if len(e) > 4 else ''
        via = list(e[5]) if len(e) > 5 else []
        p0, p1 = N[a].side(sa), N[c].side(sc)
        b += arrow([p0] + via + [p1])
        if lab:
            dx = {'b': 14, 'r': 8, 'l': -8, 't': 14}[sa]
            dy = {'b': 16, 'r': -14, 'l': -14, 't': -16}[sa]
            b += label(p0[0] + dx, p0[1] + dy, lab, 17, 'start' if sa in 'br' else 'end', RED, 'bold')
    b += ''.join(n.draw() for n in N.values())
    for x, y, t in notes:
        b += label(x, y, t, 17, 'start')
    svg(name, W, H, b)


def chain(name, steps, W=None, gap=70):
    """A straight top-to-bottom flowchart. steps: [(kind, text)]."""
    W = W or max(320, max(tw(t) for _, t in steps) + 140)
    nodes, edges, y = {}, [], 40
    for i, (k, t) in enumerate(steps):
        h = 30 + len(t.split('\n')) * 24
        if i:
            y += gap / 2 + h / 2
        nodes[i] = (k, t, W / 2, y)
        y += h / 2 + gap / 2 - 20
        if i:
            edges.append((i - 1, 'b', i, 't'))
    flowchart(name, nodes, edges, W, y + 20)


# ---------- Memory, arrays and strings ----------
def cells(x, y, vals, idx=None, cw=64, ch=56, name=None, mono=True, hi=None, idx2=None):
    b = ''
    for i, v in enumerate(vals):
        fill = '#fde9a8' if hi is not None and i in hi else '#fff'
        b += f'<rect x="{x + i*cw}" y="{y}" width="{cw}" height="{ch}" stroke="{INK}" stroke-width="3" fill="{fill}"/>' + label(x + i*cw + cw/2, y + ch/2, v, 22, mono=mono)
        if idx is not None:
            b += label(x + i*cw + cw/2, y + ch + 18, idx[i], 16, color=BLUE)
        if idx2 is not None:
            b += label(x + i*cw + cw/2, y + ch + 40, idx2[i], 16, color=RED)
    if name:
        b += label(x - 12, y + ch/2, name, 22, 'end', mono=True, weight='bold')
    return b


A6 = [7, 3, 9, 4, 12, 5]
svg('arr-c', 520, 130, cells(110, 25, A6, list(range(6)), name='a'))
svg('arr-java', 560, 130, cells(150, 25, A6, list(range(6)), name='scores'))
svg('arr-py', 560, 150, cells(140, 25, A6, list(range(6)), name='nums', idx2=list(range(-6, 0))))
svg('str-c', 560, 130, cells(130, 25, ["'H'", "'e'", "'l'", "'l'", "'o'", "'\\0'"], list(range(6)), name='s', cw=68))
svg('arr-matlab', 560, 130, cells(130, 25, [2, 4, 6, 8, 10, 12], list(range(1, 7)), name='v'))


def grid(name, rows, x0, y0, label_txt, base, cw=64, ch=52, hi=None):
    b = ''
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            fill = '#fde9a8' if hi == (r, c) else '#fff'
            b += f'<rect x="{x0 + c*cw}" y="{y0 + r*ch}" width="{cw}" height="{ch}" stroke="{INK}" stroke-width="3" fill="{fill}"/>' + label(x0 + c*cw + cw/2, y0 + r*ch + ch/2, v, 22, mono=True)
    for c in range(len(rows[0])):
        b += label(x0 + c*cw + cw/2, y0 - 16, c + base, 16, color=BLUE)
    for r in range(len(rows)):
        b += label(x0 - 16, y0 + r*ch + ch/2, r + base, 16, color=BLUE)
    b += label(x0 - 50, y0 + len(rows)*ch/2, label_txt, 22, 'end', mono=True, weight='bold')
    return b


# ---------- Plots ----------
def axes(x0, y0, w, h, xl='x', yl='y'):
    return (f'<path d="M{x0},{y0+h} H{x0+w+10}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
            f'<path d="M{x0},{y0+h} V{y0-10}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
            + label(x0 + w + 16, y0 + h + 16, xl, 16) + label(x0 - 14, y0 - 4, yl, 16))


def curve(pts, color=RED, w=3.5, dash=''):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f'" stroke="{color}" stroke-width="{w}" fill="none"{da}/>'



def done(what):
    print('ok', len(made), what)
