"""Sietedientes. Run from any directory with Python 3 to rebuild the case."""
import json
import math
from pathlib import Path
import struct
import wave

from geometry import MASTER, MICRO, TEETH, bird
from specimen import fit, group, name_at, path, rect, save_case, type_line
from svglib import num

HERE = Path(__file__).resolve().parent
INK, PAPER, GOLD, RULE = '#521D34', '#FBF0DB', '#DFC287', '#A87B80'
PALETTE = {'ink': INK, 'paper': PAPER, 'brass': GOLD, 'black': '#141214'}
NAME = json.loads((HERE/'name.json').read_text())
NOTES = ('DO','RE','MI','FA','SOL','LA','SI')
MELODY = (0,2,4,5,3,1,0)
INTERVALS = (0,2,4,5,7,9,11)
WORD_HEIGHT, LOCK_GAP = 15, 7
WORD_WIDTH = WORD_HEIGHT*NAME['bounds'][2]/NAME['bounds'][3]
LOCK = (0,0,MASTER.box[2]+LOCK_GAP+WORD_WIDTH,MASTER.height)

def lockup(reverse=False):
    return bird(MASTER,reverse)+name_at(NAME,MASTER.box[2]+LOCK_GAP,(MASTER.height-WORD_HEIGHT)/2,WORD_WIDTH)

def line(x1,y1,x2,y2,colour,width=1,dashed=False):
    dash = ' stroke-dasharray="4 5"' if dashed else ''
    return f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" stroke="{colour}" stroke-width="{width}"{dash}/>'

def circle(x,y,r,colour):
    return f'<circle cx="{num(x)}" cy="{num(y)}" r="{num(r)}" fill="{colour}"/>'

def place_symbol(x,y,width,colour,model=MASTER,reverse=False):
    return path(fit(bird(model,reverse),model.box,x,y,width),colour)

def routes():
    note='M10 4L24 0V18C24 24 15 25 15 20C15 17 18 15 21 15V5L13 7V22C13 28 4 29 4 24C4 21 7 19 10 19Z'
    crank='M0 13H12V1H23V5H16V17H4V25H0ZM21 0H32V6H21Z'
    body=[rect(0,0,900,265,'#FFFFFF')]
    for i,(label,drawing,box) in enumerate([('Nota',note,(4,0,20,28)),('Manivela',crank,(0,0,32,25)),('Pájaro de peine',bird(),MASTER.box)]):
        width=98*box[2]/box[3]
        body.extend([path(fit(drawing,box,150+300*i-width/2,49,width),'#191919'),
                     type_line(label,150+300*i,220,23,'#191919',anchor='middle')])
    return body

def construction():
    m=MASTER
    left,top,u=80,135,14
    x=lambda value:left+value*u
    y=lambda value:top+value*u
    right,base=x(m.box[2]),y(m.height)
    drawing=[rect(0,0,1200,650,PAPER),
             type_line('Construcción del pájaro',50,68,37,INK,bold=True),
             type_line('SIETEDIENTES  /  SÍMBOLO',1150,61,16,INK,mono=True,anchor='end'),
             line(50,90,1150,90,INK)]
    # Slot edges, shared slot axis, bounding box and circular centres only.
    guides=[]
    ys={0,m.head_r,m.height,m.height-m.chest_r}
    for i in range(TEETH):
        lead=m.head_r+i*(m.tooth+m.gap)
        ys.update((lead,lead+m.tooth))
    for ordinate in sorted(ys):
        guides.append(line(left-12,y(ordinate),right+10,y(ordinate),RULE,.65))
    for abscissa in (0,m.side-m.chest_r,m.head_x-m.head_r,m.slot_x,m.head_x,m.side,m.box[2]):
        guides.append(line(x(abscissa),top-10,x(abscissa),base+12,RULE,.8,True))
    guides.append(line(x(-1),y(m.head_r-1),x(m.height-m.head_r+1),y(m.height+1),RULE,1,True))
    for cx,cy,r in ((m.head_x,m.head_r,m.head_r),(m.side-m.chest_r,m.height-m.chest_r,m.chest_r)):
        guides.append(f'<circle cx="{x(cx)}" cy="{y(cy)}" r="{r*u}" fill="none" stroke="{RULE}" stroke-width="1" stroke-dasharray="4 5"/>')
        guides.append(line(x(cx)-6,y(cy),x(cx)+6,y(cy),RULE))
        guides.append(line(x(cx),y(cy)-6,x(cx),y(cy)+6,RULE))
    # Expose the exact master path under one uniform transformation.
    drawing.append(group(path(bird(),INK),f'translate({left} {top}) scale({u})'))
    drawing.append('<g id="construction-guides">'+''.join(guides)+'</g>')
    drawing.extend([line(left,base+36,right,base+36,INK),
                    line(left,base+29,left,base+43,INK),line(right,base+29,right,base+43,INK),
                    type_line(f'{num(m.box[2])} u', (left+right)/2,base+64,18,INK,mono=True,anchor='middle'),
                    type_line('45°',x(7),y(17),19,INK,mono=True),
                    type_line('Módulo',756,180,29,INK,bold=True),
                    type_line('1 u = luz entre dos dientes',756,218,20,INK),
                    line(756,244,1148,244,RULE)])
    rows=[('Dientes',f'{TEETH} × {num(m.tooth)} u'),('Paso',f'{num(m.tooth+m.gap)} u'),
          ('Eje de ranuras',f'x = {num(m.slot_x)} u'),('Cabeza / pecho',f'R{m.head_r} / R{m.chest_r}'),
          ('Ojo',f'Ø {num(2*m.eye[2])} u'),('Caja de tinta',f'{num(m.box[2])} × {num(m.height)} u')]
    for i,(label,value) in enumerate(rows):
        yy=285+i*47
        drawing.extend([type_line(label,756,yy,20,INK),type_line(value,1148,yy,19,INK,mono=True,anchor='end')])
    drawing.extend([line(50,595,1150,595,INK),type_line('Origen en el extremo superior izquierdo de la caja de tinta. Las puntas del ala comparten la diagonal de 45°.',50,628,18,INK)])
    return drawing

def tune_card():
    # Equal columns encode equal onsets. Pale dots are guides; solid dots sound.
    items=[rect(0,0,328,346,PAPER),type_line('AIRE PARA MANIVELA',24,36,12,INK,mono=True,spacing=1.4),
           line(24,51,304,51,INK),'<text x="21" y="112" fill="'+INK+'" font-family="Georgia,serif" font-style="italic" font-size="59">Alba</text>',
           type_line('N.º 01',302,105,16,INK,mono=True,anchor='end'),line(24,130,304,130,RULE)]
    for pitch,label in enumerate(NOTES):
        yy=261-pitch*17
        items.extend([type_line(label,25,yy+4,10,INK,mono=True),line(65,yy,299,yy,RULE,.65)])
        for i,note in enumerate(MELODY):
            items.append(circle(73+i*36,yy,5.7 if pitch==note else 1.3,INK if pitch==note else RULE))
    items.extend([line(24,285,304,285,INK),path(name_at(NAME,24,306,135),INK),
                  type_line('7 NOTAS',303,321,12,INK,mono=True,anchor='end')])
    return items

def application():
    # A parallel projection keeps all lettering on the plane of the lid.
    top_matrix='matrix(1 -.10 .25 .78 71 187)'
    defs='''<defs>
<linearGradient id="stage" x2="1" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#ECE2D0"/><stop offset="1" stop-color="#CDC2AE"/></linearGradient>
<linearGradient id="wood" x2="0" y2="1"><stop stop-color="#3B1724"/><stop offset=".6" stop-color="#632C3D"/><stop offset="1" stop-color="#381A28"/></linearGradient>
<linearGradient id="lid" x2="1" y2="1"><stop stop-color="#68344B"/><stop offset=".55" stop-color="#521D34"/><stop offset="1" stop-color="#411A2C"/></linearGradient>
<linearGradient id="metal" x2="0" y2="1"><stop stop-color="#8B683B"/><stop offset=".35" stop-color="#F4DBA2"/><stop offset=".70" stop-color="#C09757"/><stop offset="1" stop-color="#835D33"/></linearGradient>
<pattern id="linen" width="4" height="5" patternUnits="userSpaceOnUse"><path d="M0 1H4M1 0V5" fill="none" stroke="#FFFFFF" stroke-width=".55" opacity=".09"/></pattern>
<filter id="shade" x="-.3" y="-.5" width="1.8" height="2.2"><feGaussianBlur stdDeviation="13"/></filter></defs>'''
    lid='M20 0H645Q665 0 665 20V399Q665 419 645 419H20Q0 419 0 399V20Q0 0 20 0Z'
    plate=[path(lid,'url(#lid)'),path(lid,'url(#linen)'),
           '<rect x="13" y="13" width="639" height="393" rx="12" fill="none" stroke="#AF8890" stroke-width="1.5"/>',
           place_symbol(223,53,219,GOLD,reverse=True),path(name_at(NAME,77,214,511),PAPER),
           type_line('CAJAS DE MÚSICA',332,346,17,GOLD,mono=True,spacing=4,anchor='middle')]
    for x,y in ((25,25),(640,25),(25,394),(640,394)):
        plate.extend([circle(x,y,3.7,'#9E8254'),line(x-1.9,y+1,x+1.9,y-1,'#523B29',.9)])
    scene=[defs,rect(0,0,1200,720,'url(#stage)'),
           '<path d="M93 280L739 178L878 516L232 627Z" fill="#45352A" opacity=".32" filter="url(#shade)"/>']
    # Back and front share the cut silhouette of the lid, 65 px apart in depth.
    scene.append(group(group(path(lid,'#351A25'),top_matrix),'translate(0 65)'))
    scene.extend([path('M72 200L738 121L845 435V495Q845 507 831 511L190 575Q177 577 171 565L72 254Z','url(#wood)'),
                  path('M176 503L837 436V450L177 518Z','#361724'),
                  path('M178 519L835 452V454L178 521Z','#875560')])
    # The hand crank sits behind the music card. Its parallel highlights follow
    # the shaft and bend, leaving the handle and its attachment visible.
    scene.extend(['<ellipse cx="800" cy="341" rx="13" ry="20" fill="#35252A"/>',
                  '<path d="M799 340L859 331Q868 330 871 322L893 258Q896 250 906 248L940 243" fill="none" stroke="#715839" stroke-width="13" stroke-linecap="round"/>',
                  '<path d="M800 337L858 328Q865 327 867 321L890 257Q894 247 904 245L939 240" fill="none" stroke="#E5C58C" stroke-width="6" stroke-linecap="round"/>',
                  '<rect x="920" y="228" width="74" height="26" rx="12" transform="rotate(-9 920 228)" fill="#401C2C"/>',
                  group(''.join(plate),top_matrix)])
    card=group(''.join(tune_card()),'translate(803 330) rotate(7 164 173)')
    scene.extend(['<path d="M832 335L1155 372L1115 707L796 676Z" fill="#5C4F43" opacity=".25" filter="url(#shade)"/>',card])
    return scene

def sound():
    sr=22050
    beat=.40
    samples=[0.] * int(sr*((len(MELODY)-1)*beat+1.7))
    for i,pitch in enumerate(MELODY):
        frequency=523.251*2**(INTERVALS[pitch]/12)
        start=round(i*beat*sr)
        for j in range(min(int(1.7*sr),len(samples)-start)):
            t=j/sr
            attack=min(1,t/.003)
            note=sum(amp*math.exp(-t/tau)*math.sin(2*math.pi*frequency*ratio*t)
                     for ratio,amp,tau in ((1,1,.34),(2.004,.19,.19),(3.91,.12,.09),(6.12,.045,.055)))
            samples[start+j]+=attack*note
    scale=27000/max(abs(s) for s in samples)
    with wave.open(str(HERE/'alba.wav'),'wb') as out:
        out.setparams((1,2,sr,0,'NONE','not compressed'))
        out.writeframes(b''.join(struct.pack('<h',round(scale*s)) for s in samples))

if __name__=='__main__':
    save_case(HERE,'Sietedientes',PALETTE,{
        'bird':(MASTER.box,bird(),'ink','positive',26),
        'bird-black':(MASTER.box,bird(),'black','one-color',26),
        'bird-reversed':(MASTER.box,bird(reverse=True),'paper','negative',26),
        'bird-micro':(MICRO.box,bird(MICRO),'ink','positive',16),
        'name':(NAME['bounds'],NAME['d'],'ink','positive',18),
        'signature':(LOCK,lockup(),'ink','positive',32),
        'signature-reversed':(LOCK,lockup(True),'paper','negative',32)},
        {'routes':(900,265,'Estudio del sello a igual altura',routes()),
         'construction':(1200,650,'Retícula y cotas del pájaro de siete dientes',construction()),
         'tune-card':(328,346,'Alba · ficha de siete notas',tune_card()),
         'application':(1200,720,'Sietedientes · caja de manivela y ficha de Alba',application())},
        {'name':'Fraunces v1.000, SIL OFL 1.1. opsz 70, wght 585, SOFT 35, WONK 1.',
         'setting':'Kerning HarfBuzz; tracking −12/1000 em. Tittles redrawn as circles, radius 75/1000 em.'},
        {'bird-reversed':('bird',.2,'Canales abiertos 0,12 u por lado, ojo ampliado 0,12 u.'),
         'signature-reversed':('signature',.2,'Misma compensación del símbolo en la firma.')})
    # The reduced model has its own geometry family. Positive, one-ink and
    # reversed versions of the full symbol share the full-size reference.
    manifest_file = HERE/'brand.json'
    manifest = json.loads(manifest_file.read_text())
    for filename, entry in manifest['files'].items():
        stem = Path(filename).stem
        if stem == 'bird-micro':
            entry['mark'] = 'reduced-comb'
        elif stem in ('bird','bird-black','bird-reversed'):
            entry['mark'] = 'full-comb'
            entry['micro'] = 'masters/bird-micro.svg'
    manifest_file.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    sound()
