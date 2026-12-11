"""Place frozen outline lettering and prepare stand-alone artwork for the case studies."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from svglib import num, svg_doc, transform_path, write

def path(d, colour):
    return f'<path d="{d}" fill="{colour}"/>'

def rect(x, y, width, height, colour):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{colour}"/>'

def group(body, transform):
    return f'<g transform="{transform}">{body}</g>'

def fit(d, box, x, y, width):
    """Map absolute path coordinates into the target's visible width."""
    left, top, old_width, _ = box
    scale = width / old_width
    return transform_path(d, lambda p: (x + (p[0] - left) * scale, y + (p[1] - top) * scale))

def type_line(text, x, y, size, colour, *, bold=False, mono=False, spacing=0, anchor="start"):
    family = 'Menlo,Consolas,monospace' if mono else 'Arial,Helvetica,sans-serif'
    return (f'<text x="{x}" y="{y}" fill="{colour}" font-family="{family}" '
            f'font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" '
            f'letter-spacing="{spacing}">{escape(text)}</text>')

def name_at(setting, x, y, width):
    return fit(setting['d'], setting['bounds'], x, y, width)

def save_case(folder, name, palette, assets, sheets, typography, optical):
    """assets carry (box, outline, colour role, file role, minimum visible height)."""
    files, manifest = {}, {}
    for stem, (box, drawing, ink, role, minimum) in assets.items():
        key = f'masters/{stem}.svg'
        files[key] = svg_doc(' '.join(num(v) for v in box), f'{name} · {stem}', [path(drawing, palette[ink])])
        manifest[key] = {'role': role, 'min_size': minimum}
    for stem, (original, delta, reason) in optical.items():
        manifest[f'masters/{stem}.svg']['optical_variant'] = {
            'of': f'masters/{original}.svg', 'max_delta': delta, 'reason': reason}
    for stem, (w, h, title, body) in sheets.items():
        key = f'{stem}.svg'
        files[key] = svg_doc(f'0 0 {w} {h}', title, body)
        manifest[key] = {'role': 'sheet'}
    for filename, svg in files.items():
        label_id = f'{folder.name}-{Path(filename).stem}-title'
        files[filename] = svg.replace('"title"', f'"{label_id}"')
    files['brand.json'] = json.dumps(dict(brand=name, version='1.0', status='propuesta ficticia',
        palette=palette, typography=typography, files=manifest), ensure_ascii=False, indent=2)+'\n'
    write(Path(folder), files)
