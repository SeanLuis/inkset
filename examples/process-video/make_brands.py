"""Build compositions/brands.html and compositions/wall.html from the brand masters.

Each master SVG is inlined so its own paths can be drawn as lines, then filled.
Run from this folder: python3 make_brands.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "assets/img/brands"

# name, field, ground, ink, sweep line, file, max box (w, h)
BRANDS = [
    ("Viraje", "Seawater pool", "#123C95", "#F4F5E8", "#FF885C", "viraje.svg", (1180, 300)),
    ("Banco Vadal", "Oyster co-op", "#183D36", "#F0EBD4", "#F0EBD4", "banco-vadal.svg", (1240, 240)),
    ("Sietedientes", "Music boxes", "#521D34", "#FBF0DB", "#DFC287", "sietedientes.svg", (1180, 260)),
    ("OXBOW", "River freight", "#FFC20E", "#14181B", "#2557D6", "oxbow.svg", (1240, 260)),
    ("Lido Brava", "City pool", "#0A6EBD", "#F2F6F7", "#F2F6F7", "lido-brava.svg", (700, 470)),
    ("Tessera", "Mosaic conservators", "#F3F4F1", "#1F3B7A", "#C79A3B", "tessera.svg", (700, 480)),
    ("Ostra", "Oyster growers", "#E3E9E8", "#1D2B31", "#E8582A", "ostra.svg", (700, 480)),
    ("Umbral Sur", "Reading room", "#F4F6F3", "#1F4D3F", "#5A3E9B", "umbral-sur.svg", (700, 470)),
]
WALL = [("HANDOFF", "#F3F3EF", "handoff.svg", 0.5)] + [(b[0], b[2], b[5], 0.62 if b[6][1] > 400 else 0.8) for b in BRANDS]


def master(name):
    text = (SRC / name).read_text()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', text).group(1).split()]
    inner = re.search(r"<svg[^>]*>(.*)</svg>", text, re.S).group(1)
    inner = re.sub(r"<title[^>]*>.*?</title>|<desc[^>]*>.*?</desc>", "", inner, flags=re.S)
    inner = inner.replace(' id="', ' data-id="')  # master ids would clash once inlined
    inner = re.sub(r"<(path|circle|rect|ellipse|polygon|polyline|line)\b", r'<\1 pathLength="1" class="br-p"', inner)
    return vb, inner


def brands_html():
    layers, js = [], []
    for i, (name, field, ground, ink, line, fname, (mw, mh)) in enumerate(BRANDS):
        vb, inner = master(fname)
        s = min(mw / vb[2], mh / vb[3])
        w, h = vb[2] * s, vb[3] * s
        sw = 2.6 / s
        layers.append(f'''    <div class="br-layer" id="br-l{i}" style="background:{ground};color:{ink}">
      <svg class="br-mark" id="br-m{i}" viewBox="{' '.join(f'{v:g}' for v in vb)}" style="left:{960 - w / 2:.1f}px;top:{450 - h / 2:.1f}px;width:{w:.1f}px;height:{h:.1f}px" aria-hidden="true"><g class="br-g" stroke="{ink}" stroke-width="{sw:.4f}">{inner}</g></svg>
      <div class="br-name">{name}</div>
      <div class="br-field">{field}</div>
    </div>
    <div class="br-line" id="br-s{i}" data-layout-allow-overflow style="background:{line}"></div>''')
        t = round(1.6 + i * 1.45, 2)
        js.append(f'''    tl.fromTo("#br-l{i}", {{ clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.32, ease: "power2.inOut" }}, {t});
    tl.fromTo("#br-s{i}", {{ x: -40 }}, {{ x: 1960, duration: 0.32, ease: "power2.inOut" }}, {t});
    tl.to("#br-m{i} .br-p", {{ strokeDashoffset: 0, duration: 0.6, ease: "power2.inOut", stagger: {{ amount: 0.25 }} }}, {round(t + 0.15, 2)});
    tl.to("#br-m{i} .br-g", {{ fillOpacity: 1, duration: 0.22, ease: "power2.out" }}, {round(t + 0.72, 2)});
    tl.to("#br-m{i} .br-g", {{ attr: {{ "stroke-width": 0 }}, duration: 0.22 }}, {round(t + 0.8, 2)});
    tl.fromTo("#br-l{i} .br-name", {{ x: 140, opacity: 0, filter: "blur(12px)" }}, {{ x: 0, opacity: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }}, {round(t + 0.3, 2)});
    tl.fromTo("#br-l{i} .br-field", {{ opacity: 0 }}, {{ opacity: 0.75, duration: 0.2 }}, {round(t + 0.45, 2)});''')
    return f'''<template>
  <style>
    @font-face {{ font-family: "Archivo"; src: url("assets/fonts/Archivo-400.ttf"); font-weight: 400; }}
    @font-face {{ font-family: "Archivo"; src: url("assets/fonts/Archivo-800.ttf"); font-weight: 800; }}
    #root {{ position: absolute; inset: 0; font-family: "Archivo", sans-serif; overflow: hidden; background: #0b0c0d; }}
    .br-intro {{ position: absolute; left: 120px; font-size: 200px; font-weight: 800; letter-spacing: -0.05em; line-height: 1; color: #f3f3ef; white-space: nowrap; }}
    #br-i1 {{ top: 260px; }} #br-i2 {{ top: 500px; color: #2e5bff; }}
    .br-layer {{ position: absolute; inset: 0; clip-path: inset(0 100% 0 0); }}
    .br-mark {{ position: absolute; overflow: visible; }}
    .br-g {{ fill-opacity: 0; stroke-linejoin: round; }}
    .br-p {{ stroke-dasharray: 1 2; stroke-dashoffset: 1; }}
    .br-name {{ position: absolute; left: 124px; top: 800px; font-size: 128px; font-weight: 800; letter-spacing: -0.045em; line-height: 1; white-space: nowrap; }}
    .br-field {{ position: absolute; right: 128px; top: 850px; font-size: 44px; font-weight: 800; opacity: 0; }}
    .br-line {{ position: absolute; left: 0; top: 0; width: 16px; height: 1080px; margin-left: -8px; }}
  </style>
  <div id="root" data-composition-id="brands" data-width="1920" data-height="1080">
    <div class="br-intro" id="br-i1">Same method.</div>
    <div class="br-intro" id="br-i2">Any brand.</div>
{chr(10).join(layers)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    gsap.set(".br-line", {{ x: -40 }});
    tl.fromTo("#br-i1", {{ opacity: 0, x: -140, filter: "blur(12px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }}, 0.05);
    tl.fromTo("#br-i2", {{ opacity: 0, scale: 1.35, transformOrigin: "0% 50%", filter: "blur(12px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }}, 0.45);
{chr(10).join(js)}
    tl.set(".br-intro", {{ opacity: 0 }}, 2.0);
    window.__timelines["brands"] = tl;
  </script>
</template>
'''


def wall_html():
    cells, js = [], []
    dirs = [(-1, 0), (0, -1), (1, 0), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1)]
    for i, (name, ground, fname, frac) in enumerate(WALL):
        r, c = divmod(i, 3)
        cells.append(f'''    <div class="wl-cell" id="wl-c{i}" style="left:{c * 640}px;top:{r * 360}px;background:{ground}"><img src="assets/img/brands/{fname}" style="max-width:{int(560 * frac)}px;max-height:{int(300 * frac)}px" alt="{name}" /></div>''')
        dx, dy = dirs[i]
        js.append(f'    tl.fromTo("#wl-c{i}", {{ x: {dx * 700}, y: {dy * 420}, opacity: 0 }}, {{ x: 0, y: 0, opacity: 1, duration: 0.55, ease: "expo.out" }}, {round(0.05 + i * 0.07, 2)});')
    return f'''<template>
  <style>
    @font-face {{ font-family: "Archivo"; src: url("assets/fonts/Archivo-800.ttf"); font-weight: 800; }}
    #root {{ position: absolute; inset: 0; font-family: "Archivo", sans-serif; overflow: hidden; background: #0b0c0d; }}
    #wl-grid {{ position: absolute; inset: 0; }}
    .wl-cell {{ position: absolute; width: 640px; height: 360px; display: flex; align-items: center; justify-content: center; }}
    .wl-cell img {{ display: block; width: auto; height: auto; }}
    #wl-band {{ position: absolute; left: 0; right: 0; top: 440px; height: 200px; background: #0b0c0d; transform-origin: 50% 50%; display: flex; align-items: center; justify-content: center; }}
    #wl-text {{ font-size: 110px; font-weight: 800; letter-spacing: -0.045em; color: #f3f3ef; white-space: nowrap; }}
    #wl-text b {{ color: #2e5bff; }}
  </style>
  <div id="root" data-composition-id="wall" data-width="1920" data-height="1080">
    <div id="wl-grid">
{chr(10).join(cells)}
    </div>
    <div id="wl-band"><div id="wl-text">Nine identities. <b>One method.</b></div></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
    tl.fromTo("#wl-grid", {{ scale: 1.12 }}, {{ scale: 1, duration: 3.6, ease: "power1.out" }}, 0);
    tl.fromTo("#wl-band", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.35, ease: "expo.out" }}, 1.0);
    tl.fromTo("#wl-text", {{ opacity: 0, filter: "blur(10px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.25, ease: "power4.out" }}, 1.15);
    tl.to("#wl-band", {{ scaleX: 1, scaleY: 6, duration: 0.45, ease: "power3.in" }}, 3.9);
    tl.to("#wl-text", {{ opacity: 0, filter: "blur(10px)", duration: 0.2, ease: "power3.in" }}, 3.9);
    window.__timelines["wall"] = tl;
  </script>
</template>
'''


if __name__ == "__main__":
    (HERE / "compositions/brands.html").write_text(brands_html())
    (HERE / "compositions/wall.html").write_text(wall_html())
    print("wrote brands.html and wall.html")
