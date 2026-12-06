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
SKIN, SKIN_D, SKIN_L, NAIL = '#E8806A', '#B04E3D', '#F7B9A6', '#F6C9BB'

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
P.append('<linearGradient id="njpSkin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F09A84"/><stop offset=".55" stop-color="#E7806A"/><stop offset="1" stop-color="#CF6652"/></linearGradient>')
P.append('<linearGradient id="njpSkinS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E07A64"/><stop offset="1" stop-color="#C25C49"/></linearGradient>')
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
# the hand, part 1: the thumb, under the piece
P.append('<path d="M716 242 C680 238 634 224 602 212 C582 204 564 200 554 196 C544 191 546 180 558 179 C580 180 612 186 642 194 C668 200 694 208 716 214 Z" fill="url(#njpSkinS)" stroke="%s" stroke-width="1.6"/>' % SKIN_D)
# the lifted piece, its shadow and its colours
cx, cy = gap[0] * cw + cw / 2, gap[1] * ch + ch / 2
T = 'translate(78 -58) rotate(-14 %.1f %.1f)' % (cx, cy)
P.append('<path d="%s" fill="#1E2740" opacity=".45" filter="url(#njpShadow)" transform="translate(64 -30) rotate(-14 %.1f %.1f)"/>' % (piece(*gap), cx, cy))
P.append('<g transform="%s"><path d="%s" fill="#A9784F" transform="translate(-3 4)"/><g clip-path="url(#njpc%d%d)"><rect width="%d" height="%d" fill="#F4E4C9"/>%s</g><path d="%s" fill="none" stroke="#8A4636" stroke-width="1.8"/></g>' % (T, piece(*gap), *gap, W, H, shop(WARM), piece(*gap)))
# the hand, part 2: the curled fingers, the index finger pressing on the piece, the back of the hand
for d in ('M650 146 C628 146 606 150 597 162 C590 173 598 184 613 182 C630 180 648 174 662 168 Z',
          'M660 172 C638 177 621 185 616 197 C612 208 623 212 636 208 C651 204 664 197 676 192 Z',
          'M676 196 C660 202 648 210 647 220 C646 229 656 232 667 228 C679 223 690 216 698 211 Z'):
    P.append('<path d="%s" fill="url(#njpSkinS)" stroke="%s" stroke-width="1.6"/>' % (d, SKIN_D))
P.append('<path d="M606 160 c-4 6 -3 14 2 18 M626 186 c-4 6 -3 13 2 17 M656 213 c-4 5 -3 11 1 14" fill="none" stroke="%s" stroke-width="1.2" opacity=".7"/>' % SKIN_D)
P.append('<path d="M652 112 C628 108 604 104 582 103 C564 102 548 103 538 107 C527 112 527 125 538 129 C551 133 566 132 582 133 C604 135 628 140 650 150 Z" fill="url(#njpSkin)" stroke="%s" stroke-width="1.6"/>' % SKIN_D)
P.append('<path d="M541 110 C549 107 560 107 565 111 C565 119 556 123 546 122 C539 121 536 115 541 110 Z" fill="%s" stroke="%s" stroke-width="1.1"/>' % (NAIL, SKIN_D))
P.append('<path d="M594 105 c-4 8 -4 18 1 27 M598 106 c-2 8 -2 17 1 25" fill="none" stroke="%s" stroke-width="1.1" opacity=".75"/>' % SKIN_D)
P.append('<path d="M560 106 c10 -2 22 -2 30 0" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round" opacity=".7"/>' % SKIN_L)
# the back of the hand: filled, then only its outer edges drawn
BACK = 'M760 90 C724 92 684 100 652 110 C638 114 630 124 632 136 C634 152 650 162 662 172 C674 188 690 204 708 218 C726 232 744 244 760 250 Z'
P.append('<path d="%s" fill="url(#njpSkin)"/>' % BACK)
P.append('<path d="M760 90 C724 92 684 100 652 110 C644 112 639 116 636 121 M662 172 C674 188 690 204 708 218 C726 232 744 244 760 250" fill="none" stroke="%s" stroke-width="1.6"/>' % SKIN_D)
P.append('<path d="M650 124 c4 -6 12 -8 18 -4 M664 160 c6 -4 13 -4 18 0 M680 186 c5 -3 11 -3 15 1" fill="none" stroke="%s" stroke-width="1.2" opacity=".6"/>' % SKIN_D)
P.append('<path d="M672 118 C700 112 730 108 760 108" fill="none" stroke="%s" stroke-width="9" stroke-linecap="round" opacity=".45"/>' % SKIN_L)
P.append('<path d="M700 150 C716 160 730 172 744 186 M690 132 C708 138 726 146 742 156" fill="none" stroke="%s" stroke-width="1" opacity=".35"/>' % SKIN_D)
# a thin gold bangle at the wrist
P.append('<path d="M742 90 C730 140 734 200 750 250" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round"/><path d="M742 90 C730 140 734 200 750 250" fill="none" stroke="#E3A53A" stroke-width="4" stroke-linecap="round"/>' % SKIN_D)
P.append('<rect width="%d" height="%d" fill="#000" filter="url(#njpGrain)" style="mix-blend-mode:multiply"/>' % (W, H))
P.append('</svg>')
out = os.path.join(TOOLS, 'img', 'signin-art.svg'); open(out, 'w').write('\n'.join(P) + '\n')
print('wrote', os.path.normpath(out), os.path.getsize(out), 'bytes')
