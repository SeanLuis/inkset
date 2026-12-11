"""Viraje, the lane-board proposal for Lido Brava. Run with Python 3."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_tools'))
from specimen import fit, group, name_at, path, rect, save_case, type_line
from svglib import num

BLUE, TILE, FLOAT = '#123C95', '#F4F5E8', '#FF885C'
PALETTE = {'ink': BLUE, 'paper': TILE, 'float': FLOAT, 'black': '#000000'}
NAME = json.loads((HERE / 'name.json').read_text())
# Two tracks share a turn centre. The stagger at the left records the return leg.
RADIUS, INNER_RADIUS, WEIGHT = 36, 18, 10
TURN_BOX = (0, 0, 110, 72)

def track(cx, cy, r, weight, start, finish):
    inside = r - weight
    def arc(radius, direction):
        # Two cubic quadrants. End tangents are horizontal at both flat lanes.
        k = radius * .55228475
        s = direction
        return (f'C{num(cx+k)} {num(cy-s*radius)} {num(cx+radius)} {num(cy-s*k)} {num(cx+radius)} {cy}'
                f'C{num(cx+radius)} {num(cy+s*k)} {num(cx+k)} {num(cy+s*radius)} {cx} {num(cy+s*radius)}')
    return (f'M{start} {num(cy-r)}H{cx}'+arc(r, 1)+f'H{finish}L{num(finish+weight*.40)} {num(cy+inside)}H{cx}'
            +arc(inside, -1)+f'H{num(start-weight*.40)}Z')

def turn(reverse=False):
    weight = WEIGHT - (0.7 if reverse else 0)
    return track(74, 36, RADIUS, weight, 34, 0) + track(74, 36, INNER_RADIUS, weight, 62, 19)

def lockup(reverse=False):
    word = name_at(NAME, 108, 0, 193)
    return fit(turn(reverse), TURN_BOX, 0, 5, 87) + word

def board():
    b = [rect(0, 0, 1200, 730, BLUE),
         path(fit(lockup(True), LOCK_BOX, 49, 36, 324), TILE),
         type_line('PISCINA MUNICIPAL DE MAR', 1148, 59, 20, TILE, mono=True, anchor='end'),
         type_line('PASEO NORTE  /  VASO DE 25 m', 1148, 91, 17, TILE, mono=True, anchor='end'),
         rect(50, 137, 1100, 2, TILE),
         type_line('CALLE', 54, 204, 31, TILE, bold=True, spacing=4),
         type_line('04', 36, 476, 315, TILE, bold=True, spacing=-8),
         # A single lap approaches the end wall and returns. The T on the
         # pool floor and both arrows remain distinct in a one-colour print.
         type_line('IDA', 526, 218, 24, TILE, mono=True),
         type_line('VUELTA', 526, 490, 24, TILE, mono=True),
         path(track(915,344,103,22,545,551), FLOAT),
         path('M685 231L714 252L685 273Z', TILE),
         path('M574 415L539 436L574 457Z', TILE),
         rect(683,340,281,8,TILE), rect(958,313,8,62,TILE),
         rect(1055,216,6,257,TILE),
         type_line('PARED', 1080, 352, 19, TILE, mono=True),
         rect(0, 569, 1200, 161, TILE), rect(50, 600, 8, 100, FLOAT),
         type_line('SESIÓN', 84, 617, 19, BLUE, mono=True),
         type_line('Nado libre', 80, 687, 58, BLUE, bold=True),
         rect(644, 601, 2, 96, BLUE),
         type_line('HORARIO', 695, 617, 19, BLUE, mono=True),
         type_line('07:30 – 09:00', 691, 684, 55, BLUE, bold=True)]
    return b

def routes():
    # Control: swimmer over water. Lane end: the black T painted on the pool floor.
    swimmer = 'M6 16Q10 11 14 16T22 16T30 16V21Q26 25 22 21T14 21T6 21ZM10 12L17 5L23 8L22 11L18 9L14 14ZM25 4A3 3 0 1 0 25.01 4Z'
    shapes = [group(path(swimmer, BLUE), 'translate(54 68) scale(5)'),
              path('M362 98H486V115H436V191H412V115H362Z', BLUE),
              path(fit(turn(), TURN_BOX, 654, 94, 160), BLUE)]
    return [rect(0, 0, 900, 265, TILE), *shapes,
            type_line('Nadador', 75, 236, 24, BLUE),
            type_line('Fin de calle', 348, 236, 24, BLUE),
            type_line('Viraje', 682, 236, 24, BLUE, bold=True)]

LOCK_BOX = (0, 0, 301, NAME['bounds'][3] * 193 / NAME['bounds'][2])

if __name__ == '__main__':
    save_case(HERE, 'Viraje', PALETTE, {
        'viraje-symbol': (TURN_BOX, turn(), 'ink', 'positive', 16),
        'viraje-name': (NAME['bounds'], NAME['d'], 'ink', 'positive', 20),
        'viraje-lockup': (LOCK_BOX, lockup(), 'ink', 'positive', 24),
        'viraje-lockup-reversed': (LOCK_BOX, lockup(True), 'paper', 'negative', 24),
        'viraje-lockup-one-color': (LOCK_BOX, lockup(), 'black', 'one-color', 24)
    }, {'lane-board': (1200, 730, 'Viraje · Calle 04, nado libre de 07:30 a 09:00', board()),
        'routes': (900, 265, 'Tres lecturas para la piscina de mar', routes())},
        {'name': 'Archivo 800 v2.001, SIL OFL 1.1', 'setting': 'HarfBuzz kerning, tracking −28/1000 em, shear 0.21.'},
        {'viraje-lockup-reversed': ('viraje-lockup', .66, 'The light tracks are 0.7 units thinner before scaling.')})
