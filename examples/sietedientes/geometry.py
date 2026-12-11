"""The wing, head and belly share one coordinate model. One unit is the gap."""
from dataclasses import dataclass
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_tools'))
from svglib import num

TEETH = 7

@dataclass(frozen=True)
class Comb:
    head_r: float
    head_x: float
    chest_r: float
    beak: float
    tooth: float
    gap: float
    slot_x: float
    eye: tuple

    @property
    def side(self):
        return self.head_x + self.head_r

    @property
    def height(self):
        return self.head_r + TEETH*self.tooth + (TEETH-1)*self.gap

    @property
    def box(self):
        return (0, 0, self.side+self.beak, self.height)

MASTER = Comb(6, 29, 14, 6, 2, 1, 24, (30, 4, 1))
MICRO = Comb(3, 19, 8, 4, 1, 1, 15, (19, 3, 1.25))

def xy(x,y):
    return f'{num(x)} {num(y)}'

def arc(cx, cy, radius, start, sweep):
    """Cubic circular arcs with exact endpoints and tangent directions."""
    count = math.ceil(abs(sweep)/90)
    step = math.radians(sweep/count)
    angle = math.radians(start)
    k = 4/3 * math.tan(step/4)
    commands = []
    for _ in range(count):
        c, s = math.cos(angle), math.sin(angle)
        angle += step
        d, t = math.cos(angle), math.sin(angle)
        commands.append('C' + ' '.join((xy(cx+radius*(c-k*s),cy+radius*(s+k*c)),
                                       xy(cx+radius*(d+k*t),cy+radius*(t-k*d)),
                                       xy(cx+radius*d,cy+radius*t))))
    return ''.join(commands)

def bird(model=MASTER, reverse=False):
    m = model
    chest_y = m.height-m.chest_r
    shape = [f'M0 {num(m.head_r)}H{num(m.head_x-m.head_r)}',
             arc(m.head_x,m.head_r,m.head_r,180,180),
             f'H{num(m.box[2])}L{xy(m.side,m.head_r+m.beak/2)}V{num(chest_y)}',
             arc(m.side-m.chest_r,chest_y,m.chest_r,0,90),
             f'H{num(m.height-m.head_r)}']
    # Every free end lies on x = y - head_r. Slot endpoints share x = slot_x.
    widen = .12 if reverse else 0
    for i in range(TEETH-1,0,-1):
        lower = m.head_r+i*(m.tooth+m.gap)+widen
        upper = lower-m.gap-2*widen
        shape.extend([f'L{xy(lower-m.head_r,lower)}H{num(m.slot_x)}',
                      arc(m.slot_x,(lower+upper)/2,(lower-upper)/2,90,-180),
                      f'H{num(upper-m.head_r)}'])
    cx,cy,r = m.eye
    r += widen
    shape.extend(['Z','M'+xy(cx+r,cy),arc(cx,cy,r,0,-360),'Z'])
    return ''.join(shape)
