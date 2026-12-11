# Process video

The source of the Inkset promo film, a [HyperFrames](https://hyperframes.heygen.com) project: HTML, CSS and GSAP timelines that the `hyperframes` CLI previews in the browser and renders to MP4. The film runs 48.5 s at 1920 × 1080 and 24 fps. One line becomes the construction of the HANDOFF mark, the mark acts out a relay exchange, the eight steps of the method cut past, and eight more example identities are drawn stroke by stroke from their own master files.

[![HANDOFF on its construction grid on electric blue, tilted 1:3](poster.jpg)](renders/inkset-promo-24fps.mp4)

The finished render is [`renders/inkset-promo-24fps.mp4`](renders/inkset-promo-24fps.mp4) (H.264 and AAC, about 12.6 MB).

## Scenes

| Time (s) | Scene | What happens |
| --- | --- | --- |
| 0–4.5 | `open` | A line bursts into a construction: "Every mark starts as a line." |
| 4.5–12 | `build` | HANDOFF built from its generator's model: arcs, tangents, cuts, the 180° copy and the 1:3 tilt |
| 12–18.9 | `alive` | The two halves part and meet like a relay handoff, then the mark becomes a field |
| 18.9–24.9 | `steps` | Eight full-frame step words, one every 0.75 s |
| 24.9–38.1 | `brands` | Eight brands wiped in by a line, drawn stroke by stroke, then filled |
| 38.1–42.5 | `wall` | Nine identities on one wall |
| 42.5–48.5 | `end` | "Inkset" drawn, then the install command |

The brands are Viraje, Banco Vadal, Sietedientes, OXBOW, Lido Brava, Tessera, Ostra and Umbral Sur; the wall adds HANDOFF. All of them are fictional.

## In this folder

| Path | Contents |
| --- | --- |
| [`index.html`](index.html) | Root composition: the scene order and every audio clip with its timing |
| [`compositions/`](compositions/) | One HTML file per scene |
| [`make_brands.py`](make_brands.py) | Writes `compositions/brands.html` and `compositions/wall.html` from the SVG files in `assets/img/brands/`, inlining each one so its own paths can be drawn as lines |
| [`assets/img/brands/`](assets/img/brands/) | The nine brand marks used in the film, prepared from the examples' masters |
| [`assets/fonts/`](assets/fonts/) | Archivo 400 and 800 with its [licence](assets/fonts/OFL.txt) |
| [`assets/audio/`](assets/audio/) | Music bed, 19 voice clips and three pencil-sketch effects |
| [`SPEC.md`](SPEC.md) | Format, type, colour, the HANDOFF geometry and the scene timing |
| [`STORYLINES.md`](STORYLINES.md) | The storyline that was built and the two that were not |
| [`REVIEW.md`](REVIEW.md) | What was measured before release and what was not checked |
| [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md) | HyperFrames instructions for coding agents that edit the project |
| [`poster.jpg`](poster.jpg) | A still from the `build` scene |

## Preview and render

You need Node.js. The scripts in [`package.json`](package.json) pin `hyperframes@0.10.33` so the film re-renders the same way. Run them from this folder:

```sh
npm run dev       # open the HyperFrames Studio preview in the browser
npm run check     # lint, runtime, layout, motion and contrast checks
npm run render    # render the film to MP4
python3 make_brands.py   # rebuild brands.html and wall.html after a brand SVG changes
```

GSAP loads from the jsDelivr CDN, so the preview and the render need a network connection. The install command in the last scene asks for JetBrains Mono, which is not bundled in `assets/fonts/`.

## Audio licence

The music bed and the voiceover (ElevenLabs voice "Eric") were generated with ElevenLabs for this film. They are not covered by the Inkset licence and are not licensed for reuse outside this project. See [`NOTICE`](../../NOTICE). The Archivo font files are under the SIL Open Font License 1.1.

## Not checked

From [`REVIEW.md`](REVIEW.md):

- Listening. Loudness was measured (−18.6 LUFS integrated, −1.3 dBFS sample peak), not judged on speakers or a phone.
- Readability at phone width. Brand field labels are 44 px and had no separate phone pass.
