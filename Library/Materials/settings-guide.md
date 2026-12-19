# P1S print settings guide

Printer: Bambu Lab P1S, 0.4 mm nozzle, Textured PEI plate, AMS. Profiles live in `Runtime/profiles/library/`, built from `profile-library.json` by `Runtime/tools/build_profile_library.py`. Each profile is an official Bambu Studio profile plus a few listed changes, and each change records its reason in its `.sources.json`. Rebuild after every Bambu Studio update.

Researched 2026-11-15. Sources and saved copies are in `~/.cache/web/inland/`.

## Pick a process (what the part is for)

| Process | Use it for | What it is |
|---|---|---|
| `standard` | Everyday parts | Bambu 0.20 mm Standard: 2 walls, 15% infill |
| `strong` | Clips, hooks, mounts, anything under load | Bambu 0.20 mm Strength: 6 walls, 25% gyroid infill, slower outer wall, 4 bottom layers |
| `small-tall` | Parts taller than they are wide, thin walls, small contact with the plate | Standard plus a 5 mm brim. Pair it with a `-small` filament |
| `detail` | Visible or finely detailed parts | Bambu 0.12 mm Fine, about 1.7× the time of standard |
| `draft` | Fit tests and throwaway prototypes | Bambu 0.28 mm Extra Draft |

**Strength tips:**
- Walls add more strength than infill.
- Parts are weakest between layers. Orient the part so the load runs along the layers, not across them. A hook printed standing up snaps at a layer line.

## Pick a filament (what's in the AMS)

| Filament | Spools | Nozzle / bed | Notes |
|---|---|---|---|
| `inland-pla` | White, Black, Gray | 220 / 55 °C | Micro Center lists 215–230 °C and a 60–80 °C bed. 55 °C is Bambu's requirement for PLA on Textured PEI in a P1S, and it held plates A and B with no lift. |
| `inland-pla-plus` | Orange, Clear, Light Blue, Yellow | 220 / 60 °C | Micro Center (Orange): 205–225 °C and a 60–80 °C bed. Print with the front door open or the top lid off; see heat creep below. |
| `*-small` variants | — | same | Side (auxiliary) fan off and at least 10 s per layer. Use these with `small-tall`. |

**Not yet tuned:** flow ratio (0.98) and pressure advance stay at Bambu defaults until Bambu Studio's flow and pressure-advance calibration has run on each spool. Users report flow 0.95 and K ≈ 0.02 for Inland PLA+.

## Trial prints vs final parts

- **Fit and shape trials** (does it fit, do the holes line up): use plain Inland PLA. It prints more reliably and strings less than the orange PLA+, and it keeps the PLA+ for final parts.
- **Trials of flex or strength** (printed springs, flexing levers, snap fits, hinges): use the final material, because PLA and PLA+ bend and break differently.
- **Final parts** that take knocks, chewing or repeated flexing: PLA+, which is tougher. Purely static, rigid parts can stay PLA.

## Parts that fit together

Model every pin, hole, tab and slot with a gap from `fits.md`. Small printed holes come out about 0.3 mm under size, so a 3 mm pin needs a hole of about 3.5 mm to slide in.

## Plate and printer habits

- **Heat creep (Bambu wiki):** in a closed P1S, a bed above 55 °C heats the chamber. The filament then softens inside the extruder and clogs it. For PLA on Textured PEI, open the front door or remove the top lid, especially on long prints, in a warm room, or with the bed above 55 °C.
- **Clean the plate:** wash it with dish soap and warm water, then dry it fully. Alcohol alone doesn't remove skin oils, and small parts are the first to let go. Don't touch the printing surface.
- **Drying:** if a spool strings (fine hairs, strings between parts), dry it at 50 °C for 8–12 h. Stand it on the printer bed set to 50 °C with its box over it, turning it every 6 h. Never go above 50 °C on the bed; one user melted a spool at 65 °C. The AMS does not dry filament. One review says the Inland Orange strings more than other colours.
- **First layer:** keep the first-layer nozzle temperature the same as the rest. When they differ, this Bambu Studio writes an invalid temperature command (`M104 M S…`), and PrintLab's audit blocks the print.

## Clear PLA+

For see-through parts (Bambu wiki, translucent printing):
- Print hotter and slower: 220–225 °C, about 20 mm/s.
- Use 1 wall with 100% rectilinear infill, and dry the spool first.
- Turn the fans down, but watch for warping.
- Use a clean plate and a brim.

For clear parts that must also be strong: 3 walls, 100% infill, 0.12–0.16 mm layers, outer wall at 30–40 mm/s. These are judgment values, not tested. Ask for a dedicated profile when you need one.

## Later materials (not owned yet)

| Material | Key facts on a P1S |
|---|---|
| PETG | Dry at 60–65 °C for 8 h. Use Bambu Generic PETG HF. Print with the door open. Textured PEI needs no glue, but fingerprints make it fail. |
| TPU 95A | Dry it and store it below 20% humidity. Check Bambu's TPU guide before loading it in the AMS. |
| ASA / ABS | The P1S enclosure suits them. Use glue, keep the door closed, and dry at 75–85 °C. Ventilate the room and keep the cat out (styrene fumes). |

## Sources

- Micro Center Inland PLA+ Orange (SKU 989376) and Inland PLA Black (SKU 512133) product pages
- Bambu wiki: heat creep, PLA, PETG, TPU guide, ABS/ASA/PC, Textured PEI troubleshooting, drying filament, translucent printing
- r/BambuLab Inland PLA+ calibration results; Bambu forum "Tall prints: a community guide"
