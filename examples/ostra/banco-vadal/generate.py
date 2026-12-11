"""Banco Vadal. Draw the oyster valves, harvest ticket and one-ink stamp together."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_tools'))
sys.path.insert(0, str(HERE.parent))
from emblem import bezier_path, catmull_closed, ribbon
from specimen import fit, group, name_at, path, rect, save_case, type_line
from svglib import num

INK, STOCK, CRATE, RED = '#183D36', '#F0EBD4', '#31594C', '#8A3628'
PALETTE = {'ink': INK, 'paper': STOCK, 'crate': CRATE, 'lot': RED, 'black': '#000000'}
NAME = json.loads((HERE / 'name.json').read_text())
# Hinge at upper left, flared lower lip, smaller overlapping chips on the outside.
EDGE = [(28,12),(35,5),(43,9),(47,16),(58,18),(65,27),(78,31),(81,40),
        (93,46),(94,55),(102,62),(99,70),(103,78),(96,85),(96,91),
        (85,94),(79,101),(70,100),(57,104),(47,100),(39,101),(31,94),
        (24,92),(22,83),(17,78),(18,68),(13,61),(17,53),(15,46),
        (20,40),(19,31),(24,24)]
HINGE = (34, 13)
OUTER = catmull_closed(EDGE, 4)
SHELL_BOX = (12, 4, 92, 101)
LAYERS = (.95, .88, .77, .65, .52, .39, .28, .17)

def at(t, scale):
    """Grow from the hinge. Uneven deposition shifts each plate sideways."""
    index = t * len(OUTER)
    a, b = OUTER[int(index) % len(OUTER)], OUTER[(int(index)+1) % len(OUTER)]
    frac = index % 1
    p = (a[0]+(b[0]-a[0])*frac, a[1]+(b[1]-a[1])*frac)
    drift = math.sin(scale*math.pi)
    return (HINGE[0]+(p[0]-HINGE[0])*scale+7*drift,
            HINGE[1]+(p[1]-HINGE[1])*scale-1.8*drift)

def oyster(small=False, reverse=False):
    # The burin cuts stop before the hinge. The outer cut forms an unbroken rim.
    outline = bezier_path(EDGE, closed=True)
    if small:
        # Two short, blunt-ended incisions, pulled away from the rim so each
        # remains an enclosed counter when rasterised or cut in rubber.
        crescents = (
            [(32,25),(34,33),(39,38),(46,40),(53,39),(58,36)],
            [(24,53),(29,62),(37,70),(48,75),(62,77),(75,74),(87,65)],
        )
        return outline + ''.join(ribbon(curve, 5.6 + (.45 if reverse else 0),
                                        .60, step=3.8, orient=-1) for curve in crescents)
    cuts = []
    for i, scale in enumerate(LAYERS):
        start = .16 + .035*math.cos(i)
        stop = .86 + .04*math.sin(i)
        points = [at(start+(stop-start)*j/64, scale) for j in range(65)]
        width = 2.6 if i in (2,4,6) else 1.65
        cuts.append(ribbon(points, width + (.45 if reverse else 0), .15, step=3.8, orient=-1))
    # Oblique graver cuts in three exposed growth bands. They taper to the lip.
    for j, (lo, hi) in enumerate(((.78,.865),(.665,.75),(.545,.63))):
        for i in range(17):
            t = .24+i*.026+j*.003
            points = [at(t+.011*k/5, lo+(hi-lo)*k/5) for k in range(6)]
            cuts.append(ribbon(points, 1.15, step=1.6, point=True, orient=-1))
    return outline+''.join(cuts)

def lockup(reverse=False):
    return fit(oyster(True, reverse), SHELL_BOX, 1, 0, 48) + name_at(NAME, 66, 3, 294)

LOCK_BOX = (0, 0, 360, 53)

def flat_ticket():
    # Working stock with a clipped left end and detachable right-hand counterfoil.
    tag = 'M38 0H1052V480H38L0 442V38Z'
    panel = [path(tag, STOCK), path('M43 12H1040V468H43L12 437V43Z', INK),
             path('M45 15H1037V465H45L15 435V45Z', STOCK),
             type_line('COOPERATIVA OSTRÍCOLA', 72, 61, 16, INK, mono=True, spacing=2.2),
             type_line('RÍA DE VADAL', 789, 61, 16, INK, mono=True, anchor='end', spacing=2.2),
             rect(70, 82, 723, 2, INK), rect(70, 88, 723, 1, INK),
             path(name_at(NAME, 69, 109, 722), INK),
             path(fit(oyster(), SHELL_BOX, 103, 249, 145), INK),
             type_line('Ostra de fondo', 280, 284, 39, INK, bold=True),
             type_line('Banco de origen', 283, 334, 16, INK, mono=True),
             type_line('Punta Leste', 490, 335, 25, INK),
             rect(283, 351, 505, 1, INK),
             type_line('Recolección', 283, 385, 16, INK, mono=True),
             type_line('12 octubre', 490, 386, 25, INK),
             rect(70, 422, 723, 2, INK),
             type_line('ETIQUETA DE COSECHA', 71, 449, 14, INK, mono=True, spacing=2),
             type_line('LOTE 018', 789, 449, 14, INK, mono=True, anchor='end'),
             path(name_at(NAME, 863, 40, 150), RED),
             rect(873, 81, 133, 2, RED),
             type_line('LOTE', 939, 141, 18, RED, mono=True, anchor='middle', spacing=3),
             type_line('018', 939, 220, 71, RED, bold=True, anchor='middle', spacing=-4),
             rect(873, 251, 133, 1, RED),
             type_line('24', 939, 329, 63, RED, bold=True, anchor='middle'),
             type_line('OSTRAS', 939, 362, 17, RED, mono=True, anchor='middle', spacing=2),
             rect(873, 389, 133, 1, RED),
             type_line('PUNTA LESTE', 939, 418, 15, RED, mono=True, anchor='middle'),
             type_line('12 OCT', 939, 446, 17, RED, mono=True, anchor='middle', spacing=2)]
    for y in range(0,480,17):
        panel.append(rect(838, y, 2, 8, CRATE))
    # Eyelet drilled through the ticket and a short piece of packing twine.
    panel.append('<circle cx="39" cy="240" r="10" fill="'+INK+'"/>')
    panel.append('<circle cx="39" cy="240" r="6" fill="'+CRATE+'"/>')
    return panel

def ticket():
    body = [rect(0,0,1200,730,CRATE)]
    for y in [121, 398, 674]:
        body.extend([rect(0,y,1200,4,INK),rect(0,y+4,1200,2,'#426659')])
    # Show both parts of the very same artwork after detachment.
    body.append('<defs><clipPath id="ticket-body"><rect width="839" height="480"/></clipPath>'
                '<clipPath id="ticket-stub"><rect x="839" width="213" height="480"/></clipPath></defs>')
    artwork = ''.join(flat_ticket())
    main = f'<g clip-path="url(#ticket-body)">{artwork}</g>'
    stub = f'<g clip-path="url(#ticket-stub)">{artwork}</g>'
    body.append(group(main, 'translate(75 120) rotate(-3 526 240)'))
    body.append(group(stub, 'translate(112 126) rotate(3 940 240)'))
    for dy, color, width in [(3, INK, 6), (0, '#CCA874', 5)]:
        body.append(f'<path d="M-8 {416+dy}Q48 {422+dy} 115 {386+dy}" fill="none" stroke="{color}" stroke-width="{width}"/>')
    return body

def routes():
    pearl = '<path d="M20 54Q39 99 81 57Q51 72 20 54ZM23 48Q52 -7 79 48Q55 36 23 48Z" fill="'+INK+'"/><circle cx="52" cy="49" r="8" fill="'+INK+'"/>'
    return [rect(0,0,900,265,STOCK),group(pearl,'translate(76 55) scale(1.35)'),
            group(path('M16 15H121V104H16Z M26 25V94H111V25Z M36 39H99V46H36Z M36 57H87V64H36Z M36 76H69V83H36Z',INK),'translate(365 58) scale(1.05)'),
            path(fit(oyster(), SHELL_BOX, 667, 52, 119),INK),
            type_line('Perla',119,231,24,INK), type_line('Registro',390,231,24,INK),
            type_line('Valva',694,231,24,INK,bold=True)]

if __name__ == '__main__':
    save_case(HERE, 'Banco Vadal', PALETTE, {
        'banco-vadal-engraving': (SHELL_BOX, oyster(), 'ink', 'positive', 128),
        'banco-vadal-stamp': (SHELL_BOX, oyster(True), 'black', 'one-color', 32),
        'banco-vadal-name': (NAME['bounds'], NAME['d'], 'ink', 'positive', 24),
        'banco-vadal-lockup': (LOCK_BOX, lockup(), 'ink', 'positive', 32),
        'banco-vadal-lockup-reversed': (LOCK_BOX, lockup(True), 'paper', 'negative', 32)
    }, {'harvest-ticket': (1200,730,'Banco Vadal · Ostra de fondo, lote 018, 24 ostras',ticket()),
        'ticket-artwork': (1052,480,'Banco Vadal · Etiqueta y talón',flat_ticket()),
        'routes': (900,265,'Tres lecturas para la cooperativa de Vadal',routes())},
        {'name': 'Alegreya Regular and Italic v2.009, SIL OFL 1.1',
         'setting': 'HarfBuzz kerning, tracking −16/1000 em, 230/1000 em added between words.'},
        {'banco-vadal-lockup-reversed': ('banco-vadal-lockup', .2, 'Both growth cuts gain 0.45 units before scaling.')})
