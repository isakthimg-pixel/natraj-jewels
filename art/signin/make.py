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
P.append('<linearGradient id="njpSkin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F49D8B"/><stop offset=".6" stop-color="#EB8775"/><stop offset="1" stop-color="#D66C5E"/></linearGradient>')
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
# the lifted piece, its shadow and its colours
cx, cy = gap[0] * cw + cw / 2, gap[1] * ch + ch / 2
T = 'translate(78 -58) rotate(-14 %.1f %.1f)' % (cx, cy)
P.append('<path d="%s" fill="#1E2740" opacity=".45" filter="url(#njpShadow)" transform="translate(64 -30) rotate(-14 %.1f %.1f)"/>' % (piece(*gap), cx, cy))
P.append('<g transform="%s"><path d="%s" fill="#A9784F" transform="translate(-3 4)"/><g clip-path="url(#njpc%d%d)"><rect width="%d" height="%d" fill="#F4E4C9"/>%s</g><path d="%s" fill="none" stroke="#8A4636" stroke-width="1.8"/></g>' % (T, piece(*gap), *gap, W, H, shop(WARM), piece(*gap)))
# the hand pinching the piece: index finger along the top of the piece, thumb on its lower corner, the other
# fingers curled under; drawn as soft coloured shapes with lighter and darker strokes, no hard outline
SK_BASE, SK_SHADE, SK_DEEP, SK_HI, SK_NAIL = '#EE8B79', '#D86D5F', '#C35A4F', '#F8B2A2', '#FBD3C8'
def tube(d, w, col, op=1, cap='round'):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="%s" stroke-linejoin="round" opacity="%g"/>' % (d, col, w, cap, op)
# soft shadow of the hand on the board
P.append('<path d="M760 92 C700 96 640 104 600 120 C580 150 600 200 640 240 C680 280 720 320 760 340 Z" fill="#1E2740" opacity=".28" filter="url(#njpShadow)" transform="translate(-10 22)"/>')
# curled middle, ring and little fingers, under the index finger
for d in ('M676 98 C650 96 628 102 618 116 C612 126 618 136 630 136',
          'M686 126 C662 126 642 134 636 148 C632 158 640 166 652 164',
          'M696 154 C676 156 660 164 657 176 C655 184 662 190 672 188'):
    P.append(tube(d, 30, SK_SHADE)); P.append(tube(d, 24, SK_BASE)); P.append(tube(d, 6, SK_HI, .55))
# the thumb, coming up from under the palm, its tip pressing the piece's lower corner
TH = 'M716 214 C684 196 652 182 626 172 C608 166 596 164 586 162'
P.append(tube(TH, 38, SK_SHADE)); P.append(tube(TH, 32, SK_BASE)); P.append(tube('M700 198 C676 186 650 176 628 168 C612 163 602 160 594 158', 7, SK_HI, .6))
P.append('<ellipse cx="584" cy="160" rx="11" ry="8" transform="rotate(32 584 160)" fill="%s" stroke="%s" stroke-width="1.1"/>' % (SK_NAIL, SK_SHADE))
P.append('<path d="M624 162 c-3 7 -2 15 3 20" fill="none" stroke="%s" stroke-width="1.3" opacity=".6"/>' % SK_DEEP)
# back of the hand and the wrist
HAND = 'M760 58 C724 58 690 62 660 70 C646 74 640 90 646 106 C652 128 664 152 680 176 C694 198 708 222 720 250 C732 274 746 296 760 312 Z'
P.append('<path d="%s" fill="url(#njpSkin)"/>' % HAND)
P.append('<path d="M660 70 C646 74 640 90 646 106" fill="none" stroke="%s" stroke-width="1.4" opacity=".7"/>' % SK_DEEP)
P.append(tube('M680 84 C706 78 734 74 760 74', 12, SK_HI, .55))
P.append(tube('M700 120 C716 140 730 160 744 182', 1.4, SK_DEEP, .35) + tube('M690 100 C712 112 732 126 750 142', 1.4, SK_DEEP, .3))
P.append('<path d="M668 92 c5 -5 12 -6 18 -2 M676 116 c5 -4 11 -5 16 -1" fill="none" stroke="%s" stroke-width="1.3" opacity=".55"/>' % SK_DEEP)
# the index finger: from the knuckle, bending at the middle joint, the tip pressing on the piece
IX = 'M664 80 C636 72 610 68 592 74 C574 80 560 92 546 104'
P.append(tube(IX, 34, SK_SHADE)); P.append(tube(IX, 28, SK_BASE)); P.append(tube('M656 74 C632 68 610 64 594 69 C580 74 568 82 556 92', 7, SK_HI, .6))
P.append('<ellipse cx="551" cy="100" rx="11" ry="7.5" transform="rotate(-40 551 100)" fill="%s" stroke="%s" stroke-width="1.1"/>' % (SK_NAIL, SK_SHADE))
P.append('<path d="M598 62 c-6 6 -8 15 -6 24 M604 62 c-4 6 -5 14 -3 22" fill="none" stroke="%s" stroke-width="1.2" opacity=".6"/>' % SK_DEEP)
P.append('<rect width="%d" height="%d" fill="#000" filter="url(#njpGrain)" style="mix-blend-mode:multiply"/>' % (W, H))
P.append('</svg>')
out = os.path.join(TOOLS, 'img', 'signin-art.svg'); open(out, 'w').write('\n'.join(P) + '\n')
print('wrote', os.path.normpath(out), os.path.getsize(out), 'bytes')
