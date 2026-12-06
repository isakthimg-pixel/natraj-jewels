# Draws tools/img/signin-art.svg for the sign-in page: the pen sketch of the shop (tools/img/store-sketch.svg)
# laid out as a jigsaw - most pieces as a blue plan, some in the shop's warm colours - and a hand placing the last
# piece. The sketch's line work is kept once as a <symbol> and drawn in either colourway through CSS variables.
# Run: python3 art/signin/make.py
import os, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.join(HERE, '..', '..', 'tools')
src = open(os.path.join(TOOLS, 'img', 'store-sketch.svg')).read()
g = src[src.index('<g fill="none"'):src.index('</g>') + 4]
g = g.replace('stroke="#2A2623"', 'stroke="currentColor"')
for c in ('#2A2623', '#3A3430', '#57504A'): g = g.replace('fill="%s"' % c, 'fill="currentColor"')
g = g.replace('fill="#FBF8F1"', 'class="njp-p"').replace('stroke="#FBF8F1"', 'style="stroke:var(--njp-paper)"')
for c in ('#ECE6DA', '#F1EBDF', '#F3EDE2', '#E9DFC8'): g = g.replace('fill="%s"' % c, 'class="njp-l"')
for c in ('#D9D1C4', '#C9C0B2'): g = g.replace('fill="%s"' % c, 'class="njp-m"')
assert not re.search(r'(fill|stroke)="#', g.replace('stroke="#E0662F"', '')), 'a colour was missed'

W, H, COLS, ROWS = 760, 500, 6, 4
cw, ch = W / COLS, H / ROWS
BLUE, BLUE_D, BLUE_INK = '#4C6EA6', '#3B5A8C', '#E6EEF9'
WARM = 'color:#8A4636;--njp-paper:#F4E4C9;--njp-light:#EBC6AE;--njp-mid:#D9A48C'
PLAN = 'color:%s;--njp-paper:%s;--njp-light:#5A7DB4;--njp-mid:#6C8DC2' % (BLUE_INK, BLUE)
SKIN, SKIN_D, SKIN_L = '#E8806A', '#B9533F', '#F3A28E'

# a jigsaw edge from (0,0) to (1,0), the knob bulging to +n; as (control points) in edge units
KNOB = [('L', (0.36, 0)), ('C', (0.40, 0), (0.42, 0.02), (0.40, 0.07)), ('C', (0.36, 0.15), (0.40, 0.25), (0.50, 0.25)),
        ('C', (0.60, 0.25), (0.64, 0.15), (0.60, 0.07)), ('C', (0.58, 0.02), (0.60, 0), (0.64, 0)), ('L', (1, 0))]
random.seed(7)
hs = {(c, r): random.choice((1, -1)) for c in range(COLS) for r in range(ROWS - 1)}   # edge below cell (c,r)
vs = {(c, r): random.choice((1, -1)) for c in range(COLS - 1) for r in range(ROWS)}   # edge right of cell (c,r)

def edge(a, b, s):
    """points of the edge a->b; s = +1 knob to the left of travel, -1 right, 0 straight"""
    if not s: return [('L', b)]
    dx, dy = b[0] - a[0], b[1] - a[1]; nx, ny = dy, -dx
    f = lambda p: (a[0] + dx * p[0] + nx * p[1] * s, a[1] + dy * p[0] + ny * p[1] * s)
    return [(k,) + tuple(f(p) for p in pts) for k, *pts in KNOB]

def rev(a, segs):
    pts = [a]; [pts.append(sg[-1]) for sg in segs]
    out = []
    for i in range(len(segs) - 1, -1, -1):
        k = segs[i][0]; end = pts[i]
        out.append(('L', end) if k == 'L' else ('C', segs[i][2], segs[i][1], end))
    return out

def piece(c, r):
    x0, y0, x1, y1 = c * cw, r * ch, (c + 1) * cw, (r + 1) * ch
    top = edge((x0, y0), (x1, y0), hs[(c, r - 1)] if r else 0)              # travelling right: knob up when +1
    right = edge((x1, y0), (x1, y1), vs[(c, r)] if c < COLS - 1 else 0)
    bottom = rev((x0, y1), edge((x0, y1), (x1, y1), hs[(c, r)] if r < ROWS - 1 else 0))
    left = rev((x0, y0), edge((x0, y0), (x0, y1), vs[(c - 1, r)] if c else 0))
    d = 'M%.1f %.1f' % (x0, y0)
    for sg in top + right + bottom + left:
        d += (' L%.1f %.1f' % sg[1]) if sg[0] == 'L' else (' C%.1f %.1f %.1f %.1f %.1f %.1f' % (*sg[1], *sg[2], *sg[3]))
    return d + 'Z'

SC = 1.32
SK = 'translate(%.1f %.1f) scale(%g)' % (W / 2 + 13 * SC, H / 2 + 20 * SC, SC)
def shop(style): return '<use href="#njpShop" transform="%s" style="%s"/>' % (SK, style)

warm = [(1, 2), (2, 1), (4, 2), (2, 3), (5, 3), (0, 0)]
gap = (3, 1)        # the piece in the hand
P = []
P.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="The Natraj Jewels shop drawn as a jigsaw, a hand placing the last piece">' % (W, H))
P.append('<style>.njp-p{fill:var(--njp-paper)}.njp-l{fill:var(--njp-light)}.njp-m{fill:var(--njp-mid)}</style>')
P.append('<defs><symbol id="njpShop" overflow="visible">%s</symbol>' % g)
for (c, r) in warm + [gap]: P.append('<clipPath id="njpc%d%d"><path d="%s"/></clipPath>' % (c, r, piece(c, r)))
P.append('<filter id="njpGrain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="3"/><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="table" tableValues="0 .14"/></feComponentTransfer><feComposite in2="SourceGraphic" operator="in"/></filter>')
P.append('<filter id="njpShadow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="5"/></filter></defs>')
# the blue plan everywhere
P.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BLUE)); P.append('<g opacity=".92">%s</g>' % shop(PLAN))
# the warm pieces
for (c, r) in warm:
    P.append('<g clip-path="url(#njpc%d%d)"><rect width="%d" height="%d" fill="#F4E4C9"/>%s</g>' % (c, r, W, H, shop(WARM)))
# the hole the last piece goes in
P.append('<path d="%s" fill="#2A3550"/>' % piece(*gap))
P.append('<path d="%s" fill="#1E2740" transform="translate(0 0)" clip-path="url(#njpc%d%d)" opacity=".9"/>' % (piece(*gap), *gap))
# the seams between pieces
P.append('<g fill="none" stroke="#F4E9D6" stroke-width="1.6" stroke-opacity=".75">%s</g>' % ''.join('<path d="%s"/>' % piece(c, r) for c in range(COLS) for r in range(ROWS)))
P.append('<g fill="none" stroke="#8A4636" stroke-width="1.6">%s</g>' % ''.join('<path d="%s"/>' % piece(c, r) for (c, r) in warm))
# the hand: the back of the hand and the curled fingers, behind the piece
P.append('<path d="M760 88 C722 88 684 98 652 112 C628 122 612 136 604 152 C596 168 598 182 610 188 C600 198 600 212 612 217 C604 228 606 242 620 245 C616 256 622 268 636 268 C680 268 720 280 760 304 Z" fill="%s" stroke="%s" stroke-width="2"/>' % (SKIN, SKIN_D))
P.append('<path d="M610 188 C622 190 634 188 642 182 M612 217 C624 219 636 216 644 210 M620 245 C632 246 642 242 648 236" fill="none" stroke="%s" stroke-width="1.8"/>' % SKIN_D)
P.append('<path d="M672 128 C700 120 730 118 760 120" fill="none" stroke="%s" stroke-width="10" stroke-linecap="round" opacity=".35"/>' % SKIN_L)
# the lifted piece, its shadow and its colours
cx, cy = gap[0] * cw + cw / 2, gap[1] * ch + ch / 2
T = 'translate(78 -58) rotate(-14 %.1f %.1f)' % (cx, cy)
P.append('<path d="%s" fill="#1E2740" opacity=".45" filter="url(#njpShadow)" transform="translate(64 -30) rotate(-14 %.1f %.1f)"/>' % (piece(*gap), cx, cy))
P.append('<g transform="%s"><path d="%s" fill="#A9784F" transform="translate(-3 4)"/><g clip-path="url(#njpc%d%d)"><rect width="%d" height="%d" fill="#F4E4C9"/>%s</g><path d="%s" fill="none" stroke="#8A4636" stroke-width="1.8"/></g>' % (T, piece(*gap), *gap, W, H, shop(WARM), piece(*gap)))
# the thumb on top of the piece
P.append('<path d="M644 134 C620 120 590 106 566 104 C550 103 546 118 556 125 C576 136 602 150 624 160 Z" fill="%s" stroke="%s" stroke-width="2"/>' % (SKIN, SKIN_D))
P.append('<path d="M560 108 C568 106 576 110 578 118 C572 122 562 121 556 116 Z" fill="%s" opacity=".9"/>' % SKIN_L)
P.append('<path d="M600 128 c10 4 18 10 24 16" fill="none" stroke="%s" stroke-width="1.6" opacity=".7"/>' % SKIN_D)
P.append('<rect width="%d" height="%d" fill="#000" filter="url(#njpGrain)" style="mix-blend-mode:multiply"/>' % (W, H))
P.append('</svg>')
out = os.path.join(TOOLS, 'img', 'signin-art.svg'); open(out, 'w').write('\n'.join(P) + '\n')
print('wrote', os.path.normpath(out), os.path.getsize(out), 'bytes')
