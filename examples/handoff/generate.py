"""HANDOFF. Build the single-colour symbol, its construction and the route study."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '_tools'))
from svglib import num, svg_doc, write

R, r = 11, 5
THICKNESS = R-r
LONG, SHORT = 15, 8                 # straight reaches beyond the arc centre
SPAN, RISE = 26, 8                  # spacing of the two centres before inclination
TILT = math.atan(1/3)
A, B = (0,0), (SPAN,-RISE)
MID = (SPAN/2,-RISE/2)

def rotate(x,y):
    return (x*math.cos(TILT)+y*math.sin(TILT), -x*math.sin(TILT)+y*math.cos(TILT))

AX, AY = rotate(*A)
BX, BY = rotate(*B)
# The outside extrema lie on the circular backs, not on the free terminals.
BOX = (AX-R, BY-R, BX-AX+2*R, AY-BY+2*R)

def coord(p):
    return ' '.join(num(v) for v in p)

def half(turned):
    def at(x,y):
        if turned:
            x,y=2*MID[0]-x,2*MID[1]-y
        return coord(rotate(x,y))
    def quarter(rad,sweep,x,y):
        return f'A{rad} {rad} 0 0 {sweep} {at(x,y)}'
    return ''.join(('M',at(LONG,-R),'L',at(LONG-THICKNESS,-r),'L',at(0,-r),
                    quarter(r,0,-r,0),quarter(r,0,0,r),'L',at(SHORT,r),
                    'L',at(SHORT-THICKNESS,R),'L',at(0,R),
                    quarter(R,1,-R,0),quarter(R,1,0,-R),'Z'))

SYMBOL = half(False)+' '+half(True)

def label(s,x,y,size=18,mono=False,anchor='start',bold=False):
    font='Menlo,Consolas,monospace' if mono else 'Helvetica Neue,Arial,sans-serif'
    return (f'<text x="{num(x)}" y="{num(y)}" text-anchor="{anchor}" font-family="{font}" '
            f'font-weight="{700 if bold else 400}" font-size="{size}" fill="#171717">{s}</text>')

def line(a,b,hue,width=1,dash=False):
    style=' stroke-dasharray="5 5"' if dash else ''
    return f'<path d="M{coord(a)}L{coord(b)}" fill="none" stroke="{hue}" stroke-width="{width}"{style}/>'

def placement(x,y,s):
    return f'translate({num(x-s*BOX[0])} {num(y-s*BOX[1])}) scale({s:.7f})'

def master_at(x,y,s,ink='#000000'):
    return f'<path d="{SYMBOL}" fill="{ink}" transform="{placement(x,y,s)}"/>'

def sheet():
    w,h=1200,650
    scale=7.6
    left,top= (600-BOX[2]*scale)/2, 175
    right=600+left
    body=['<rect width="1200" height="650" fill="#FFFFFF"/>',
          label('HANDOFF',48,70,43,bold=True),
          label('ATLETISMO  /  RELEVOS',1152,65,16,mono=True,anchor='end'),
          line((48,97),(1152,97),'#222222'),label('Símbolo',48,137,19),
          label('Construcción',635,137,19),line((600,122),(600,493),'#DADADA'),
          master_at(left,top,scale)]
    # Guide endpoints live in the same unrotated coordinates as the two halves.
    def page(p):
        x,y=rotate(*p)
        return (right+(x-BOX[0])*scale,top+(y-BOX[1])*scale)
    def guide(a,b,dash=False):
        return line(page(a),page(b),'#999999',1,dash)
    for cx,cy,sign in ((0,0,1),(SPAN,-RISE,-1)):
        px,py=page((cx,cy))
        for radius in (r,R):
            body.append(f'<circle cx="{num(px)}" cy="{num(py)}" r="{num(radius*scale)}" fill="none" stroke="#999999" stroke-dasharray="4 4"/>')
        for yy in (-R,-r,r,R):
            body.append(guide((cx-sign*4,cy+yy),(cx+sign*(LONG+3),cy+yy)))
        body.append(guide((cx,cy-R-2),(cx,cy+R+2),True))
        for tip,yy in ((LONG,-R),(SHORT,r)):
            xt,yt=cx+sign*tip,cy+sign*yy
            body.append(guide((xt+sign*2,yt-sign*2),(xt-sign*(THICKNESS+2),yt+sign*(THICKNESS+2)),True))
        body.extend([line((px-4,py),(px+4,py),'#000000'),line((px,py-4),(px,py+4),'#000000')])
    body.append(f'<path d="{SYMBOL}" fill="#EEEEEE" fill-opacity=".68" stroke="#000000" stroke-width=".25" transform="{placement(right,top,scale)}"/>')
    for i,(cx,cy) in enumerate((A,B)):
        px,py=page((cx,cy))
        body.append(label("A" if i==0 else "B",px+6,py+17,12,True))
    mx,my=page(MID)
    body.extend([line(page(A),page(B),'#777777',1,True),
                 f'<circle cx="{num(mx)}" cy="{num(my)}" r="3" fill="#111111"/>',
                 line((48,510),(1152,510),'#222222'),
                 label('Reducción a 1×',48,550,18),
                 label('Arcos concéntricos',635,550,17),label(f'R{R} / R{r} u',1152,550,17,True,'end'),
                 label('Grosor de banda',635,582,17),label(f'{THICKNESS} u',1152,582,17,True,'end'),
                 label('Cortes / inclinación',635,614,17),label(f'45° / {math.degrees(TILT):.1f}°'.replace('.',','),1152,614,17,True,'end')])
    for x,size in ((52,16),(176,24),(308,32)):
        s=size/BOX[3]
        body.extend([master_at(x,595-size,s),label(f'{size} px',x,620,13,mono=True)])
    return svg_doc(f'0 0 {w} {h}','HANDOFF · Símbolo en negro y retícula',body)

def routes():
    runners='M0 19L14 1H27L13 19ZM18 19L32 1H39L25 19Z'
    zone='M0 0H11V4H4V15H11V19H0ZM26 0H37V19H26V15H33V4H26Z'
    body=['<rect width="900" height="240" fill="#FFFFFF"/>']
    for i,(name,d,box) in enumerate((('Velocidad',runners,(0,1,39,18)),('Zona de cambio',zone,(0,0,37,19)),('Entrega',SYMBOL,BOX))):
        s=96/box[3]
        x=150+300*i-s*(box[0]+box[2]/2)
        y=48-s*box[1]
        body.extend([f'<path transform="translate({num(x)} {num(y)}) scale({s:.7f})" d="{d}"/>',
                     label(name,150+300*i,209,19,anchor='middle')])
    return svg_doc('0 0 900 240','Comparación de siluetas a igual altura',body)

if __name__=='__main__':
    master=svg_doc(coord(BOX),'HANDOFF · símbolo', [f'<path fill="#000000" d="{SYMBOL}"/>'])
    files={'masters/handoff.svg':master,'symbol-study.svg':sheet(),'routes.svg':routes()}
    for key,svg in files.items():
        files[key]=svg.replace('"title"',f'"handoff-{Path(key).stem}-title"')
    inventory={k:{'role':'one-color','min_size':16,'padding':0} if k.startswith('masters/') else {'role':'sheet'} for k in files}
    manifest=dict(brand='HANDOFF',status='propuesta',palette={'ink':'#000000','paper':'#FFFFFF'},files=inventory)
    files['brand.json']=json.dumps(manifest,indent=2,ensure_ascii=False)+'\n'
    write(HERE,files)
