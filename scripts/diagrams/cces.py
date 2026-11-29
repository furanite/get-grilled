import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from diagram_kit import *  # noqa

# Picture questions for the CCES group: ai, cyber, os, softeng, databases, networks, discrete.
# Run: python3 scripts/diagrams/cces.py
SHADE = '#fde9a8'


def box(x, y, w, h, t='', size=20, fill='#fff', rx=0, weight='normal', color=INK, sw=3, dash=''):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" stroke="{INK}" '
            f'stroke-width="{sw}" fill="{fill}"{da}/>' + (label(x, y, t, size, color=color, weight=weight) if t != '' else ''))


def circ(x, y, r, t='', size=20, fill='#fff', color=INK, weight='normal'):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" stroke="{INK}" stroke-width="3" fill="{fill}"/>' + (label(x, y, t, size, color=color, weight=weight) if t != '' else '')


def edge_pts(x1, y1, x2, y2, r1, r2):
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    return (x1 + ux * r1, y1 + uy * r1), (x2 - ux * r2, y2 - uy * r2)


def table(x, y, headers, rows, cws, ch=40, size=18, title=None):
    b = ''
    if title:
        b += label(x, y - 22, title, 20, 'start', weight='bold')
    cx = x
    for j, hd in enumerate(headers):
        b += box(cx + cws[j] / 2, y + ch / 2, cws[j], ch, hd, size, fill='#e8eef7', weight='bold')
        cx += cws[j]
    for i, row in enumerate(rows):
        cx = x
        for j, v in enumerate(row):
            b += box(cx + cws[j] / 2, y + ch * (i + 1.5), cws[j], ch, v, size)
            cx += cws[j]
    return b


def letter(x, y, t, size=24):
    return label(x, y, t, size, color=RED, weight='bold')


# =====================================================================  AI
# Neural network: 3 inputs, 4 hidden, 2 outputs; columns lettered A, B, C
L = [(130, 3), (320, 4), (510, 2)]
pos = [[(x, 190 + (i - (n - 1) / 2) * 80) for i in range(n)] for x, n in L]
b = ''
for a, c in zip(pos, pos[1:]):
    for p in a:
        for q in c:
            (s, t) = edge_pts(*p, *q, 24, 24)
            b += line(*s, *t, 1.8)
for col in pos:
    for p in col:
        b += circ(*p, 24)
for (x, _), t in zip(L, 'ABC'):
    b += letter(x, 375, t, 28)
svg('ai-neural-net', 640, 400, b)

# Decision tree that sorts fruit
b = ''
Q = {'r': (350, 50, 'Colour red?'), 'd': (180, 170, 'Diameter > 5 cm?'), 'y': (530, 170, 'Colour yellow?')}
LV = {'ap': (90, 300, 'Apple'), 'ch': (270, 300, 'Cherry'), 'ba': (440, 300, 'Banana'), 'gr': (620, 300, 'Grape')}
for a, c, lab in [('r', 'd', 'Yes'), ('r', 'y', 'No')]:
    (x1, y1, _), (x2, y2, _) = Q[a], Q[c]
    b += arrow([(x1, y1 + 24), (x2, y2 - 24)])
    b += label((x1 + x2) / 2 + (-30 if lab == 'Yes' else 30), (y1 + y2) / 2 - 4, lab, 18, color=RED, weight='bold')
for a, c, lab in [('d', 'ap', 'Yes'), ('d', 'ch', 'No'), ('y', 'ba', 'Yes'), ('y', 'gr', 'No')]:
    (x1, y1, _), (x2, y2, _) = Q[a], LV[c]
    b += arrow([(x1, y1 + 24), (x2, y2 - 22)])
    b += label((x1 + x2) / 2 + (-30 if lab == 'Yes' else 30), (y1 + y2) / 2 - 4, lab, 18, color=RED, weight='bold')
for x, y, t in Q.values():
    b += box(x, y, tw(t, 20) + 30, 48, t, 20, rx=10)
for x, y, t in LV.values():
    b += box(x, y, 120, 44, t, 20, fill='#e8eef7')
svg('ai-decision-tree', 710, 340, b)

# k-means: three clusters, red crosses for the centres
import random
random.seed(7)
b = axes(60, 30, 560, 330, '', '') + label(630, 385, 'x1', 20, 'end') + label(75, 25, 'x2', 20, 'start')
clusters = [((170, 110), 'o'), ((470, 120), 't'), ((330, 290), 's')]
for (cx, cy), m in clusters:
    for _ in range(9):
        x, y = cx + random.uniform(-55, 55), cy + random.uniform(-40, 40)
        if m == 'o':
            b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{BLUE}"/>'
        elif m == 't':
            b += f'<path d="M{x:.1f},{y-9:.1f} L{x+9:.1f},{y+7:.1f} L{x-9:.1f},{y+7:.1f} Z" fill="{INK}"/>'
        else:
            b += f'<rect x="{x-7:.1f}" y="{y-7:.1f}" width="14" height="14" fill="none" stroke="{BLUE}" stroke-width="3"/>'
    b += line(cx - 14, cy - 14, cx + 14, cy + 14, 5, RED) + line(cx - 14, cy + 14, cx + 14, cy - 14, 5, RED)
svg('ai-kmeans', 660, 400, b)

# Elbow plot
inertia = [100, 55, 22, 18, 15, 13, 12, 11]
X0, Y0, PW, PH = 90, 30, 540, 300
b = axes(X0, Y0, PW, PH, '', '') + label(X0 + PW + 22, Y0 + PH, 'k', 20, 'start', weight='bold') + label(X0 + 16, Y0 - 6, 'Inertia', 20, 'start', weight='bold')
pts = [(X0 + 60 * k, Y0 + PH - v * 2.8) for k, v in zip(range(1, 9), inertia)]
b += curve(pts, BLUE)
for (x, y), k in zip(pts, range(1, 9)):
    b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{BLUE}"/>' + line(x, Y0 + PH, x, Y0 + PH + 8, 2) + label(x, Y0 + PH + 26, k, 18)
for v in (0, 50, 100):
    yy = Y0 + PH - v * 2.8
    b += line(X0 - 8, yy, X0, yy, 2) + label(X0 - 14, yy, v, 18, 'end')
svg('ai-elbow', 680, 375, b)

# Confusion matrix
TP, FN, FP, TN = 40, 10, 20, 30
b = label(400, 28, 'Predicted', 20, weight='bold')
b += label(40, 215, 'Actual', 20, weight='bold').replace('<text ', '<text transform="rotate(-90 40 215)" ')
b += label(310, 70, 'Positive', 20) + label(490, 70, 'Negative', 20)
b += label(195, 150, 'Positive', 20, 'end') + label(195, 280, 'Negative', 20, 'end')
for (cx, cy, v, f) in [(310, 150, TP, SHADE), (490, 150, FN, '#fff'), (310, 280, FP, '#fff'), (490, 280, TN, SHADE)]:
    b += box(cx, cy, 180, 130, str(v), 34, fill=f, weight='bold')
svg('ai-confusion', 620, 370, b)


# Activation functions in three panels
def panel(ox, f, lo, hi, tag):
    w, h = 200, 220
    yl = lambda v: 30 + h / 2 - v * 90 / 1.0  # 1 unit = 90 px, y=0 in the middle
    s = f'<rect x="{ox}" y="30" width="{w}" height="{h}" fill="none" stroke="{INK}" stroke-width="2"/>'
    s += line(ox, yl(0), ox + w, yl(0), 1.5, '#888') + line(ox + w / 2, 30, ox + w / 2, 30 + h, 1.5, '#888')
    for v in (1, -1):
        s += line(ox, yl(v), ox + w, yl(v), 1.5, '#888', '5 5')
        s += label(ox - 8, yl(v), str(v).replace('-', '−'), 18, 'end')
    s += label(ox - 8, yl(0), '0', 18, 'end')
    pts = []
    for i in range(101):
        xv = -4 + 8 * i / 100
        yv = max(-1.2, min(1.2, f(xv)))
        pts.append((ox + w * i / 100, yl(yv)))
    s += curve(pts, RED, 4)
    s += letter(ox + w / 2, 285, tag, 28)
    return s


b = panel(50, lambda x: 1 / (1 + math.exp(-x)), 0, 1, 'A')
b += panel(300, lambda x: max(0.0, x) * 0.3, 0, 1, 'B')
b += panel(550, math.tanh, -1, 1, 'C')
svg('ai-activations', 780, 310, b)

# Search tree for BFS / DFS
N = {'S': (340, 45), 'P': (190, 145), 'K': (490, 145), 'M': (110, 250), 'A': (270, 250), 'R': (490, 250), 'T': (110, 350)}
E = [('S', 'P'), ('S', 'K'), ('P', 'M'), ('P', 'A'), ('K', 'R'), ('M', 'T')]
b = ''.join(line(*edge_pts(*N[a], *N[c], 28, 28)[0], *edge_pts(*N[a], *N[c], 28, 28)[1]) for a, c in E)
b += ''.join(circ(x, y, 28, t, 24, weight='bold') for t, (x, y) in N.items())
svg('ai-search-tree', 600, 400, b)

# =====================================================================  OS
# Five-state process model with lettered states
ST = {'A': (110, 70), 'E': (610, 70), 'B': (220, 210), 'C': (500, 210), 'D': (360, 350)}
b = ''
b += arrow([(150, 98), (198, 178)])                    # A -> B
b += arrow([(285, 196), (435, 196)])                   # B -> C
b += arrow([(435, 226), (285, 226)])                   # C -> B
b += arrow([(540, 180), (582, 100)])                   # C -> E
b += arrow([(470, 240), (400, 320)])                   # C -> D
b += arrow([(318, 322), (252, 240)])                   # D -> B
for t, (x, y) in ST.items():
    b += f'<ellipse cx="{x}" cy="{y}" rx="66" ry="32" stroke="{INK}" stroke-width="3" fill="#fff"/>' + letter(x, y, t, 28)
svg('os-process-states', 720, 400, b)

# Round-robin Gantt chart, quantum 2: P1 = 6, P2 = 4, P3 = 2, all arrive at 0
bursts = {'P1': 6, 'P2': 4, 'P3': 2}
q, t, rem, order, gantt = 2, 0, dict(bursts), ['P1', 'P2', 'P3'], []
while order:
    p = order.pop(0)
    run = min(q, rem[p])
    gantt.append((p, t, t + run))
    t += run
    rem[p] -= run
    if rem[p]:
        order.append(p)
RR_FINISH = {p: e for p, s, e in gantt}
U = 52
b = ''
for p, s, e in gantt:
    b += box(40 + U * (s + (e - s) / 2), 90, U * (e - s), 70, p, 22, fill=SHADE if p == 'P1' else '#fff', weight='bold')
ticks = sorted({s for _, s, _ in gantt} | {e for _, _, e in gantt})
for v in ticks:
    b += label(40 + U * v, 150, v, 20)
svg('os-gantt-rr', 704, 180, b)

# Job table for FCFS / SJF / SRTF questions
JOBS = [('P1', 0, 6), ('P2', 1, 4), ('P3', 2, 2)]
b = table(110, 40, ['Process', 'Arrival (ms)', 'Burst (ms)'], [(p, a, c) for p, a, c in JOBS], [140, 160, 160], 48, 20)
svg('os-sched-table', 680, 240, b)

# Resource-allocation graph with a cycle
P = {'P1': (160, 100), 'P2': (480, 320)}
R = {'R1': (480, 100), 'R2': (160, 320)}
b = ''
b += arrow([(440, 100), (192, 100)])     # R1 -> P1 (assignment)
b += arrow([(160, 132), (160, 280)])     # P1 -> R2 (request)
b += arrow([(200, 320), (448, 320)])     # R2 -> P2 (assignment)
b += arrow([(480, 288), (480, 140)])     # P2 -> R1 (request)
for t, (x, y) in P.items():
    b += circ(x, y, 32, t, 22, weight='bold')
for t, (x, y) in R.items():
    b += box(x, y, 80, 80, '', fill='#e8eef7') + f'<circle cx="{x}" cy="{y+14}" r="7" fill="{INK}"/>' + label(x, y - 18, t, 20, weight='bold')
svg('os-rag', 640, 420, b)

# Page table with 1 KB pages
FRAMES = [5, 2, 7, 0]
PAGE = 1024
b = label(170, 30, 'Page table', 22, weight='bold') + label(390, 160, 'Page size\n= 1 KB\n(1024 bytes)', 22)
b += table(80, 60, ['Page', 'Frame'], [(i, f) for i, f in enumerate(FRAMES)], [90, 90], 50, 22)
svg('os-page-table', 520, 330, b)

# =====================================================================  Software engineering
# UML relationship ends A..E
b = ''
for i, t in enumerate('ABCDE'):
    y = 50 + 78 * i
    x1, x2 = 110, 560
    b += letter(60, y, t, 28)
    if t == 'A':      # generalisation: solid + hollow triangle
        b += line(x1, y, x2 - 26, y) + f'<path d="M{x2-26},{y-16} L{x2},{y} L{x2-26},{y+16} Z" {FILL}/>'
    elif t == 'B':    # composition: solid + filled diamond
        b += line(x1, y, x2 - 44, y) + f'<path d="M{x2-44},{y} L{x2-22},{y-13} L{x2},{y} L{x2-22},{y+13} Z" stroke="{INK}" stroke-width="3" fill="{INK}"/>'
    elif t == 'C':    # aggregation: solid + hollow diamond
        b += line(x1, y, x2 - 44, y) + f'<path d="M{x2-44},{y} L{x2-22},{y-13} L{x2},{y} L{x2-22},{y+13} Z" {FILL}/>'
    elif t == 'D':    # dependency: dashed + open arrow
        b += line(x1, y, x2, y, 3, INK, '12 9') + f'<path d="M{x2-22},{y-14} L{x2},{y} L{x2-22},{y+14}" {S}/>'
    else:             # realisation: dashed + hollow triangle
        b += line(x1, y, x2 - 26, y, 3, INK, '12 9') + f'<path d="M{x2-26},{y-16} L{x2},{y} L{x2-26},{y+16} Z" {FILL}/>'
svg('softeng-uml-arrows', 620, 410, b)

# UML class box
b = ''
x0, w = 170, 340
rows = [('Account', 60, True), ('- balance: double\n# owner: String', 90, False), ('+ deposit(x: double)\n+ getBalance(): double', 90, False)]
y = 20
for t, h, bold in rows:
    b += f'<rect x="{x0}" y="{y}" width="{w}" height="{h}" {FILL}/>'
    if bold:
        b += label(x0 + w / 2, y + h / 2, t, 24, weight='bold')
    else:
        b += label(x0 + 20, y + h / 2, t, 20, 'start', mono=True)
    y += h
svg('softeng-class-box', 680, 280, b)

# V-model, test phases lettered
LEFT = ['Requirements', 'System design', 'Architecture\ndesign', 'Module design']
b = ''
LX = [130, 175, 220, 265]
RX = [610, 565, 520, 475]
YS = [50, 130, 210, 290]
RL = ['D', 'C', 'B', 'A']
for i in range(4):
    b += line(LX[i] + 95, YS[i], RX[i] - 95, YS[i], 2, '#888', '6 6')
for i in range(3):
    b += arrow([(LX[i] + 20, YS[i] + 26), (LX[i + 1] + 10, YS[i + 1] - 26)])
    b += arrow([(RX[i + 1] + 10, YS[i + 1] - 26), (RX[i] + 20, YS[i] + 26)])
b += arrow([(LX[3] + 30, YS[3] + 26), (340, 345)]) + arrow([(400, 345), (RX[3] - 30, YS[3] + 26)])
for i in range(4):
    b += box(LX[i], YS[i], 190, 52, LEFT[i], 19 if '\n' in LEFT[i] else 20)
    b += box(RX[i], YS[i], 190, 52, fill='#e8eef7') + letter(RX[i], YS[i], RL[i], 26)
b += box(370, 370, 150, 48, 'Coding', 20, fill=SHADE)
svg('softeng-v-model', 740, 410, b)

# Waterfall stairs
WF = ['Requirements', 'Design', 'C', 'Testing', 'E']
b = ''
for i, t in enumerate(WF):
    x, y = 115 + i * 125, 45 + i * 75
    if i < 4:
        b += arrow([(x + 85, y), (x + 105, y), (x + 105, y + 75 - 27)])
    if t in 'CE':
        b += box(x, y, 170, 54, fill='#e8eef7', rx=8) + letter(x, y, t, 26)
    else:
        b += box(x, y, 170, 54, t, 20, rx=8)
svg('softeng-waterfall', 720, 390, b)

# Sequence diagram with lettered parts
OBJ = {'Client': 120, 'Server': 340, 'Database': 560}
b = ''
for t, x in OBJ.items():
    b += box(x, 40, 150, 48, t, 20, weight='bold') + line(x, 64, x, 380, 2.5, INK, '8 7')
b += box(340, 190, 18, 170, fill='#e8eef7', sw=2.5) + box(560, 200, 18, 70, fill='#e8eef7', sw=2.5)
b += arrow([(120, 115), (331, 115)]) + label(225, 98, 'request()', 18, mono=True)
b += arrow([(349, 175), (551, 175)]) + label(450, 158, 'query()', 18, mono=True)
b += f'<path d="M551,230 L349,230" stroke="{INK}" stroke-width="3" stroke-dasharray="10 7" fill="none" marker-end="url(#ah)"/>' + label(450, 213, 'rows', 18, mono=True)
b += f'<path d="M331,270 L120,270" stroke="{INK}" stroke-width="3" stroke-dasharray="10 7" fill="none" marker-end="url(#ah)"/>' + label(225, 253, 'response', 18, mono=True)
# letter pointers
b += letter(40, 340, 'A') + arrow([(55, 340), (112, 340)], RED)
b += letter(420, 330, 'B') + arrow([(408, 322), (354, 260)], RED)
b += letter(240, 315, 'C') + arrow([(240, 300), (240, 278)], RED)
svg('softeng-sequence', 680, 400, b)

# Control-flow graph for cyclomatic complexity
CN = {1: (300, 35), 2: (300, 107), 3: (190, 182), 4: (410, 182), 5: (300, 257), 6: (300, 329), 7: (300, 401)}
CE = [(1, 2), (2, 3), (2, 4), (3, 5), (4, 5), (5, 6), (6, 7)]
b = ''
for a, c in CE:
    s, e = edge_pts(*CN[a], *CN[c], 26, 26)
    b += arrow([s, e])
b += arrow([(274, 329), (120, 329), (120, 107), (274, 107)])     # loop 6 -> 2
b += ''.join(circ(x, y, 26, n, 22, weight='bold') for n, (x, y) in CN.items())
svg('softeng-cfg', 520, 435, b)
CFG_V = (len(CE) + 1) - len(CN) + 2

# =====================================================================  Databases
# Crow's foot line ends A..D
b = ''
for i, t in enumerate('ABCD'):
    y = 55 + 85 * i
    x2 = 540
    b += letter(60, y, t, 28) + f'<rect x="{x2}" y="{y-30}" width="70" height="60" {FILL}/>' + line(110, y, x2, y)
    if t == 'A':      # exactly one
        b += line(x2 - 22, y - 16, x2 - 22, y + 16) + line(x2 - 38, y - 16, x2 - 38, y + 16)
    elif t == 'B':    # zero or one
        b += line(x2 - 22, y - 16, x2 - 22, y + 16) + circ(x2 - 50, y, 11)
    elif t == 'C':    # one or many
        b += line(x2 - 26, y, x2, y - 18) + line(x2 - 26, y, x2, y + 18) + line(x2 - 36, y - 16, x2 - 36, y + 16)
    else:             # zero or many
        b += line(x2 - 26, y, x2, y - 18) + line(x2 - 26, y, x2, y + 18) + circ(x2 - 46, y, 11)
svg('databases-crows-foot', 660, 370, b)

# Two tables for join row counts
STU = [(1, 'Ali', '1'), (2, 'Sara', '2'), (3, 'Omar', '2'), (4, 'Lina', 'NULL'), (5, 'Huda', '4')]
DEP = [(1, 'Maths'), (2, 'Physics'), (3, 'Chemistry')]
b = table(30, 50, ['id', 'name', 'dept_id'], STU, [60, 110, 110], 40, 19, 'Students')
b += table(420, 50, ['dept_id', 'dname'], DEP, [110, 150], 40, 19, 'Depts')
svg('databases-join-tables', 720, 300, b)
dids = {d for d, _ in DEP}
inner = sum(1 for _, _, d in STU if d != 'NULL' and int(d) in dids)
left = inner + sum(1 for _, _, d in STU if d == 'NULL' or int(d) not in dids)
used = {int(d) for _, _, d in STU if d != 'NULL'}
right = inner + sum(1 for d, _ in DEP if d not in used)
full = left + sum(1 for d, _ in DEP if d not in used)
cross = len(STU) * len(DEP)

# Table that breaks 1NF
b = table(40, 50, ['cust_id', 'name', 'phone'], [(1, 'Ali', '555-0101, 555-0102'), (2, 'Sara', '555-0199'), (3, 'Omar', '555-0123, 555-0145')], [110, 110, 260], 44, 20, 'Customers')
svg('databases-1nf', 560, 240, b)

# Sales table for GROUP BY / HAVING
SALES = [(1, 'East', 40), (2, 'West', 25), (3, 'East', 15), (4, 'North', 30), (5, 'West', 10), (6, 'East', 20)]
b = table(40, 50, ['id', 'region', 'amount'], SALES, [70, 130, 120], 40, 20, 'Sales')
svg('databases-sales', 380, 350, b)
sums = {}
for _, r, a in SALES:
    sums[r] = sums.get(r, 0) + a
having = sorted(r for r, s in sums.items() if s > 30)

# =====================================================================  Networks
# OSI stack lettered A (top) .. G (bottom)
b = label(310, 26, 'OSI model', 22, weight='bold')
for i, t in enumerate('ABCDEFG'):
    y = 75 + 50 * i
    b += box(310, y, 300, 44, fill='#e8eef7' if i % 2 else '#fff') + letter(310, y, t, 26)
b += label(500, 75, 'top', 18, 'start') + label(500, 375, 'bottom', 18, 'start')
svg('networks-osi', 620, 410, b)

# TCP three-way handshake
b = label(150, 30, 'Client', 22, weight='bold') + label(490, 30, 'Server', 22, weight='bold')
b += line(150, 50, 150, 360) + line(490, 50, 490, 360)
b += arrow([(150, 80), (490, 150)]) + letter(320, 92, 'A')
b += arrow([(490, 170), (150, 240)]) + letter(320, 182, 'B')
b += arrow([(150, 260), (490, 330)]) + letter(320, 272, 'C')
b += label(140, 360, 'time ↓', 18, 'end')
svg('networks-handshake', 640, 380, b)

# Router with two subnets
import ipaddress
LAN1 = ipaddress.ip_network('192.168.10.0/26')
LAN2 = ipaddress.ip_network('192.168.10.64/27')
b = circ(360, 90, 44, 'Router', 18, fill='#e8eef7', weight='bold')
b += line(325, 116, 180, 220) + line(395, 116, 540, 220)
b += box(180, 245, 150, 50, 'Switch', 20) + box(540, 245, 150, 50, 'Switch', 20)
b += label(180, 300, 'LAN 1', 22, weight='bold') + label(180, 332, str(LAN1), 22, color=BLUE)
b += label(540, 300, 'LAN 2', 22, weight='bold') + label(540, 332, str(LAN2), 22, color=BLUE)
svg('networks-subnets', 720, 370, b)
lan1_hosts = LAN1.num_addresses - 2
lan1_bcast = LAN1.broadcast_address
lan2_last = LAN2.broadcast_address - 1

# Encapsulated Ethernet frame
b = ''
parts = [('A', 140), ('B', 120), ('C', 120), ('Data', 200), ('FCS', 80)]
x = 30
for t, w in parts:
    b += box(x + w / 2, 80, w, 70, fill='#e8eef7' if len(t) == 1 else '#fff')
    b += letter(x + w / 2, 80, t, 26) if len(t) == 1 else label(x + w / 2, 80, t, 22)
    x += w
b += label(30, 150, '← start of frame', 18, 'start') + label(690, 150, 'end of frame →', 18, 'end')
svg('networks-frame', 720, 180, b)

# =====================================================================  Discrete
# Graph with degrees
GV = {'A': (90, 200), 'B': (250, 70), 'C': (250, 330), 'D': (470, 70), 'E': (470, 330)}
GE = [('A', 'B'), ('A', 'C'), ('B', 'C'), ('B', 'D'), ('C', 'D'), ('C', 'E'), ('D', 'E')]
b = ''
for a, c in GE:
    s, e = edge_pts(*GV[a], *GV[c], 26, 26)
    b += line(*s, *e)
b += ''.join(circ(x, y, 26, t, 22, weight='bold') for t, (x, y) in GV.items())
svg('discrete-graph', 560, 400, b)
deg = {v: sum(v in e for e in GE) for v in GV}
odd = sorted(v for v, d in deg.items() if d % 2)

# Truth table with two unknown columns X and Y
TT = [('T', 'T'), ('T', 'F'), ('F', 'T'), ('F', 'F')]
imp = lambda p, q: 'F' if (p, q) == ('T', 'F') else 'T'
bic = lambda p, q: 'T' if p == q else 'F'
b = table(90, 30, ['p', 'q', 'X', 'Y'], [(p, q, imp(p, q), bic(p, q)) for p, q in TT], [80, 80, 90, 90], 50, 22)
svg('discrete-truth-table', 520, 300, b)

# Three-set Venn diagram with counts
VC = {'A': (270, 170), 'B': (390, 170), 'C': (330, 275)}
CNT = {'a': 5, 'b': 4, 'c': 6, 'ab': 2, 'ac': 3, 'bc': 1, 'abc': 2}
b = f'<rect x="80" y="20" width="500" height="390" fill="none" stroke="{INK}" stroke-width="3"/>' + label(102, 44, 'U', 20)
for t, (x, y) in VC.items():
    b += f'<circle cx="{x}" cy="{y}" r="115" fill="none" stroke="{INK}" stroke-width="3"/>'
b += letter(165, 70, 'A') + letter(495, 70, 'B') + letter(462, 345, 'C')
RP = {'a': (220, 145), 'b': (440, 145), 'c': (330, 330), 'ab': (330, 120), 'ac': (262, 248), 'bc': (398, 248), 'abc': (330, 205)}
for k, (x, y) in RP.items():
    b += label(x, y, CNT[k], 26, weight='bold', color=BLUE)
svg('discrete-venn3', 660, 430, b)
nA = sum(v for k, v in CNT.items() if 'a' in k)
nAB = sum(v for k, v in CNT.items() if 'a' in k and 'b' in k)
nAuB = sum(v for k, v in CNT.items() if 'a' in k or 'b' in k)

# Relation digraph on {a, b, c}
RV = {'a': (130, 300), 'b': (320, 90), 'c': (510, 300)}
b = ''
for (u, v) in [('a', 'b'), ('b', 'c')]:
    s, e = edge_pts(*RV[u], *RV[v], 30, 30)
    b += arrow([s, e])
for t, (x, y) in RV.items():
    b += f'<path d="M{x-14},{y+26} C{x-40},{y+90} {x+40},{y+90} {x+14},{y+26}" {S} marker-end="url(#ah)"/>'
b += ''.join(circ(x, y, 30, t, 24, weight='bold') for t, (x, y) in RV.items())
svg('discrete-relation', 640, 400, b)

# Hasse diagram of the divisors of 12, top missing
HV = {'1': (300, 360), '2': (200, 260), '3': (400, 260), '4': (130, 160), '6': (330, 160), '?': (230, 55)}
HE = [('1', '2'), ('1', '3'), ('2', '4'), ('2', '6'), ('3', '6'), ('4', '?'), ('6', '?')]
b = ''
for a, c in HE:
    s, e = edge_pts(*HV[a], *HV[c], 28, 28)
    b += line(*s, *e)
b += ''.join(circ(x, y, 28, t, 24, weight='bold', color=RED if t == '?' else INK) for t, (x, y) in HV.items())
svg('discrete-hasse', 520, 400, b)

# =====================================================================  Cyber
# Caesar cipher wheel, shift 5 (outer plain, inner cipher)
SHIFT = 5
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
cx, cy = 230, 230
b = circ(cx, cy, 210) + circ(cx, cy, 165, fill='#e8eef7') + circ(cx, cy, 120)
for i, ch in enumerate(AZ):
    ang = -math.pi / 2 + 2 * math.pi * i / 26
    a0 = ang - math.pi / 26
    b += line(cx + 120 * math.cos(a0), cy + 120 * math.sin(a0), cx + 210 * math.cos(a0), cy + 210 * math.sin(a0), 1.5)
    b += label(cx + 188 * math.cos(ang), cy + 188 * math.sin(ang), ch, 20, weight='bold')
    b += label(cx + 142 * math.cos(ang), cy + 142 * math.sin(ang), AZ[(i + SHIFT) % 26], 20, weight='bold', color=RED)
b += label(cx, cy - 22, 'outer: plain', 20) + label(cx, cy + 14, 'inner: cipher', 20, color=RED)
svg('cyber-caesar-wheel', 460, 460, b)
enc = lambda s: ''.join(AZ[(AZ.index(c) + SHIFT) % 26] for c in s)
dec = lambda s: ''.join(AZ[(AZ.index(c) - SHIFT) % 26] for c in s)


# Firewall and DMZ
def wall(x, y, w=60, h=80):
    s = f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" stroke="{INK}" stroke-width="3" fill="#f6d3cf"/>'
    for r in range(1, 4):
        s += line(x - w / 2, y - h / 2 + r * h / 4, x + w / 2, y - h / 2 + r * h / 4, 2)
    for r in range(4):
        off = 0 if r % 2 else w / 2
        xx = x - w / 2 + (w / 4 if r % 2 else w / 2)
        s += line(xx, y - h / 2 + r * h / 4, xx, y - h / 2 + (r + 1) * h / 4, 2)
        if r % 2:
            s += line(xx + w / 2, y - h / 2 + r * h / 4, xx + w / 2, y - h / 2 + (r + 1) * h / 4, 2)
    return s


cloud = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="3"/>' for x, y, r in [(60, 200, 34), (95, 175, 38), (130, 205, 32), (95, 225, 30)])
cloud += ''.join(f'<circle cx="{x}" cy="{y}" r="{r - 3}" fill="#fff"/>' for x, y, r in [(60, 200, 34), (95, 175, 38), (130, 205, 32), (95, 225, 30)])
b = cloud + label(95, 200, 'Internet', 18, weight='bold')
b += line(165, 200, 210, 200) + wall(240, 200) + line(270, 200, 300, 200)
b += box(385, 200, 170, 200, fill='#e8eef7', dash='10 7') + box(385, 160, 130, 44, 'Web server', 18) + box(385, 240, 130, 44, 'Mail server', 18)
b += line(470, 200, 505, 200) + wall(535, 200) + line(565, 200, 590, 200)
b += box(655, 200, 130, 120, 'Internal\nnetwork', 20)
b += letter(240, 130, 'A') + letter(385, 80, 'B')
svg('cyber-dmz', 740, 330, b)

# Public-key encryption flow with lettered keys
b = box(70, 100, 120, 50, 'Sender', 20, rx=8) + arrow([(130, 100), (175, 100)])
b += box(245, 100, 140, 54, 'Encrypt', 20, fill='#e8eef7') + arrow([(315, 100), (355, 100)])
b += box(425, 100, 140, 50, 'Ciphertext', 18, fill=SHADE) + arrow([(495, 100), (535, 100)])
b += box(605, 100, 140, 54, 'Decrypt', 20, fill='#e8eef7') + arrow([(605, 127), (605, 170)])
b += box(605, 195, 120, 50, 'Receiver', 20, rx=8)
b += circ(245, 225, 20, '', fill='#fff') + line(265, 225, 300, 225, 5) + line(290, 225, 290, 238, 5) + letter(325, 225, 'A')
b += arrow([(245, 205), (245, 131)])
b += circ(560, 30, 20) + line(580, 30, 615, 30, 5) + line(605, 30, 605, 43, 5) + letter(640, 30, 'B')
b += arrow([(605, 52), (605, 69)])
svg('cyber-public-key', 700, 260, b)

# Digital signature flow
b = box(80, 110, 130, 50, 'Message', 20, rx=8) + arrow([(145, 110), (190, 110)])
b += box(250, 110, 110, 60, fill='#e8eef7') + letter(250, 110, 'X', 26) + arrow([(305, 110), (345, 110)])
b += box(410, 110, 120, 50, 'Digest', 20, fill=SHADE) + arrow([(470, 110), (515, 110)])
b += box(590, 110, 140, 60, 'Encrypt', 20, fill='#e8eef7') + arrow([(590, 140), (590, 190)])
b += box(590, 215, 150, 50, 'Signature', 20, rx=8)
b += circ(400, 215, 20) + line(420, 215, 455, 215, 5) + line(445, 215, 445, 228, 5) + letter(400, 178, 'Y')
b += arrow([(462, 205), (545, 143)])
svg('cyber-signature', 700, 260, b)

# CIA triad with the third goal missing
b = f'<path d="M330,50 L560,340 L100,340 Z" stroke="{INK}" stroke-width="3" fill="#e8eef7"/>'
b += box(330, 50, 220, 50, 'Confidentiality', 20) + box(100, 340, 150, 50, 'Integrity', 20) + box(560, 340, 150, 50, fill='#fff') + letter(560, 340, '?', 28)
b += label(330, 240, 'Security goals', 20, weight='bold')
svg('cyber-cia', 680, 390, b)

# ---------------------------------------------------------------------  answers computed from the drawings
if __name__ == '__main__':
    wts = sum(a[1] * c[1] for a, c in zip(L, L[1:]))
    print('NN weights', wts)
    prec, rec = TP / (TP + FP), TP / (TP + FN)
    print('acc', (TP + TN) / (TP + TN + FP + FN), 'prec', prec, 'rec', rec, 'f1', 2 * prec * rec / (prec + rec))
    print('RR gantt', gantt, 'avg TAT', sum(RR_FINISH.values()) / 3, 'P3 wait', RR_FINISH['P3'] - 2)
    # FCFS / SJF / SRTF on JOBS
    t, w = 0, []
    for p, a, c in JOBS:
        t = max(t, a); w.append(t - a); t += c
    print('FCFS avg wait', sum(w) / 3)
    t, done_, w, left_ = 0, set(), {}, list(JOBS)
    while left_:
        ready = [j for j in left_ if j[1] <= t] or [min(left_, key=lambda j: j[1])]
        j = min(ready, key=lambda j: (j[2], j[1]))
        t = max(t, j[1]); w[j[0]] = t - j[1]; t += j[2]; left_.remove(j)
    print('SJF avg wait', sum(w.values()) / 3)
    rem = {p: c for p, a, c in JOBS}; arr = {p: a for p, a, c in JOBS}; fin = {}; t = 0
    while rem:
        ready = [p for p in rem if arr[p] <= t]
        p = min(ready, key=lambda p: (rem[p], arr[p]))
        rem[p] -= 1; t += 1
        if not rem[p]:
            del rem[p]; fin[p] = t
    print('SRTF avg wait', sum(fin[p] - a - c for p, a, c in JOBS) / 3)
    print('VA 2100 ->', FRAMES[2100 // PAGE] * PAGE + 2100 % PAGE, ' VA 1500 page', 1500 // PAGE)
    print('CFG V', CFG_V)
    print('joins inner/left/right/full/cross', inner, left, right, full, cross)
    print('sales sums', sums, 'having>30', having)
    print('LAN1 hosts', lan1_hosts, 'bcast', lan1_bcast, 'LAN2 last', lan2_last)
    print('degrees', deg, 'sum', sum(deg.values()), 'odd', odd)
    print('venn |A|', nA, '|A∩B|', nAB, '|A∪B|', nAuB)
    print('caesar CAT', enc('CAT'), 'MJQQT', dec('MJQQT'))
    done('cces')
