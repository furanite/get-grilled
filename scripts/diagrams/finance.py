import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from diagram_kit import *  # noqa

# Finance group: econ, acct, corpfin, invest, personalfin, banking, islamicfin.
GREY = '#bbb'
YEL = '#fde9a8'


def rect(x, y, w, h, fill='#fff', sw=3, color=INK, rx=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" stroke="{color}" stroke-width="{sw}" fill="{fill}"/>'


def box(cx, cy, w, h, text, size=20, fill='#fff', weight='normal', rx=8):
    return rect(cx - w / 2, cy - h / 2, w, h, fill, rx=rx) + label(cx, cy, text, size, weight=weight)


def dot(x, y, r=7, color=RED, fill=None):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill or color}" stroke="{color}" stroke-width="2.5"/>'


class Plot:
    """Axes with numeric ticks and an optional light grid. Data -> pixel via .p(x, y)."""

    def __init__(self, x0, y0, w, h, xmax, ymax, xstep, ystep, xl='', yl='', xmin=0, ymin=0,
                 xlab_every=1, ylab_every=1, xfmt=str, yfmt=str, grid=True, gstep=None):
        self.x0, self.y0, self.w, self.h = x0, y0, w, h
        self.xmin, self.xmax, self.ymin, self.ymax = xmin, xmax, ymin, ymax
        b = ''
        if grid:
            gx, gy = gstep or (xstep, ystep)
            v = xmin + gx
            while v <= xmax + 1e-9:
                X, _ = self.p(v, ymin)
                b += line(X, y0, X, y0 + h, 1.2, GREY)
                v += gx
            v = ymin + gy
            while v <= ymax + 1e-9:
                _, Y = self.p(xmin, v)
                b += line(x0, Y, x0 + w, Y, 1.2, GREY)
                v += gy
        i, v = 0, xmin
        while v <= xmax + 1e-9:
            X, _ = self.p(v, ymin)
            b += line(X, y0 + h, X, y0 + h + 7, 2.5)
            if i % xlab_every == 0:
                b += label(X, y0 + h + 22, xfmt(v), 18)
            v += xstep
            i += 1
        i, v = 0, ymin
        while v <= ymax + 1e-9:
            _, Y = self.p(xmin, v)
            b += line(x0 - 7, Y, x0, Y, 2.5)
            if i % ylab_every == 0:
                b += label(x0 - 12, Y, yfmt(v), 18, 'end')
            v += ystep
            i += 1
        b += (f'<path d="M{x0},{y0+h} H{x0+w+14}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
              f'<path d="M{x0},{y0+h} V{y0-14}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>')
        if xl:
            b += label(x0 + w / 2, y0 + h + 50, xl, 20)
        if yl:
            b += label(x0 - 4, y0 - 26, yl, 20, 'start')
        self.body = b

    def p(self, x, y):
        return (self.x0 + (x - self.xmin) / (self.xmax - self.xmin) * self.w,
                self.y0 + self.h - (y - self.ymin) / (self.ymax - self.ymin) * self.h)

    def seg(self, pts, color=RED, w=3.5, dash=''):
        return curve([self.p(*q) for q in pts], color, w, dash)


def bare_axes(x0, y0, w, h, xl, yl, size=20):
    return (f'<path d="M{x0},{y0+h} H{x0+w+14}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
            f'<path d="M{x0},{y0+h} V{y0-14}" stroke="{INK}" stroke-width="2.5" marker-end="url(#ah)"/>'
            + label(x0 + w, y0 + h + 24, xl, size, 'end') + label(x0 + 10, y0 - 14, yl, size, 'start'))


def pie(cx, cy, r, parts, start=-90):
    """parts: [(fraction, fill, text inside, text colour)]"""
    b, a0 = '', math.radians(start)
    for frac, col, txt, tcol in parts:
        a1 = a0 + frac * 2 * math.pi
        large = 1 if frac > 0.5 else 0
        b += (f'<path d="M{cx},{cy} L{cx + r*math.cos(a0):.1f},{cy + r*math.sin(a0):.1f} '
              f'A{r},{r} 0 {large} 1 {cx + r*math.cos(a1):.1f},{cy + r*math.sin(a1):.1f} Z" fill="{col}" stroke="#fff" stroke-width="4"/>')
        am = (a0 + a1) / 2
        b += label(cx + r * 0.58 * math.cos(am), cy + r * 0.58 * math.sin(am), txt, 20, color=tcol, weight='bold')
        a0 = a1
    return b


def table(x, y, colw, rowh, rows, size=20, bold_rows=(), hi_rows=(), aligns=None):
    b = ''
    for r, row in enumerate(rows):
        cx = x
        for c, v in enumerate(row):
            fill = YEL if r in hi_rows else ('#eef2f8' if r in bold_rows else '#fff')
            b += rect(cx, y + r * rowh, colw[c], rowh, fill, 2)
            al = (aligns or ['start'] * len(row))[c]
            tx = cx + 12 if al == 'start' else (cx + colw[c] - 12 if al == 'end' else cx + colw[c] / 2)
            b += label(tx, y + r * rowh + rowh / 2, v, size, al, weight='bold' if r in bold_rows else 'normal')
            cx += colw[c]
    return b


def money(v):
    return f'{v:,.0f}'


# =====================================================================
# ECONOMICS
# =====================================================================
# Supply and demand: D: P = 90 - 2Q, S: P = 10 + 2Q -> Q* = 20, P* = 50
def sd_plot():
    return Plot(90, 50, 460, 300, 50, 100, 10, 20, 'Quantity (units)', 'Price (riyals)', gstep=(10, 10))


pl = sd_plot()
b = pl.body + pl.seg([(0, 90), (45, 0)], BLUE) + pl.seg([(0, 10), (45, 100)], RED)
x, y = pl.p(4, 82); b += label(x + 14, y - 20, 'A', 24, 'start', BLUE, 'bold')
x, y = pl.p(42, 94); b += label(x + 18, y + 2, 'B', 24, 'start', RED, 'bold')
svg('econ-supply-demand', 600, 430, b)

pl = sd_plot()
b = pl.body + pl.seg([(0, 90), (45, 0)], BLUE) + pl.seg([(0, 10), (45, 100)], RED)
x, y = pl.p(45, 0); b += label(x + 6, y - 20, 'D', 22, 'start', BLUE, 'bold')
x, y = pl.p(45, 100); b += label(x + 14, y + 6, 'S', 22, 'start', RED, 'bold')
b += pl.seg([(0, 30), (50, 30)], INK, 3, '12 8')
x, y = pl.p(50, 30); b += label(x - 4, y - 18, 'Legal maximum price', 18, 'end', weight='bold')
svg('econ-price-ceiling', 600, 430, b)

# Supply shifts left (no numbers)
b = bare_axes(70, 40, 440, 300, 'Quantity', 'Price')
b += curve([(100, 70), (480, 320)], BLUE)                     # D
b += curve([(110, 320), (430, 70)], RED)                      # S1
b += curve([(60 + 0, 320), (330, 70)], RED, 3.5, '12 8')      # S2 (left of S1)
b += label(490, 312, 'D', 22, 'start', BLUE, 'bold')
b += label(438, 62, 'S1', 22, 'start', RED, 'bold') + label(300, 62, 'S2', 22, 'end', RED, 'bold')
b += arrow([(372, 150), (312, 150)], RED)
svg('econ-supply-shift', 580, 400, b)

# PPF with points on, inside and outside
b = bare_axes(80, 50, 420, 300, 'Good X', 'Good Y')
ppf = [(80 + 400 * math.sin(t * math.pi / 2 / 40), 350 - 280 * math.cos(t * math.pi / 2 / 40)) for t in range(41)]
b += curve(ppf, BLUE)
pa = ppf[22]
b += dot(*pa) + label(pa[0] + 16, pa[1] - 16, 'A', 24, 'start', RED, 'bold')
b += dot(240, 260) + label(256, 260, 'B', 24, 'start', RED, 'bold')
b += dot(430, 120) + label(446, 120, 'C', 24, 'start', RED, 'bold')
svg('econ-ppf', 560, 410, b)

# PPF with numbered points for opportunity cost
PPF_PTS = {'A': (0, 90), 'B': (20, 80), 'C': (40, 60), 'D': (60, 30), 'E': (70, 0)}
pl = Plot(90, 50, 440, 300, 80, 100, 10, 20, 'Food (units)', 'Clothing (units)', gstep=(10, 10))
b = pl.body + pl.seg(list(PPF_PTS.values()), BLUE)
for k, (qx, qy) in PPF_PTS.items():
    X, Y = pl.p(qx, qy)
    b += dot(X, Y) + label(X + 14, Y - 18, k, 22, 'start', RED, 'bold')
svg('econ-ppf-cost', 590, 430, b)

# Elasticity: two panels
b = ''
for i, (name, p0, p1) in enumerate((('Panel A', (40, 15), (100, 215)), ('Panel B', (20, 120), (240, 150)))):
    ox = 60 + i * 320
    b += bare_axes(ox, 50, 240, 220, 'Q', 'P')
    b += curve([(ox + p0[0], 50 + p0[1]), (ox + p1[0], 50 + p1[1])], BLUE)
    b += label(ox + 120, 345, name, 22, weight='bold')
svg('econ-elasticity', 660, 370, b)

# Lorenz curve with areas A and B
x0, y0, s = 110, 30, 320
b = rect(x0, y0, s, s, '#fff', 2)
lor = [(x0 + s * t, y0 + s - s * (t ** 2.6)) for t in [i / 40 for i in range(41)]]
b += f'<path d="M{x0},{y0+s} L{x0+s},{y0} ' + ' '.join(f'L{px:.1f},{py:.1f}' for px, py in reversed(lor)) + f' Z" fill="{YEL}"/>'
b += line(x0, y0 + s, x0 + s, y0, 3, INK) + curve(lor, RED)
b += label(x0 + s * 0.56, y0 + s * 0.53, 'A', 28, color=INK, weight='bold')
b += label(x0 + s * 0.80, y0 + s * 0.82, 'B', 28, color=INK, weight='bold')
b += label(x0 + s / 2, y0 + s + 26, 'Share of households (%)', 20)
b += f'<text x="{x0 - 26}" y="{y0 + s/2}" font-size="20" text-anchor="middle" dominant-baseline="central" font-family="Arial,Helvetica,sans-serif" fill="{INK}" transform="rotate(-90 {x0 - 26} {y0 + s/2})">Share of income (%)</text>'
b += label(x0 + s * 0.30, y0 + s * 0.42, 'equal\nshares', 18, color=INK)
b += label(x0 + s + 12, y0 + s * 0.55, 'actual\nshares', 18, 'start', RED)
svg('econ-lorenz', 560, 400, b)

# =====================================================================
# ACCOUNTING
# =====================================================================
TA_L, TA_R = [5000, 2000, 1500], [3000, 1200]
b = label(300, 34, 'Cash', 26, weight='bold') + line(70, 62, 530, 62, 4) + line(300, 62, 300, 230, 4)
for i, v in enumerate(TA_L):
    b += label(270, 96 + i * 42, money(v), 22, 'end')
for i, v in enumerate(TA_R):
    b += label(500, 96 + i * 42, money(v), 22, 'end')
svg('acct-t-account', 600, 240, b)

BS_A = [('Cash', 12000), ('Inventory', 8000), ('Equipment', 30000)]
BS_L = [('Accounts payable', 8000), ('Long-term loan', 12000), ("Owner's equity", None)]
rows = [['Assets', '', 'Liabilities & equity', '']]
for (a, av), (l, lv) in zip(BS_A, BS_L):
    rows.append([a, money(av), l, money(lv) if lv else '?'])
rows.append(['Total', money(sum(v for _, v in BS_A)), 'Total', money(sum(v for _, v in BS_A))])
b = table(20, 20, [150, 110, 220, 110], 56, rows, 20, bold_rows=(0, 4), aligns=['start', 'end', 'start', 'end'])
svg('acct-balance-sheet', 630, 320, b)
BS_EQ = sum(v for _, v in BS_A) - sum(v for _, v in BS_L if v)
BS_CR = (12000 + 8000) / 8000

# Break-even chart: FC 20,000; VC 6/unit; price 10/unit
FC, VC, PR = 20000, 6, 10
pl = Plot(110, 50, 440, 300, 10000, 100000, 1000, 20000, 'Units sold', 'Riyals', xlab_every=2, xfmt=money,
          yfmt=lambda v: f'{v//1000:.0f}k' if v else '0', gstep=(1000, 10000))
b = pl.body + pl.seg([(0, 0), (10000, PR * 10000)], BLUE) + pl.seg([(0, FC), (10000, FC + VC * 10000)], RED)
b += pl.seg([(0, FC), (10000, FC)], INK, 3, '12 8')
X, Y = pl.p(10000, PR * 10000); b += label(X + 10, Y, 'A', 24, 'start', BLUE, 'bold')
X, Y = pl.p(10000, FC + VC * 10000); b += label(X + 10, Y, 'B', 24, 'start', RED, 'bold')
X, Y = pl.p(10000, FC); b += label(X + 10, Y, 'C', 24, 'start', INK, 'bold')
svg('acct-break-even', 620, 430, b)
BE = FC / (PR - VC)

# Depreciation: straight line vs double-declining balance, cost 10,000, salvage 2,000, 4 years
SL = [10000 - 2000 * t for t in range(5)]
DDB = [10000]
for t in range(4):
    DDB.append(max(2000, DDB[-1] * 0.5))
pl = Plot(110, 50, 420, 300, 4, 10000, 1, 2000, 'Year', 'Book value (riyals)', yfmt=money)
b = pl.body + pl.seg(list(enumerate(SL)), BLUE) + pl.seg(list(enumerate(DDB)), RED, 3.5, '12 8')
for t in range(5):
    b += dot(*pl.p(t, SL[t]), 6, BLUE) + dot(*pl.p(t, DDB[t]), 6, RED)
X, Y = pl.p(2, SL[2]); b += label(X + 14, Y - 20, 'A', 24, 'start', BLUE, 'bold')
X, Y = pl.p(3, DDB[3]); b += label(X, Y + 28, 'B', 24, 'middle', RED, 'bold')
svg('acct-depreciation', 590, 430, b)

# =====================================================================
# CORPORATE FINANCE
# =====================================================================
def timeline(name, flows, W=660, H=330, unit=''):
    n = len(flows)
    x0, x1, ym = 60, W - 60, 155
    dx = (x1 - x0) / (n - 1)
    b = line(x0 - 20, ym, x1 + 20, ym, 3)
    top = max(abs(v) for v in flows if v)
    for t, v in enumerate(flows):
        x = x0 + t * dx
        b += line(x, ym - 8, x, ym + 8, 3) + label(x, ym + 26 if v >= 0 else ym - 26, str(t), 20, color=BLUE, weight='bold')
        if v:
            L = 40 + 60 * abs(v) / top
            if v > 0:
                b += arrow([(x, ym - 14), (x, ym - 14 - L)], BLUE) + label(x, ym - 34 - L, f'+{money(v)}', 22, color=BLUE, weight='bold')
            else:
                b += arrow([(x, ym + 14), (x, ym + 14 + L)], RED) + label(x, ym + 34 + L, f'−{money(-v)}', 22, color=RED, weight='bold')
    b += label(W - 20, H - 18, 'Year', 18, 'end', BLUE)
    svg(name, W, H, b)


CF = [-1000, 400, 400, 400, 400]
timeline('corpfin-cash-flows', CF)
NPV10 = sum(v / 1.1 ** t for t, v in enumerate(CF))
cum, PAYBACK = 0, None
for t, v in enumerate(CF):
    if t and cum < 0 <= cum + v:
        PAYBACK = t - 1 + (-cum) / v
    cum += v

CF2 = [-100, 0, 121]
timeline('corpfin-two-year', CF2, 520, 330)
IRR2 = (121 / 100) ** 0.5 - 1

# NPV profile of -1000 now, +1150 in one year -> IRR 15 %
pl = Plot(110, 50, 440, 300, 30, 200, 5, 50, 'Discount rate (%)', 'NPV (riyals)', ymin=-150, gstep=(5, 50))
b = pl.body + line(*pl.p(0, 0), *pl.p(30, 0), 2.5, INK)
b += pl.seg([(r / 2, -1000 + 1150 / (1 + r / 200)) for r in range(0, 61)], RED)
svg('corpfin-npv-profile', 600, 430, b)
NPV0 = 150

# Capital structure pie: 60 % equity at 12 %, 40 % debt at 5 % after tax
b = pie(200, 200, 150, [(0.6, BLUE, 'Equity\n60%', '#fff'), (0.4, RED, 'Debt\n40%', '#fff')])
b += label(400, 150, 'Cost of equity: 12%', 22, 'start') + label(400, 200, 'After-tax cost', 22, 'start') + label(400, 230, 'of debt: 5%', 22, 'start')
svg('corpfin-capital-structure', 660, 400, b)
WACC = 0.6 * 12 + 0.4 * 5

# Cash conversion cycle timeline
DIO, DSO, DPO = 60, 45, 30
s = 5
x0 = 60
b = ''
b += rect(x0, 65, DIO * s, 60, '#eef2f8', 2.5) + label(x0 + DIO * s / 2, 95, f'Inventory\n{DIO} days', 20)
b += rect(x0 + DIO * s, 65, DSO * s, 60, YEL, 2.5) + label(x0 + (DIO + DSO / 2) * s, 95, f'Receivables\n{DSO} days', 20)
b += rect(x0, 155, DPO * s, 60, '#fbe3e0', 2.5) + label(x0 + DPO * s / 2, 185, f'Payables\n{DPO} days', 20)
b += line(x0, 40, x0, 240, 2, INK, '6 6') + label(x0, 260, 'Goods\nbought', 18)
b += line(x0 + DIO * s, 40, x0 + DIO * s, 135, 2, INK, '6 6') + label(x0 + DIO * s, 30, 'Goods sold', 18)
b += line(x0 + (DIO + DSO) * s, 40, x0 + (DIO + DSO) * s, 240, 2, INK, '6 6') + label(x0 + (DIO + DSO) * s, 260, 'Cash from\ncustomer', 18)
b += line(x0 + DPO * s, 135, x0 + DPO * s, 240, 2, INK, '6 6') + label(x0 + DPO * s, 260, 'Supplier\npaid', 18)
svg('corpfin-cash-cycle', 660, 300, b)
CCC = DIO + DSO - DPO

# =====================================================================
# INVESTMENTS
# =====================================================================
ASSETS = {'A': (10, 8), 'B': (10, 6), 'C': (15, 8), 'D': (20, 12), 'E': (5, 4)}
pl = Plot(90, 50, 460, 300, 25, 14, 5, 2, 'Risk: standard deviation (%)', 'Expected return (%)', gstep=(5, 2))
b = pl.body
for k, (sx, ry) in ASSETS.items():
    X, Y = pl.p(sx, ry)
    b += dot(X, Y, 8, BLUE) + label(X + 14, Y - 16, k, 22, 'start', RED, 'bold')
svg('invest-risk-return', 610, 430, b)
SHARPE = {k: (r - 2) / s_ for k, (s_, r) in ASSETS.items()}

# Yield curves A inverted, B flat, C normal
b = ''
shapes = {'A': lambda t: 70 + 90 * (t ** 0.5), 'B': lambda t: 120, 'C': lambda t: 170 - 100 * (t ** 0.5)}
for i, (k, f) in enumerate(shapes.items()):
    ox = 50 + i * 230
    b += bare_axes(ox, 50, 170, 180, 'Maturity', 'Yield', 18)
    b += curve([(ox + 10 + 150 * t, 50 + f(t)) for t in [j / 30 for j in range(31)]], RED)
    b += label(ox + 85, 300, k, 26, weight='bold')
svg('invest-yield-curves', 720, 320, b)

# 5-day closing prices for a moving average
PRICES = [10, 12, 11, 13, 14]
pl = Plot(90, 50, 450, 280, 6, 16, 1, 2, 'Day', 'Closing price (riyals)', xmin=0, ymin=0, gstep=(1, 2),
          xfmt=lambda v: str(v) if 0 < v < 6 else '')
b = pl.body
for d, v in enumerate(PRICES, 1):
    X, Y = pl.p(d, v)
    X0, Y0 = pl.p(d, 0)
    b += rect(X - 24, Y, 48, Y0 - Y, BLUE, 0, BLUE)
    b += label(X, Y - 16, v, 20, weight='bold')
svg('invest-closing-prices', 590, 410, b)
SMA5 = sum(PRICES) / 5

# Efficient frontier with capital market line
b = bare_axes(80, 40, 470, 320, 'Risk', 'Return')
# frontier: sigma = a + k (r - r0)^2 sideways parabola
fr = [(140 + 0.0062 * (yy - 230) ** 2 * 1.0, yy) for yy in range(90, 361, 5)]
fr = [(x, y) for x, y in fr if x < 540]
b += curve(fr, BLUE)
# tangency point from rf at (80, 300)
rf = (80, 262)
best = max((p for p in fr if p[1] < 230), key=lambda p: (rf[1] - p[1]) / (p[0] - rf[0]))
slope = (best[1] - rf[1]) / (best[0] - rf[0])
xe = min(540, rf[0] + (40 - rf[1]) / slope)
b += line(rf[0], rf[1], xe, rf[1] + slope * (xe - rf[0]), 3, RED)
b += dot(*rf, 6, INK) + label(92, 282, 'Risk-free', 18, 'start')
b += dot(*best, 8, RED) + label(best[0] + 16, best[1] + 18, 'T', 22, 'start', INK, 'bold')
b += label(xe + 14, rf[1] + slope * (xe - rf[0]) + 6, 'L', 24, 'start', RED, 'bold')
b += dot(140, 230, 8, BLUE) + label(126, 230, 'M', 22, 'end', INK, 'bold')
b += dot(330, 260, 8, BLUE) + label(346, 262, 'N', 22, 'start', INK, 'bold')
b += dot(140 + 0.0062 * 120 ** 2, 110, 8, BLUE) + label(140 + 0.0062 * 120 ** 2 + 16, 116, 'P', 22, 'start', INK, 'bold')
svg('invest-frontier', 600, 400, b)

# Diversification: risk vs number of stocks
x0, y0, w, h = 90, 40, 460, 300
b = bare_axes(x0, y0, w, h, 'Number of stocks', 'Portfolio risk')
floor = y0 + h - 100
pts = [(x0 + 10 + i * 11, floor - 180 / (1 + i * 0.35)) for i in range(41)]
b += f'<path d="M{pts[0][0]:.1f},{floor} ' + ' '.join(f'L{px:.1f},{py:.1f}' for px, py in pts) + f' L{pts[-1][0]:.1f},{floor} Z" fill="{YEL}"/>'
b += f'<rect x="{x0+10}" y="{floor}" width="{pts[-1][0]-x0-10:.1f}" height="{y0+h-floor-2}" fill="#dfe8f5"/>'
b += line(x0 + 10, floor, pts[-1][0], floor, 2.5, INK, '10 7') + curve(pts, RED)
b += label(178, floor - 22, 'A', 28, weight='bold') + label(300, floor + 50, 'B', 30, weight='bold')
svg('invest-diversification', 600, 400, b)

# =====================================================================
# PERSONAL FINANCE
# =====================================================================
INCOME = 4000
b = pie(190, 190, 160, [(0.5, BLUE, 'Needs\n50%', '#fff'), (0.3, RED, 'Wants\n30%', '#fff'), (0.2, '#e0a526', 'Savings\n20%', INK)])
b += label(380, 160, 'Monthly income', 22, 'start') + label(380, 196, f'after tax: {money(INCOME)} riyals', 22, 'start', weight='bold')
svg('personalfin-budget', 670, 380, b)

SIMPLE = [1000 + 100 * t for t in range(4)]
COMP = [round(1000 * 1.1 ** t) for t in range(4)]
pl = Plot(100, 60, 540, 300, 4, 1400, 1, 200, 'Year', 'Riyals', grid=True, gstep=(1, 200),
          xfmt=lambda v: '', yfmt=lambda v: money(v))
b = pl.body
for t in range(4):
    X, _ = pl.p(t + 0.5, 0)
    for j, (vals, col) in enumerate(((SIMPLE, BLUE), (COMP, RED))):
        v = vals[t]
        _, Y = pl.p(0, v)
        _, Y0 = pl.p(0, 0)
        bx = X - 56 + j * 58
        b += rect(bx, Y, 54, Y0 - Y, col, 0, col)
        txt = '?' if (j == 1 and t == 3) else money(v)
        b += label(bx + 27, Y - 14, txt, 18 if txt != '?' else 26, weight='bold', color=col)
    b += label(X, Y0 + 22, str(t), 18)
b += rect(430, 14, 26, 18, BLUE, 0, BLUE) + label(462, 23, 'Blue', 18, 'start') + rect(540, 14, 26, 18, RED, 0, RED) + label(572, 23, 'Red', 18, 'start')
svg('personalfin-growth', 690, 440, b)

# Net worth table
NW_A = [('Savings account', 8000), ('Investments', 12000), ('Car', 15000)]
NW_L = [('Car finance owed', 9000), ('Credit card balance', 2000)]
rows = [['What I own', ''], *[[a, money(v)] for a, v in NW_A], ['What I owe', ''], *[[a, money(v)] for a, v in NW_L]]
b = table(30, 20, [300, 140], 50, rows, 20, bold_rows=(0, 4), aligns=['start', 'end'])
svg('personalfin-net-worth', 500, 380, b)
NETWORTH = sum(v for _, v in NW_A) - sum(v for _, v in NW_L)

# Debts for avalanche / snowball
DEBTS = [('A', 500, 18), ('B', 2000, 24), ('C', 1200, 10)]
rows = [['Debt', 'Balance', 'Yearly rate']] + [[k, money(bal), f'{r}%'] for k, bal, r in DEBTS]
b = table(40, 20, [120, 180, 180], 56, rows, 22, bold_rows=(0,), aligns=['middle', 'end', 'end'])
svg('personalfin-debts', 560, 270, b)

# Rule of 72: doubles in 8 years
pl = Plot(110, 50, 440, 300, 10, 2500, 1, 500, 'Year', 'Savings (riyals)', gstep=(1, 250), xlab_every=2, yfmt=money)
r72 = 2 ** (1 / 8)
b = pl.body + pl.seg([(t / 4, 1000 * r72 ** (t / 4)) for t in range(41)], RED)
b += dot(*pl.p(0, 1000), 7, BLUE) + dot(*pl.p(8, 2000), 7, BLUE)
b += pl.seg([(0, 2000), (8, 2000)], BLUE, 2.5, '8 6') + pl.seg([(8, 0), (8, 2000)], BLUE, 2.5, '8 6')
svg('personalfin-doubling', 620, 430, b)

# Credit cards: limit vs balance
CARDS = [('Card 1', 5000, 1500), ('Card 2', 3000, 900), ('Card 3', 2000, 1600)]
pl = Plot(120, 60, 420, 280, 3, 6000, 1, 1000, '', 'Riyals', grid=True, gstep=(1, 500), xfmt=lambda v: '', yfmt=money)
b = pl.body
for i, (nm, lim, bal) in enumerate(CARDS):
    X, _ = pl.p(i + 0.5, 0)
    _, Y0 = pl.p(0, 0)
    _, YL = pl.p(0, lim)
    _, YB = pl.p(0, bal)
    b += rect(X - 46, YL, 44, Y0 - YL, '#dfe8f5', 2.5, BLUE) + rect(X + 2, YB, 44, Y0 - YB, RED, 0, RED)
    b += label(X - 24, YL - 14, money(lim), 16, color=BLUE, weight='bold') + label(X + 24, YB - 14, money(bal), 16, color=RED, weight='bold')
    b += label(X, Y0 + 24, nm, 18)
b += rect(320, 22, 26, 18, '#dfe8f5', 2.5, BLUE) + label(352, 31, 'Limit', 18, 'start') + rect(420, 22, 26, 18, RED, 0, RED) + label(452, 31, 'Balance', 18, 'start')
svg('personalfin-credit-cards', 590, 400, b)
UTIL = sum(c[2] for c in CARDS) / sum(c[1] for c in CARDS)

# =====================================================================
# BANKING
# =====================================================================
BANK_A = [('Reserves', 20), ('Loans', 70), ('Securities', 10)]
BANK_L = [('Deposits', 90), ('Bank capital', None)]
rows = [['Assets (millions)', '', 'Liabilities & capital (millions)', '']]
for i in range(3):
    a = BANK_A[i]
    l_ = BANK_L[i] if i < len(BANK_L) else ('', '')
    rows.append([a[0], str(a[1]), l_[0], ('?' if l_[1] is None else str(l_[1])) if l_[0] else ''])
rows.append(['Total', '100', 'Total', '100'])
b = table(20, 20, [200, 80, 330, 80], 56, rows, 20, bold_rows=(0, 4), aligns=['start', 'end', 'start', 'end'])
svg('banking-balance-sheet', 730, 320, b)
REQ = 0.10 * 90
EXCESS = 20 - REQ

# Deposit expansion chain
b = ''
chain_rows = [('Bank A', 1000, 100, 900), ('Bank B', 900, 90, 810), ('Bank C', 810, None, None)]
for i, (bk, dep, res, ln) in enumerate(chain_rows):
    cx = 110 + i * 230
    b += rect(cx - 90, 40, 180, 200, '#fff', 3, INK, 10) + label(cx, 66, bk, 22, weight='bold')
    b += label(cx, 112, f'Deposit {money(dep)}', 20)
    b += label(cx, 152, f'Keeps {money(res)}' if res else 'Keeps ...', 20, color=BLUE)
    b += label(cx, 192, f'Lends {money(ln)}' if ln else 'Lends ...', 20, color=RED)
    if i < 2:
        b += arrow([(cx + 90, 192), (cx + 115, 192), (cx + 115, 112), (cx + 140, 112)], RED)
svg('banking-deposit-chain', 680, 270, b)
MULT_DEP = 1000 / 0.1
MULT_LOAN = MULT_DEP - 1000

# Cheque with lettered parts
b = rect(20, 20, 680, 300, '#f5f8fc', 3, INK, 10)
b += label(44, 56, 'Sample Bank', 22, 'start', BLUE, 'bold')
b += label(560, 56, 'Date', 18, 'end') + line(570, 66, 680, 66, 2)
b += label(44, 116, 'Pay to the order of', 18, 'start') + line(220, 126, 500, 126, 2)
b += rect(560, 96, 120, 40, '#fff', 2) 
b += line(44, 186, 600, 186, 2) + label(610, 178, 'Riyals', 16, 'start')
b += line(440, 254, 680, 254, 2)
b += label(44, 296, '⑆ 000123 ⑆ 0456789012 ⑈ 0101', 20, 'start', INK, mono=True)
LET = {'A': (370, 100), 'B': (536, 116), 'C': (300, 162), 'D': (560, 232), 'E': (420, 296)}
for k, (lx, ly) in LET.items():
    b += f'<circle cx="{lx}" cy="{ly}" r="16" fill="{RED}"/>' + label(lx, ly + 1, k, 20, color='#fff', weight='bold')
svg('banking-cheque', 720, 340, b)

# =====================================================================
# ISLAMIC FINANCE
# =====================================================================
# Murabaha: A customer, B bank, C supplier
COST, SALE = 100000, 110000
b = box(110, 210, 170, 70, 'Party A', 22, weight='bold') + box(360, 210, 170, 70, 'Party B', 22, weight='bold') + box(610, 210, 170, 70, 'Party C', 22, weight='bold')
b += arrow([(150, 175), (150, 120), (320, 120), (320, 175)], INK) + label(235, 100, '1. Promise to buy', 18)
b += arrow([(400, 175), (400, 120), (570, 120), (570, 175)], RED) + label(485, 100, f'2. Pays {money(COST)}', 18, color=RED)
b += arrow([(570, 245), (570, 300), (400, 300), (400, 245)], BLUE) + label(485, 320, '3. Goods', 18, color=BLUE)
b += arrow([(320, 245), (320, 300), (150, 300), (150, 245)], BLUE) + label(235, 320, f'4. Sells for {money(SALE)}', 18, color=BLUE)
b += label(235, 346, 'paid in instalments', 18, color=BLUE)
svg('islamicfin-murabaha', 720, 380, b)

# Mudaraba: A gives money, B gives work, profit 60:40
MUD_CAP, MUD_PROFIT, MUD_A = 100000, 30000, 0.6
b = box(120, 70, 200, 70, 'Party A', 22, weight='bold') + box(480, 70, 200, 70, 'Party B', 22, weight='bold')
b += box(300, 230, 220, 70, 'Business', 22, YEL, 'bold')
b += arrow([(120, 105), (120, 230), (190, 230)], RED) + label(110, 150, f'Money\n{money(MUD_CAP)}', 18, 'end', RED)
b += arrow([(480, 105), (480, 230), (410, 230)], BLUE) + label(490, 150, 'Work and\nmanagement', 18, 'start', BLUE)
b += label(300, 310, f'Profit {money(MUD_PROFIT)} shared A : B = 60 : 40', 20, weight='bold')
svg('islamicfin-mudaraba', 640, 340, b)

# Musharaka: capital A 60,000, B 40,000; agreed profit ratio 50:50
MA, MB = 60000, 40000
b = box(150, 70, 230, 80, f'Partner A\ncapital {money(MA)}', 20) + box(490, 70, 230, 80, f'Partner B\ncapital {money(MB)}', 20)
b += arrow([(150, 110), (150, 180), (230, 180)], INK) + arrow([(490, 110), (490, 180), (410, 180)], INK)
b += box(320, 180, 180, 60, 'Venture', 22, YEL, 'bold')
b += label(320, 260, 'Agreed profit ratio  A : B = 50 : 50', 20, weight='bold')
svg('islamicfin-musharaka', 640, 300, b)

# Ijara: A owns asset and gives use, B pays rent
b = box(120, 160, 180, 70, 'Party A', 22, weight='bold') + box(500, 160, 180, 70, 'Party B', 22, weight='bold')
b += arrow([(210, 135), (410, 135)], BLUE) + label(310, 110, 'Use of the car', 20, color=BLUE)
b += arrow([(410, 185), (210, 185)], RED) + label(310, 212, 'Monthly rent', 20, color=RED)
b += label(120, 60, 'Owner of the car', 20) + label(120, 86, 'for 5 years', 20)
svg('islamicfin-ijara', 620, 260, b)

# Diminishing musharaka: shares over years
pl = Plot(100, 50, 450, 280, 5, 100, 1, 20, 'Year', 'Share of the home (%)', gstep=(1, 20),
          xfmt=lambda v: '')
b = pl.body
for t in range(5):
    bank = 80 - 20 * t
    X, _ = pl.p(t + 0.5, 0)
    _, Y0 = pl.p(0, 0)
    _, YB = pl.p(0, bank)
    _, YT = pl.p(0, 100)
    b += rect(X - 30, YB, 60, Y0 - YB, '#dfe8f5', 0, BLUE) if bank else ''
    b += rect(X - 30, YT, 60, YB - YT, RED, 0, RED)
    b += label(X, Y0 + 22, str(t + 1), 18)
b += rect(360, 12, 26, 18, '#dfe8f5', 2, BLUE) + label(392, 21, 'Bank', 18, 'start') + rect(460, 12, 26, 18, RED, 0, RED) + label(492, 21, 'Customer', 18, 'start')
svg('islamicfin-diminishing', 600, 400, b)

# ---------------------------------------------------------------------
print('equilibrium', (90 - 10) / 4, 50, 'at P=70 Qd', (90 - 70) / 2, 'Qs', (70 - 10) / 2, 'ceiling 30 Qd', (90 - 30) / 2, 'Qs', (30 - 10) / 2)
print('PPF C->D cost', 60 - 30, 'per unit', (60 - 30) / (60 - 40))
print('T balance', sum(TA_L) - sum(TA_R), 'equity', BS_EQ, 'current ratio', BS_CR)
print('BE', BE, 'profit at 10k', PR * 10000 - FC - VC * 10000, 'DDB', DDB)
print('NPV10', round(NPV10, 2), 'payback', PAYBACK, 'IRR2', IRR2, 'WACC', WACC, 'CCC', CCC)
print('Sharpe', SHARPE, 'SMA', SMA5)
print('comp', COMP, 'networth', NETWORTH, 'util', UTIL, '72/8', 72 / 8)
print('req', REQ, 'excess', EXCESS, 'deposits', MULT_DEP, 'loans', MULT_LOAN)
print('murabaha profit', SALE - COST, (SALE - COST) / COST, 'mudaraba A', MUD_PROFIT * MUD_A, 'musharaka B profit', 10000, 'B loss', 10000 * MB / (MA + MB))
done('finance')
