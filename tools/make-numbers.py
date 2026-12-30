#!/usr/bin/env python3
"""Draws the figures of the module, src/figures.txt. Needs pycairo and Pillow.

A figure is 3 by 3 cells of 16 by 32 dots, or 5 by 5. Strokes and curves never leave their cell, so the ten figures share
about thirty cells, and the large ones only add some straight parts.
"""
import math, sys
from pathlib import Path
try: import cairo
except ImportError: import cairocffi as cairo
from PIL import Image

ZOOM = 8
RADIUS = 8
# Strokes by their corners. `|` before a corner: a right angle.
FIGURES = {
    '0': ['LT RT RB LB o'],
    '1': ['LT |MT MB', 'LB RB'],
    '2': ['LT RT RC LC |LB RB'],
    '3': ['LT RT RC LC', 'LC RC RB LB'],
    '4': ['LT LC RC', 'RT RB'],
    '5': ['RT |LT LC RC RB LB'],
    '6': ['RT LT LB RB RC LC'],
    '7': ['LT |RT RC MC MB'],
    '8': ['LT RT RC LC o', 'LC RC RB LB o'],
    '9': ['LB RB RT LT LC RC'],
}
# The same, in the order in which one goes over another.
TRACKS = FIGURES | {'6': ['LC RC RH', 'RH RB LB LT RT'], '9': ['RC LC LG', 'LG LT RT RB LB']}

def size(cells, wide):
    """Center of the strokes, in dots: left, middle and right, and top, center and bottom. `G` and `H` are between them."""
    global CELLS, W, H, WIDE, X, Y, L, M, R, T, C, B
    CELLS, W, H, WIDE = cells, cells * 16, cells * 32, wide
    L, M, R, T, C, B = 8, W / 2, W - 8, 8, H / 2, H - 8
    X, Y = {'L': L, 'M': M, 'R': R}, {'T': T, 'G': (T + C) / 2, 'C': C, 'H': (C + B) / 2, 'B': B}
STYLES = ['segments', 'hexagon', 'mosaic', 'gems', 'round', 'thin', 'tracks', 'sunset']

def strokes(figure, figures=FIGURES):
    for text in figures[figure]:
        words = text.split()
        closed = words[-1] == 'o'
        words = words[:-1] if closed else words
        yield [(X[w[-2]], Y[w[-1]], w[0] == '|') for w in words], closed

def toward(a, b, d):
    n = math.dist(a[:2], b[:2])
    return a[0] + (b[0] - a[0]) / n * d, a[1] + (b[1] - a[1]) / n * d

def trace(c, points, closed, wide):
    n = len(points)
    def corner(i):
        a, v, b = points[i - 1], points[i], points[(i + 1) % n]
        if v[2]: c.line_to(*v[:2]); return
        s, e = toward(v, a, RADIUS), toward(v, b, RADIUS)
        k = .5523
        c.line_to(*s)
        c.curve_to(s[0] + (v[0] - s[0]) * k, s[1] + (v[1] - s[1]) * k, e[0] + (v[0] - e[0]) * k, e[1] + (v[1] - e[1]) * k, *e)
    if closed:
        a, b = points[0], points[1]
        c.move_to((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        for i in list(range(1, n)) + [0]: corner(i)
        c.close_path()
    else:
        # The ends reach the outer edge.
        c.move_to(*toward(points[0], points[1], -wide / 2))
        for i in range(1, n - 1): corner(i)
        c.line_to(*toward(points[-1], points[-2], -wide / 2))

# The seven lines of a calculator: top, upper left, upper right, middle, lower left, lower right and bottom.
LINES = dict(zip('0123456789', ['1110111', '0010010', '1011101', '1011011', '0111010', '1101011', '1101111', '1010010', '1111111', '1111011']))
ENDS = 'LTRT LTLC RTRC LCRC LCLB RCRB LBRB'.split()

def segments(c, figure, gap=1.1):
    """Each line ends in a point, with a gap to the next one."""
    wide = WIDE - 1
    for on, end in zip(LINES[figure], ENDS):
        if on == '0': continue
        a, b = (X[end[0]], Y[end[1]]), (X[end[2]], Y[end[3]])
        n, half = math.dist(a, b), wide / 2
        c.save(); c.translate(*a); c.rotate(math.atan2(b[1] - a[1], b[0] - a[0]))
        for i, (x, y) in enumerate([(gap, 0), (gap + half, -half), (n - gap - half, -half), (n - gap, 0), (n - gap - half, half), (gap + half, half)]):
            (c.line_to if i else c.move_to)(x, y)
        c.close_path(); c.fill(); c.restore()

# Blocks of half a cell, by rows. `#` is whole, and the others have one round corner: `q` upper left, `p` upper right,
# `b` lower left and `d` lower right.
BLOCKS = {
    '0': 'q#p #.# #.# #.# #.# b#d', '1': 'q#. .#. .#. .#. .#. ###', '2': '##p ..# ..# q#d #.. ###', '3': '##p ..# .#d .#p ..# ##d',
    '4': '#.# #.# #.# b## ..# ..#', '5': '### #.. ##p ..# ..# ##d', '6': 'q## #.. ##p #.# #.# b#d', '7': '### ..# .qd .#. .#. .#.',
    '8': 'q#p #.# b#d q#p #.# b#d', '9': 'q#p #.# #.# b## ..# ##d', '.': '... ... ... ... ... #..',
}
LARGE = {'1': ['.q#..'] + ['..#..'] * 8 + ['#####'], '7': ['#####'] + ['....#'] * 3 + ['..q#d'] + ['..#..'] * 5}
# The mosaic goes down in steps of two curves in the 2, the 5 and the large 7.
MOSAIC = {'2': '##p ..# .qd qd. #.. ###', '5': '### #.. bp. .bp ..# ##d'}
LARGE_MOSAIC = {'2': '####p ....# ....# ...qd ..qd. .qd.. qd... #.... #.... #####', '5': '##### #.... #.... bp... .bp.. ..bp. ...bp ....# ....# ####d',
                '7': '##### ....# ....# ...qd ..qd. ..#.. ..#.. ..#.. ..#.. ..#..'}
def blocks(c, figure, style):
    rows = BLOCKS[figure].split()
    if CELLS > 3:
        # The rows and columns between the outer ones and the center are repeated.
        rows = LARGE.get(figure) or [row[0] + row[1] * 3 + row[2] for row in (rows[i] for i in (0, 1, 1, 1, 2, 3, 4, 4, 4, 5))]
    if style == 'mosaic':
        own = (MOSAIC if CELLS == 3 else LARGE_MOSAIC).get(figure)
        rows = own.split() if own else rows
    # The joints are as thin as a dot.
    edges = lambda n: [(i * 16 + (3 if i == 0 else 1), i * 16 + (13 if i == n - 1 else 16)) for i in range(n)]
    for (y0, y1), row in zip(edges(CELLS * 2), rows):
        for (x0, x1), kind in zip(edges(CELLS), row):
            if kind == '.': continue
            piece(c, style, kind, x0, y0, x1, y1)

def piece(c, style, kind, x0, y0, x1, y1):
    # The corner that is round, or missing: left or right, and top or bottom.
    x, y = x0 if kind in 'qb' else x1, y0 if kind in 'qp' else y1
    if style == 'gems':
        # Four triangles around the center, or only the two away from the corner.
        cx, cy, gap = (x0 + x1) / 2, (y0 + y1) / 2, .75
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            if kind != '#' and (dy and (dy < 0) == (y == y0) or dx and (dx < 0) == (x == x0)): continue
            w, h = (x1 - x0) / 2 - gap, (y1 - y0) / 2 - gap
            # The side on the edge and the point near the center.
            if dy: points = [(cx - w, cy + dy * (h + gap)), (cx + w, cy + dy * (h + gap)), (cx, cy + dy * gap)]
            else: points = [(cx + dx * (w + gap), cy - h), (cx + dx * (w + gap), cy + h), (cx + dx * gap, cy)]
            c.move_to(*points[0]); c.line_to(*points[1]); c.line_to(*points[2]); c.close_path(); c.fill()
    else:
        c.save()
        c.rectangle(x0, y0, x1 - x0, y1 - y0)
        if kind != '#':
            c.clip()
            # An ellipse around the opposite corner.
            c.translate(x0 + x1 - x, y0 + y1 - y); c.scale(x1 - x0, y1 - y0); c.arc(0, 0, 1, 0, 7)
        c.fill(); c.restore()

# Lines with the slope of a hexagon: over the middle and at the top and the bottom they rise half of what they advance.
# `t` and `b` are the shoulders, and `u` and `d` the same above and below the center.
HEXAGON = {
    '0': 'MT Rt Rb MB Lb Lt o', '1': 'Lt MT MB', '2': 'Lt MT Rt Ru Ld LB RB', '3': 'Lt MT Rt Ru MC Rd Rb MB Lb', '4': 'LT Lu MC Ru|RT RB',
    '5': 'RT LT Lu Rd Rb MB Lb', '6': 'Rt MT Lt Lb MB Rb Rd MC Ld', '7': 'LT RT Ru MC MB', '8': 'MT Rt Ru MC Lu Lt o|MC Rd Rb MB Lb Ld o', '9': 'Lb MB Rb Rt MT Lt Lu MC Ru',
}
# In the large size the center is flat, as so many different slopes would leave no place for the icons.
LARGE_HEXAGON = HEXAGON | {
    '2': 'Lt MT Rt RC LC LB RB', '3': 'Lt MT Rt RC MC|MC RC Rb MB Lb', '4': 'LT LC RC|RT RB', '5': 'RT LT LC RC Rb MB Lb',
    '6': 'Rt MT Lt Lb MB Rb RC LC', '7': 'LT RT RC MC MB', '8': 'MT Rt RC LC Lt o|LC RC Rb MB Lb o', '9': 'Lb MB Rb Rt MT Lt LC RC',
}
def hexagon(c, figure):
    rise = (M - L) / 2 if CELLS == 3 else 14  # all of it in the first line
    y = {'T': T, 't': T + rise, 'u': C - rise, 'C': C, 'd': C + rise, 'b': B - rise, 'B': B}
    edge = 8 - WIDE / 2
    c.save(); c.rectangle(edge, 2, W - edge * 2, H - 4); c.clip()
    c.set_line_width(WIDE)
    cuts = []
    for text in (HEXAGON if CELLS == 3 else LARGE_HEXAGON)[figure].split('|'):
        words = text.split()
        closed = words[-1] == 'o'
        points = [(X[w[0]], y[w[1]]) for w in words if w != 'o']
        n = len(points)
        cuts += [(points[i - 1], points[i], points[(i + 1) % n]) for i in (range(n) if closed else range(1, n - 1))]
        if not closed:
            # The ends reach the edge, except those in the middle.
            ends = [toward(a, b, 0 if a == (M, C) else -9) for a, b in ((points[0], points[1]), (points[-1], points[-2]))]
            points = [ends[0]] + points[1:-1] + [ends[1]]
        for i, point in enumerate(points): (c.line_to if i else c.move_to)(*point)
        if closed: c.close_path()
        c.stroke()
    # A cut as thin as a dot in each corner, as in a stone.
    c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_line_width(CUT)
    for a, v, b in cuts:
        (ax, ay), (bx, by) = toward(v, a, 1), toward(v, b, 1)
        dx, dy = ax + bx - 2 * v[0], ay + by - 2 * v[1]
        if math.hypot(dx, dy) > 1.6: continue  # too sharp
        n = math.hypot(dx, dy) / (WIDE * .85)
        c.move_to(v[0] - dx / n, v[1] - dy / n); c.line_to(v[0] + dx / n, v[1] + dy / n); c.stroke()
    c.set_operator(cairo.OPERATOR_OVER)
    c.restore()
CUT = 1.3

def tracks(c, figure):
    """Three lines side by side along each stroke, from one end to the other."""
    line = .22 * WIDE
    wide = line * 5
    for points, closed in strokes(figure, TRACKS):
        for operator, width in ((cairo.OPERATOR_DEST_OUT, wide + 2), (cairo.OPERATOR_OVER, wide), (cairo.OPERATOR_DEST_OUT, line * 3), (cairo.OPERATOR_OVER, line)):
            c.set_operator(operator); c.set_line_width(width); trace(c, points, closed, wide); c.stroke()

def draw(figure, style):
    wide = WIDE / 2 if style == 'thin' else WIDE
    surface = cairo.ImageSurface(cairo.FORMAT_A8, W * ZOOM, H * ZOOM)
    c = cairo.Context(surface); c.scale(ZOOM, ZOOM); c.set_miter_limit(10)
    if style in ('mosaic', 'gems'): blocks(c, figure, style)
    elif style == 'tracks' and figure != '.': tracks(c, figure)
    elif style == 'hexagon' and figure != '.': hexagon(c, figure)
    elif style == 'segments':
        if figure == '.': c.rectangle(4, B - 4, 8, 8); c.fill()
        else: segments(c, figure)
    elif figure == '.':
        c.arc(8, B + (WIDE / 5 if style == 'thin' else 0), .3 * WIDE if style == 'thin' else WIDE / 2, 0, 7); c.fill()
    else:
        c.set_line_width(wide)
        for points, closed in strokes(figure): trace(c, points, closed, wide); c.stroke()
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    if style == 'sunset':
        # Whole at the top, and cut by lines that grow towards the bottom.
        count = round((B - C) / 8) + 1
        for i in range(-1, count): k = max(i + 1, 0) * 6 / count; c.rectangle(0, C + i * 8 - .5 - k * .25, W, 1 + k * .5)
        c.fill()
    surface.flush()
    image = Image.frombuffer('L', (surface.get_width(), surface.get_height()), bytes(surface.get_data()), 'raw', 'L', surface.get_stride(), 1)
    return image.resize((W, H), Image.BOX).point(lambda v: 255 if v >= 128 else 0)

def cells(style, letter):
    """Cells by their dots, and which of them make each figure."""
    names, figures = {}, {}
    for figure in list(FIGURES) + ['.']:
        image, rows = draw(figure, style), []
        for y in range(CELLS):
            row = []
            for x in range(1 if figure == '.' else CELLS):
                part = image.crop((x * 16, y * 32, x * 16 + 16, y * 32 + 32))
                dots = ''.join(f'{sum(1 << 15 - i for i in range(16) if part.getpixel((i, j))):04x}' for j in range(32))
                row.append('-' if not part.getbbox() else names.setdefault(dots, f'{letter}{len(names)}'))
            rows.append(','.join(row))
        figures[figure] = '/'.join(rows)
    return names, figures

if __name__ == '__main__':
    lines = []
    for style in STYLES:
        lines.append(style)
        for number, (letter, *kind) in enumerate([('s', 3, 10), ('l', 5, 12)]):
            size(*kind)
            names, figures = cells(style, letter)
            lines += [f'tile {name} {dots}' for dots, name in names.items()]
            lines += [f'figure {number} {figure} {text}' for figure, text in figures.items()]
            print(style, number, len(names), file=sys.stderr)
    (Path(__file__).parent.parent / 'src/figures.txt').write_text('\n'.join(lines) + '\n', newline='\n')
