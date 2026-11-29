# Draws the course-chapter diagrams (GEEN2211, CS1) into questions/img/*.svg.
# Same look as make-diagrams.py: black on white, Arial, no fonts to load. Run: python3 scripts/make-course-diagrams.py
import math
import os

OUT = os.path.join(os.path.dirname(__file__), '..', 'questions', 'img')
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


# Symbols on their own
def symbol(name, kind):
    n = Node(kind, '', 120, 60)
    n.w, n.h = (130, 70) if kind != 'conn' else (56, 56)
    if kind == 'dec':
        n.w, n.h = 150, 96
    svg(name, 240, 120, n.draw())


symbol('fc-sym-terminal', 'term')
symbol('fc-sym-process', 'proc')
symbol('fc-sym-io', 'io')
symbol('fc-sym-decision', 'dec')
symbol('fc-sym-connector', 'conn')
svg('fc-sym-flowline', 240, 120, arrow([(30, 60), (210, 60)]))
svg('fc-sym-annotation', 240, 120, f'<path d="M95,25 H70 V95 H95" {S}/>' + line(20, 60, 70, 60, 3, INK, '6 6') + label(105, 60, 'note', 20, 'start'))

# Straight-line programs
chain('fc-double', [('term', 'Start'), ('io', 'Input N'), ('proc', 'Y = 2 × N'), ('io', 'Output Y'), ('term', 'Stop')])
chain('fc-sum2', [('term', 'Start'), ('io', 'Read A, B'), ('proc', 'Sum = A + B'), ('io', 'Display Sum'), ('term', 'End')])
chain('fc-avg3', [('term', 'Start'), ('io', 'Read A, B, C'), ('proc', 'Avg = (A + B + C) / 3'), ('io', 'Print Avg'), ('term', 'Stop')])
chain('fc-circle', [('term', 'Start'), ('io', 'Read R'), ('proc', 'Area = 3.14 × R × R'), ('io', 'Print Area'), ('term', 'Stop')])
chain('fc-swap', [('term', 'Start'), ('io', 'Read A, B'), ('proc', 'T = A\nA = B\nB = T'), ('io', 'Print A, B'), ('term', 'Stop')])
chain('fc-temp', [('term', 'Start'), ('io', 'Read C'), ('proc', 'F = C × 9 / 5 + 32'), ('io', 'Print F'), ('term', 'Stop')])


# One decision, two outputs, joined again
def two_way(name, read, cond, yes, no, W=620):
    cx = W / 2
    nodes = {'s': ('term', 'Start', cx, 40), 'r': ('io', read, cx, 120), 'd': ('dec', cond, cx, 220),
             'y': ('io', yes, cx - 170, 330), 'n': ('io', no, cx + 170, 330), 'e': ('term', 'Stop', cx, 430)}
    edges = [('s', 'b', 'r', 't'), ('r', 'b', 'd', 't'),
             ('d', 'l', 'y', 't', 'Yes', [(cx - 170, 220)]), ('d', 'r', 'n', 't', 'No', [(cx + 170, 220)]),
             ('y', 'b', 'e', 'l', '', [(cx - 170, 430)]), ('n', 'b', 'e', 'r', '', [(cx + 170, 430)])]
    flowchart(name, nodes, edges, W, 470)


two_way('fc-max2', 'Read A, B', 'A > B ?', 'Print A', 'Print B')
two_way('fc-evenodd', 'Read N', 'N % 2 == 0 ?', 'Print "Even"', 'Print "Odd"')
two_way('fc-pass', 'Read Mark', 'Mark >= 50 ?', 'Print "Pass"', 'Print "Fail"')
two_way('fc-abs', 'Read X', 'X < 0 ?', 'Print -X', 'Print X')

# Positive, negative or zero: two decisions in a row
flowchart('fc-sign', {
    's': ('term', 'Start', 200, 40), 'r': ('io', 'Read N', 200, 125), 'd1': ('dec', 'N > 0 ?', 200, 235),
    'p': ('io', 'Print "Positive"', 470, 235), 'd2': ('dec', 'N < 0 ?', 200, 375),
    'g': ('io', 'Print "Negative"', 470, 375), 'z': ('io', 'Print "Zero"', 200, 490), 'e': ('term', 'Stop', 200, 580)},
    [('s', 'b', 'r', 't'), ('r', 'b', 'd1', 't'), ('d1', 'r', 'p', 'l', 'Yes'), ('d1', 'b', 'd2', 't', 'No'),
     ('d2', 'r', 'g', 'l', 'Yes'), ('d2', 'b', 'z', 't', 'No'), ('z', 'b', 'e', 't'),
     ('p', 'r', 'e', 'r', '', [(660, 235), (660, 580)]), ('g', 'r', 'e', 'r', '', [(660, 375), (660, 580)])],
    700, 620)

# Largest of three: nested decisions
flowchart('fc-max3', {
    's': ('term', 'Start', 410, 40), 'r': ('io', 'Read A, B, C', 410, 120), 'd': ('dec', 'A > B ?', 410, 220),
    'da': ('dec', 'A > C ?', 200, 340), 'db': ('dec', 'B > C ?', 620, 340),
    'pa': ('io', 'Print A', 105, 460), 'pc1': ('io', 'Print C', 300, 460), 'pb': ('io', 'Print B', 520, 460), 'pc2': ('io', 'Print C', 715, 460),
    'e': ('term', 'Stop', 410, 590)},
    [('s', 'b', 'r', 't'), ('r', 'b', 'd', 't'), ('d', 'l', 'da', 't', 'Yes', [(200, 220)]), ('d', 'r', 'db', 't', 'No', [(620, 220)]),
     ('da', 'l', 'pa', 't', 'Yes', [(105, 340)]), ('da', 'r', 'pc1', 't', 'No', [(300, 340)]),
     ('db', 'l', 'pb', 't', 'Yes', [(520, 340)]), ('db', 'r', 'pc2', 't', 'No', [(715, 340)]),
     ('pa', 'b', 'e', 't', '', [(105, 530), (410, 530)]), ('pc1', 'b', 'e', 't', '', [(300, 530), (410, 530)]),
     ('pb', 'b', 'e', 't', '', [(520, 530), (410, 530)]), ('pc2', 'b', 'e', 't', '', [(715, 530), (410, 530)])],
    830, 630)


# Pre-test loop: init, test, body..., back to test
def loop(name, init, cond, body, after, W=None):
    W = W or max(520, max(tw(t) for t in init + body + [after]) + 340)
    cx, GAP = 220, 36
    kind = lambda t: 'io' if t.startswith(('Read', 'Input', 'Print', 'Output', 'Display')) else 'proc'
    nodes, edges = {'s': ('term', 'Start', cx, 40)}, []
    prev, y, ph = 's', 40, Node('term', 'Start', 0, 0).h
    for i, t in enumerate(init):
        h = Node(kind(t), t, 0, 0).h
        y += ph / 2 + GAP + h / 2
        nodes[f'i{i}'] = (kind(t), t, cx, y)
        edges.append((prev, 'b', f'i{i}', 't'))
        prev, ph = f'i{i}', h
    dh = Node('dec', cond, 0, 0).h
    y += ph / 2 + GAP + dh / 2
    dy = y
    nodes['d'] = ('dec', cond, cx, y)
    edges.append((prev, 'b', 'd', 't'))
    prev, ph = 'd', dh
    for i, t in enumerate(body):
        h = Node(kind(t), t, 0, 0).h
        y += ph / 2 + (GAP + 12 if i == 0 else GAP) + h / 2
        nodes[f'b{i}'] = (kind(t), t, cx, y)
        edges.append((prev, 'b', f'b{i}', 't', 'Yes' if i == 0 else ''))
        prev, ph = f'b{i}', h
    lx = 30
    edges.append((prev, 'l', 'd', 'l', '', [(lx, y), (lx, dy)]))
    dw = Node('dec', cond, 0, 0).w / 2
    aw = Node(kind(after), after, 0, 0).w
    ax = cx + dw + 60 + aw / 2
    nodes['a'] = (kind(after), after, ax, dy)
    nodes['e'] = ('term', 'Stop', ax, dy + 90)
    edges += [('d', 'r', 'a', 'l', 'No'), ('a', 'b', 'e', 't')]
    flowchart(name, nodes, edges, max(ax + aw / 2 + 40, dy + 130 > 0 and ax + aw / 2 + 40), max(y + ph / 2 + 30, dy + 135))


loop('fc-count5', ['I = 1'], 'I <= 5 ?', ['Print I', 'I = I + 1'], 'Print "Done"')
loop('fc-sum10', ['Sum = 0', 'I = 1'], 'I <= 10 ?', ['Sum = Sum + I', 'I = I + 1'], 'Print Sum')
loop('fc-factorial', ['Read N', 'F = 1', 'I = 1'], 'I <= N ?', ['F = F × I', 'I = I + 1'], 'Print F')
loop('fc-countdown', ['N = 10'], 'N > 0 ?', ['Print N', 'N = N - 3'], 'Print "Go"')
loop('fc-power', ['Read B, E', 'P = 1'], 'E > 0 ?', ['P = P × B', 'E = E - 1'], 'Print P')
loop('fc-digits', ['Read N', 'C = 0'], 'N > 0 ?', ['N = N / 10\n(whole part)', 'C = C + 1'], 'Print C')
loop('fc-sumeven', ['S = 0', 'I = 2'], 'I <= 10 ?', ['S = S + I', 'I = I + 2'], 'Print S')
loop('fc-forever', ['I = 1'], 'I <= 5 ?', ['Print I'], 'Print "Done"')

# Post-test loop (do-while): body first, then the test
flowchart('fc-dowhile', {
    's': ('term', 'Start', 220, 40), 'i': ('proc', 'I = 10', 220, 120), 'p': ('io', 'Print I', 220, 210),
    'u': ('proc', 'I = I + 1', 220, 290), 'd': ('dec', 'I < 5 ?', 220, 400), 'e': ('term', 'Stop', 220, 520)},
    [('s', 'b', 'i', 't'), ('i', 'b', 'p', 't'), ('p', 'b', 'u', 't'), ('u', 'b', 'd', 't'), ('d', 'b', 'e', 't', 'No'),
     ('d', 'r', 'p', 'r', 'Yes', [(420, 400), (420, 210)])],
    480, 560)

# Missing branch: a decision with only one way out
flowchart('fc-bug-branch', {
    's': ('term', 'Start', 220, 40), 'r': ('io', 'Read Age', 220, 120), 'd': ('dec', 'Age >= 18 ?', 220, 230),
    'p': ('io', 'Print "Adult"', 220, 350), 'e': ('term', 'Stop', 220, 440)},
    [('s', 'b', 'r', 't'), ('r', 'b', 'd', 't'), ('d', 'b', 'p', 't', 'Yes'), ('p', 'b', 'e', 't')],
    440, 480)

# Connector use: the chart continues at the circle marked A
flowchart('fc-connector', {
    's': ('term', 'Start', 160, 40), 'r': ('io', 'Read X', 160, 120), 'p': ('proc', 'Y = X + 5', 160, 200), 'c1': ('conn', 'A', 160, 280),
    'c2': ('conn', 'A', 420, 40), 'q': ('proc', 'Z = Y × 2', 420, 120), 'o': ('io', 'Print Z', 420, 200), 'e': ('term', 'Stop', 420, 280)},
    [('s', 'b', 'r', 't'), ('r', 'b', 'p', 't'), ('p', 'b', 'c1', 't'), ('c2', 'b', 'q', 't'), ('q', 'b', 'o', 't'), ('o', 'b', 'e', 't')],
    580, 320)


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


M = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
svg('grid-c', 380, 210, grid('grid-c', M, 160, 40, 'm', 0))
svg('grid-matlab', 380, 210, grid('grid-matlab', M, 160, 40, 'A', 1))


def membox(x, y, name, addr, val, w=120):
    return (label(x + w/2, y - 16, name, 20, mono=True, weight='bold') + f'<rect x="{x}" y="{y}" width="{w}" height="56" {FILL}/>'
            + label(x + w/2, y + 28, val, 22, mono=True) + label(x + w/2, y + 76, addr, 16, color=BLUE, mono=True))


b = membox(60, 60, 'p', '2000', '1000') + membox(380, 60, 'x', '1000', '25')
b += f'<path d="M180,88 C260,88 300,88 375,88" stroke="{RED}" stroke-width="3" fill="none" marker-end="url(#ah)"/>'
b += label(60, 175, 'blue numbers are addresses', 15, 'start', BLUE)
svg('ptr-basic', 540, 195, b)

b = membox(30, 60, 'p', '5000', '2008', 110)
vals, base = [10, 20, 30, 40], 2000
for i, v in enumerate(vals):
    x = 210 + i * 80
    b += f'<rect x="{x}" y="60" width="80" height="56" {FILL}/>' + label(x + 40, 88, v, 22, mono=True) + label(x + 40, 136, str(base + 4*i), 15, color=BLUE, mono=True) + label(x + 40, 44, f'a[{i}]', 17, mono=True)
b += f'<path d="M140,88 C170,88 200,180 360,180 L370,120" stroke="{RED}" stroke-width="3" fill="none" marker-end="url(#ah)"/>'
b += label(30, 190, 'int is 4 bytes', 15, 'start', BLUE)
svg('ptr-array', 560, 205, b)

# Java method header, parts lettered (Liang's style)
HDR = 'public static int max(int num1, int num2)'
CW = 13.2
b = f'<text x="23" y="120" font-size="22" textLength="{CW*len(HDR):.1f}" lengthAdjust="spacingAndGlyphs" dominant-baseline="central" font-family="Courier New,Courier,monospace" fill="{INK}">{HDR}</text>'
for letter, word in (('A', 'public static'), ('B', 'int'), ('C', 'max'), ('D', '(int num1, int num2)')):
    i = HDR.index(word, 7 if word == 'int' else 0)
    x1, x2 = 23 + i * CW, 23 + (i + len(word)) * CW
    b += line(x1 + 2, 145, x2 - 2, 145, 2.5, RED) + line((x1 + x2) / 2, 145, (x1 + x2) / 2, 175, 2.5, RED)
    b += f'<circle cx="{(x1+x2)/2}" cy="192" r="16" fill="#fff" stroke="{RED}" stroke-width="2.5"/>' + label((x1 + x2) / 2, 192, letter, 18, color=RED, weight='bold')
svg('java-header', 600, 230, b)

# Computer parts: lettered block diagram
b = ''
boxes = {'A': (30, 120, ''), 'B': (230, 90, ''), 'C': (230, 250, ''), 'D': (430, 120, ''), 'E': (430, 250, '')}
for k, (x, y, t) in boxes.items():
    h = 110 if k == 'B' else 80
    b += f'<rect x="{x}" y="{y}" width="140" height="{h}" rx="6" {FILL}/>' + ''
    b += f'<circle cx="{x + 140}" cy="{y}" r="15" fill="#fff" stroke="{RED}" stroke-width="2.5"/>' + label(x + 140, y, k, 16, color=RED, weight='bold')
b += arrow([(170, 160), (226, 160)]) + arrow([(370, 160), (426, 160)]) + arrow([(300, 200), (300, 246)]) + arrow([(285, 250), (285, 204)])
b += arrow([(370, 290), (426, 290)]) + arrow([(430, 300), (374, 300)])
svg('computer-parts', 600, 360, b)


# ---------- Plots ----------
def axes(x0, y0, w, h, xl='x', yl='y'):
    return (f'<path d="M{x0},{y0+h} H{x0+w+10}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
            f'<path d="M{x0},{y0+h} V{y0-10}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
            + label(x0 + w + 16, y0 + h + 16, xl, 16) + label(x0 - 14, y0 - 4, yl, 16))


def curve(pts, color=RED, w=3.5, dash=''):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f'" stroke="{color}" stroke-width="{w}" fill="none"{da}/>'


# subplot(2,2,k) grid with panel 3 shaded
b = ''
for k in range(4):
    r, c = divmod(k, 2)
    x, y = 40 + c * 230, 30 + r * 150
    fill = '#fde9a8' if k == 2 else '#fff'
    b += f'<rect x="{x}" y="{y}" width="200" height="120" stroke="{INK}" stroke-width="2.5" fill="{fill}"/>'
    if k == 2:
        b += curve([(x + 10 + i * 9, y + 60 - 40 * math.sin(i / 3)) for i in range(21)])
b += label(250, 330, 'Figure window', 16, color=BLUE)
svg('mat-subplot', 500, 345, b)

# Red dashed sine
b = axes(50, 30, 380, 200, 'x', 'y') + line(50, 130, 430, 130, 1.2, '#999')
b += curve([(50 + i * 3.8, 130 - 85 * math.sin(i * 2 * math.pi / 100)) for i in range(101)], RED, 4, '14 9')
svg('mat-dashed', 480, 270, b)

# Two curves with hold on and a legend
b = axes(50, 30, 380, 200, 't', '')
b += curve([(50 + i * 3.8, 130 - 85 * math.sin(i * 2 * math.pi / 100)) for i in range(101)], RED)
b += curve([(50 + i * 3.8, 130 - 85 * math.cos(i * 2 * math.pi / 100)) for i in range(101)], BLUE)
b += f'<rect x="330" y="20" width="120" height="64" fill="#fff" stroke="{INK}" stroke-width="1.5"/>' + line(340, 40, 370, 40, 3.5, RED) + label(378, 40, 'sin', 16, 'start') + line(340, 64, 370, 64, 3.5, BLUE) + label(378, 64, 'cos', 16, 'start')
svg('mat-hold', 480, 270, b)

# Bar chart, pie chart, stem plot, stairs plot
b = axes(50, 30, 360, 200, '', '')
for i, v in enumerate([3, 7, 5, 9, 4]):
    b += f'<rect x="{80 + i*66}" y="{230 - v*20}" width="40" height="{v*20}" fill="{BLUE}"/>'
svg('mat-bar', 460, 270, b)
b, a0 = '', -math.pi / 2
for frac, col in ((0.4, RED), (0.25, BLUE), (0.2, '#e0a526'), (0.15, '#3c9a5f')):
    a1 = a0 + frac * 2 * math.pi
    large = 1 if frac > 0.5 else 0
    b += f'<path d="M200,140 L{200 + 110*math.cos(a0):.1f},{140 + 110*math.sin(a0):.1f} A110,110 0 {large} 1 {200 + 110*math.cos(a1):.1f},{140 + 110*math.sin(a1):.1f} Z" fill="{col}" stroke="#fff" stroke-width="3"/>'
    a0 = a1
svg('mat-pie', 400, 280, b)
b = axes(50, 30, 380, 200, 'n', '')
for i in range(11):
    v = 80 * math.cos(i * 0.6)
    x = 70 + i * 34
    b += line(x, 130, x, 130 - v, 3, BLUE) + f'<circle cx="{x}" cy="{130 - v:.1f}" r="7" fill="#fff" stroke="{BLUE}" stroke-width="3"/>'
b += line(50, 130, 430, 130, 1.5, '#999')
svg('mat-stem', 480, 270, b)
b = axes(50, 30, 380, 200, '', '')
pts = []
for i, v in enumerate([1, 3, 2, 5, 4, 7, 6, 8]):
    pts += [(60 + i * 45, 220 - v * 22), (60 + (i + 1) * 45, 220 - v * 22)]
b += curve(pts, BLUE)
svg('mat-stairs', 480, 270, b)
# Log y axis: a straight line on semilogy
b = axes(60, 30, 370, 200, 'x', '')
for i, t in enumerate(['1', '10', '100', '1000']):
    y = 230 - i * 64
    b += line(55, y, 430, y, 1, '#bbb') + label(48, y, t, 14, 'end')
b += curve([(60, 230), (430, 38)], RED)
svg('mat-semilogy', 480, 270, b)

# ---------- Machine learning ----------
pts = [(1, 3.2), (2, 4.6), (3, 7.4), (4, 8.8), (5, 11.3), (6, 12.6), (7, 15.4)]
sx = lambda x: 60 + x * 50
sy = lambda y: 250 - y * 13
b = axes(60, 30, 380, 220, 'x', 'y')
for x, y in pts:
    b += line(sx(x), sy(y), sx(x), sy(2 * x + 1), 2, '#e0a526', '5 4')
b += curve([(sx(0), sy(1)), (sx(7.8), sy(16.6))], BLUE, 3.5)
b += ''.join(f'<circle cx="{sx(x)}" cy="{sy(y):.1f}" r="7" fill="{RED}"/>' for x, y in pts)
b += label(300, 225, 'y = 2x + 1', 20, 'start', BLUE, 'bold')
svg('ml-fit-line', 480, 290, b)

# Underfit, good fit, overfit
data = [(0.5, 1.2), (1.2, 2.6), (2.0, 3.1), (2.8, 3.9), (3.5, 3.6), (4.2, 3.0), (5.0, 2.1), (5.8, 0.8)]


def lstsq(deg):
    # normal equations for a small polynomial fit
    n = deg + 1
    A = [[sum(x ** (i + j) for x, _ in data) for j in range(n)] for i in range(n)]
    v = [sum(y * x ** i for x, y in data) for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p], v[c], v[p] = A[p], A[c], v[p], v[c]
        for r in range(n):
            if r != c:
                f = A[r][c] / A[c][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
                v[r] -= f * v[c]
    co = [v[i] / A[i][i] for i in range(n)]
    return lambda x: sum(c * x ** i for i, c in enumerate(co))


def lagrange(x):
    t = 0
    for i, (xi, yi) in enumerate(data):
        p = yi
        for j, (xj, _) in enumerate(data):
            if j != i:
                p *= (x - xj) / (xi - xj)
        t += p
    return t


b = '<defs>' + ''.join(f'<clipPath id="cp{k}"><rect x="{20 + k*230}" y="20" width="210" height="210"/></clipPath>' for k in range(3)) + '</defs>'
for k, (title, f) in enumerate((('A', lstsq(1)), ('B', lstsq(2)), ('C', lagrange))):
    ox = 20 + k * 230
    sxx = lambda x, ox=ox: ox + 12 + x * 31
    syy = lambda y: 215 - y * 42
    b += f'<rect x="{ox}" y="20" width="210" height="210" fill="#fff" stroke="{INK}" stroke-width="2"/>' + label(ox + 105, 252, title, 22, weight='bold')
    b += f'<g clip-path="url(#cp{k})">' + curve([(sxx(0.3 + i * 0.0275), syy(f(0.3 + i * 0.0275))) for i in range(201)], BLUE) + '</g>'
    b += ''.join(f'<circle cx="{sxx(x):.1f}" cy="{syy(y):.1f}" r="6" fill="{RED}"/>' for x, y in data)
svg('ml-fits', 710, 270, b)

# Train / test split bar
b = f'<rect x="30" y="50" width="400" height="60" fill="{BLUE}"/><rect x="430" y="50" width="100" height="60" fill="#e0a526"/>'
b += label(230, 80, 'Training set', 20, color='#fff', weight='bold') + label(480, 80, '?', 24, weight='bold')
b += label(230, 135, '80%', 18) + label(480, 135, '20%', 18)
svg('ml-split', 560, 160, b)

# Two classes with a boundary
b = axes(50, 30, 380, 220, 'x₁', 'x₂')
import random
random.seed(7)
for i in range(14):
    x, y = random.uniform(70, 220), random.uniform(130, 240)
    b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{RED}"/>'
    x, y = random.uniform(250, 420), random.uniform(40, 160)
    b += f'<rect x="{x-6:.1f}" y="{y-6:.1f}" width="12" height="12" fill="{BLUE}"/>'
b += line(110, 40, 400, 250, 3, INK, '10 7')
svg('ml-classes', 480, 290, b)

print('ok', len(made), 'course diagrams')
