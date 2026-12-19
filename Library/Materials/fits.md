# Fits: how much gap to model between parts that go together

Printer: P1S, 0.4 mm nozzle, PLA / PLA+, the library profiles (X-Y hole and contour compensation 0, elephant foot compensation 0.15 mm). Every mating pair in a design gets a fit class from this table. Gaps are **on the diameter**, between the CAD hole and the CAD pin; the across-flats size for hex, slot width for tabs.

**Provisional (2026-11-15):** the numbers combine one measured failure on this printer with secondary sources. They become measured values once the fit-test coupon (below) has been printed.

## Why gaps must be bigger than they look

- Small vertical holes print under size: the squashed extrusion bulges into the hole, and the effect grows as holes get smaller (Hubs). One test series found 3 mm holes about 0.27 mm under, 5 mm 0.24, 10 mm 0.18 and 20 mm 0.08 (creative3dp).
- Pins print about 0.1 mm over size, from the same cause in reverse (creative3dp).
- **Measured here:** 3.0 mm pins (P001 v011) would not go into 3.3 mm holes (v011 wheel, 0.3 mm gap), let alone 2.9 mm ones (v005 hubcap). Both were sliced exactly to size, so the combined print error is at least 0.3 mm at 3 mm.
- **Measured here (2026-11-16):** the three 2.6 mm hubcap pegs (P001 v005) fought the cup's 3.0 mm holes (v010), a 0.4 mm gap. So snug (+0.4) at 2–5 mm is close to a press fit on this printer, and a pattern of several pegs needs at least the sliding gap, because the spacing between pegs also varies. P001 now uses +0.6 with a 0.4 mm tip chamfer.
- **Measured here (2026-11-16):** single 2.5 mm pins (P001 v014, printed standing, orange PLA+, 0.4 mm tip chamfer) go into 2.9 mm holes (+0.4, black PLA) by hand, slightly loose. With the 3.0-in-3.3 failure, a single small pin needs +0.4: +0.3 is too tight and +0.4 slides.
- The first layer spreads (elephant's foot). The profile's 0.15 mm compensation offsets most of it; a chamfer on edges that touch the plate removes the rest (Hubs).

## Fit classes

| Fit | Holes 2–5 mm | 5–10 mm | over 10 mm | Use for |
|---|---|---|---|---|
| Free, turns | +0.6 | +0.5 | +0.4 | axles, hinges, anything that rotates |
| Sliding | +0.5 | +0.4 | +0.3 | pins that must go in by hand and may wobble (dowels, locating pins) |
| Snug | +0.4 | +0.35 | +0.25 | push-in parts meant to stay put; test first |
| Press / interference | don't | don't | don't | not in PLA until the coupon measures this printer |

- **Flat faces** (tabs in slots, lugs, bayonets, plugs in openings): 0.3 mm per side.
- **Hex and other polygons:** +0.4 across flats.
- **Horizontal holes** (axis parallel to the plate): add 0.2, or use a teardrop shape; their tops sag.
- **Lead-in:** chamfer the leading end of every pin 0.4–0.5 mm × 45° (creative3dp: 0.5). Prusa recommends chamfers on both parts.
- Prusa's general minimum for parts that move is a 0.3 mm modelled gap. The table is larger for small holes because of the error above.

## Already printed and too tight

Drill a hole out by hand: twist a drill bit of the intended size with your fingers or in a pin vise. Hubs recommends drilling critical holes anyway. Sand pins with fine sandpaper. Never force a pin with a hammer: PLA parts crack.

## Fit-test coupon (to do)

Print a small plate of vertical holes 2.5–6.5 mm in 0.1 mm steps with matching pins, in each filament. The results set:
- `xy_hole_compensation` per filament in `profile-library.json` (Bambu: it grows hole diameter by twice the value; its wiki example made an M6 hole fit with +0.15);
- this table, with measured numbers.

## Sources

- Prusa KB, "Modeling with 3D printing in mind": https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135
- Hubs, "How to design parts for FDM 3D printing": https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/
- creative3dp, "3D printed holes too small" and "Press fit tolerances" (secondary, one tester): https://tools.creative3dp.com/blog/3d-printed-holes-too-small/ and https://tools.creative3dp.com/blog/press-fit-tolerances-3d-printing/
- Bambu wiki, X-Y hole/contour compensation: https://wiki.bambulab.com/en/software/bambu-studio/xy-hole-contour-compensation ; elephant foot: https://wiki.bambulab.com/en/software/bambu-studio/parameter/elephant-foot
- Local profiles: `fdm_process_common.json` sets hole and contour compensation to 0; `fdm_process_single_0.20.json` sets elephant foot to 0.15, inherited by `0.20mm Standard @BBL X1C`, the P1S default.
- Saved copies: `~/.cache/web/fits/`.
