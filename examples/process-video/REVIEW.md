# Review · Inkset promo

**Render:** `renders/inkset-promo-24fps.mp4`, 1920 × 1080, 24 fps, 1164 frames, 48.5 s, H.264 + AAC, about 12.6 MB.

## Creative calls

- Storyline A in `STORYLINES.md`: a commercial cut, not an explainer. One line bursts into a construction; HANDOFF is built at full-frame scale from its generator's model; the mark acts out the relay; eight steps cut on a 0.75 s rhythm; eight more brands are each wiped in by a line and drawn stroke by stroke from their own master files; a wall of nine; Inkset drawn and the install command.
- The film's own palette is black, paper and one electric blue; each brand shows only its own colours.

## What was measured

- `npx hyperframes check`: 0 errors. One warning kept: `composition_file_too_large` on the generated `brands.html` (it inlines eight master SVGs).
- Snapshots before render at 41 instants, then frames pulled from the MP4 at 3 fps across the whole film.
- Audio: music bed, voice and five soft pencil sketches on the main line drawing (two earlier effect sets were removed after review: robotic, then too many and too abrupt). Sketches carry 0.1 s fade-in, 0.4 s fade-out and a −6 dB high shelf at 3.5 kHz. Integrated loudness −18.6 LUFS, sample peak −1.3 dBFS.
- Construction grid corrected after review: every guide crosses the whole frame; B has its own tangents (y = 3, −3, −13, −19) and 45° cuts (x + y = 14 and 5), reflected from A about (13, −4); all guides sit above the fill; the outline stroke clears once the fill lands; drawn circles swap to solid strokes so their start point leaves no seam; a horizontal reference and an 18.4° arc show the 1:3 tilt.
- Fixed after review: the first frame showed only a dot (the line now starts half drawn); hairline slivers at dash ends (dash pattern `1 2`); HANDOFF ran off the right edge (smaller name); the paper-to-black flood went muddy grey (now an iris from the mark); the relay type crossed the mark and the frame edge (aligned to the real 35.5° A–B axis, offset and shifted along it).

## Not checked

- **Listening.** Levels were measured, not heard: check the voice against the music on speakers and on a phone.
- **Phone-width readability.** Brand fields are 44 px; no separate phone pass.

## Sound credits

Music bed and voiceover (ElevenLabs voice "Eric") generated with ElevenLabs for this film.
