# Indigo Cube for ES-DE

A theme inspired by the 2001 console menus: black grid backdrops, glass memory-card tiles, an iridescent glass cube
and glowing LED dot-matrix read-outs. It is built on Pocket Pop's structure, and its system icons are the realistic controller and console renders from the Modern theme's icon set, cut out and placed on glass tiles.

## Layouts (Theme variant)

There are three families, each with the same eleven layouts drawn in its own style:
- **Memory Card:** a glass-tile system grid, with purple info bars.
- **Cube:** a system carousel inside the iridescent glass cube, with glass bevels.
- **Dot Matrix:** LED columns, LED panels and dot-matrix lettering.

| Layout | Game list shows |
|---|---|
| (family name) | The family's signature screen: Covers grid, Game Play cube panel, or LED Screen |
| Covers + Blurb | Cover grid, marquee, rating, badges, details, description |
| Console Info | System view with an LED panel of console facts (maker, year, type, media) |
| Basic List | Full-width list and info bar; needs no artwork |
| List + Video | Video in a glass screen, details, description (falls back to List + Screenshot) |
| List + Screenshot | Screenshot or title screen in a glass screen, details, description |
| Screenshot & Marquee | Larger screenshot with the marquee underneath |
| List + Cover | Cover with details beside it (falls back to Basic List with no covers) |
| List + MixImage | Large mix image with details (falls back to Basic List with no mix images) |
| Details | Screenshot, marquee, year / last played / genre, blurb box, rating |
| Grid + Details | System tiles with console facts; game tiles with video (or screenshot), the marquee as a divider, rating, details and description |

## Colour schemes (the GameCube colourways)

Indigo, Jet Black, Platinum Silver, Spice Orange, Pearl White, Starlight Gold.

## Also included

- Aspect ratios 8:7, 1:1, 5:4, 4:3, 16:10, 16:9, 19.5:9 and 21:9.
- Small, medium and large font size options.
- Original fonts: Indigo Cube Sans (regular and bold) and Indigo Cube Dots (LED dot matrix).
- Glowing A / B help-button icons, a stick icon for "choose" and glassy chime navigation sounds.

## Artwork

Scrape covers, marquees (wheel logos), screenshots, title screens, mix images and videos to use every layout.
Layouts that need artwork a system lacks switch to a simpler layout automatically where noted above.

## Screen frames

Each system has its own glass frame (art/frames/<system>.png) shaped like its screenshots: 8:7 for the SNES, 3:2 for the
Game Boy Advance, 16:9 for the PSP, a tall frame for the DS and so on, 4:3 for anything not listed, and 16:9 for collections
(All Games, Favourites, custom ones), which mix systems. Screenshots and videos sit between a dark backing and the glass
frame, so a picture slightly larger than the window is hidden under the bevel. The screenshot size for each shape is set by the small files in screens/, which theme.xml loads for the current
system. To change a system's shape, edit ASPECT in tools_source/frames.py, then run frames.py, to_webp.py and
gen_theme.py.

## Game cases

In the List + Cover layouts the box art sits in a clear glass game case shaped for each system: a keep case for
GameCube, Wii, PS2 and Xbox, a Blu-ray case for PS3/PS4/Xbox One, a jewel case for PlayStation, Saturn and Dreamcast,
a landscape box for N64, and a portrait cardboard box for cartridge systems (European box shapes where regions differ).
The shapes are listed in ASPECT in tools_source/cases.py.

## Languages

The theme's own text follows ES-DE's language setting: English, German, French, Spanish, Italian, Dutch, Portuguese
(Portugal and Brazil), Catalan, Swedish, Polish, Czech, Romanian, Croatian, Bosnian, Serbian, Russian, Vietnamese,
Arabic, Japanese, Korean and Chinese (simplified and traditional). The translations are in languages.xml and
tools_source/languages.py. Indigo Cube Sans covers Western and Central European letters; other scripts use ES-DE's
built-in fallback fonts. The console facts values (maker, type, media) stay in English.

## Editing

`colors.xml` holds the fonts, font sizes, which artwork type the game grid shows (`gridImageType`) and how it sits in
each glass tile (`gridImageFit`: `cover` fills the tile, `contain` shows the whole picture).

## Licence

CC BY-NC-SA 4.0: free to share and adapt with credit, non-commercially, under the same licence. See LICENSE.md and
CREDITS.md.
