# Licence

Indigo Cube is released under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International
Licence (CC BY-NC-SA 4.0)**: https://creativecommons.org/licenses/by-nc-sa/4.0/

In short, you may share and adapt this theme if you:
- **credit** the creators listed below and say what you changed,
- **do not use it commercially**, and
- **release your adaptation under the same licence**.

Indigo Cube uses this licence because it includes system icons from the Modern theme for ES-DE, which is licensed
CC BY-NC-SA. ShareAlike requires a theme that adapts Modern's material to use the same licence.

## Material from other works

### System icons (art/icons): Modern for ES-DE / NSO-inspired carousel icons
- Source: the default carousel icons of **Modern for ES-DE** (modern-es-de), credited there to Szymon Kulak:
  https://github.com/szymon-kulak/es-de-moderntheme-nsoicons
- Modern for ES-DE is based on es-theme-switch by lilbud and was modified for ES-DE by Sophia Hadash. It is licensed
  CC BY-NC-SA 4.0.
- Three icons (mark3, vircon32 and xboxone) were added to Modern later, in the same style, and come from Modern's own
  art folder in the ES-DE repository: https://github.com/RetroDECK/ES-DE (themes/modern-es-de/art).
- Szymon Kulak's icon repository is published under the MIT licence. Its notice is reproduced below.
- **Changes made for Indigo Cube:**
  - removed the red backgrounds;
  - removed the system logo, release year and rule beneath each picture;
  - trimmed each picture to the object, centred it on a transparent square and resized it to 512 x 512;
  - renamed some files to match Indigo Cube's system names (for example android.png became androidapps.png and
    androidgames.png).

  These changes were made with tools_source/nso_cutout.py.

```
MIT License

Copyright (c) 2023 szymon-kulak

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Pocket Pop: theme structure and console facts
- Pocket Pop (c) 2026 Ben Dawson (Bentendo), licensed CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
- **Used in Indigo Cube:**
  - the theme structure;
  - the console facts text (maker, year, type, media), redrawn in Indigo Cube's fonts. Facts for 34 systems that
    Pocket Pop did not cover were added for Indigo Cube.
- **No Pocket Pop artwork remains.** The pixel system sprites, rating stars and badges have all been replaced.
- CC BY 4.0 material may be included in a CC BY-NC-SA work, provided Pocket Pop is credited as above.

### Icons supplied by the theme author
These icons were supplied for Indigo Cube by its author. The theme's tools removed their backgrounds, trimmed them
and resized them to 512 x 512 (tools_source/user_icons.py).
- **Systems not covered by the Modern set:**
  - default (the fallback for any system without an icon);
  - gp32, nuon, pico, playdia and vc4000.
- **Systems that replace Modern's icons:** androidapps and androidgames.
- **Official logos:** primehack (PrimeHack) and portmaster (PortMaster).
- **Collections:** auto-allgames, auto-favorites, plus mario, zelda, pokemon and metroid (each also as custom-<name>).

### Made for Indigo Cube
- The glass game cases in art/cases, one per system (tools_source/cases.py).
- The translations in languages.xml.
- The glass screen frames in art/frames, one per system, shaped to that system's screenshots (tools_source/frames.py).
- The rating stars.
- The badges: favourite, completed, kid game, broken and folder.
- These are drawn with tools_source/badges.py.

## Trademarks

The system pictures depict well-known hardware and franchises. Console, controller, company and game names, logos
and designs belong to their respective owners. This includes the Mario, Zelda, Pokémon, Metroid, Android and
Google Play marks on the collection cartridges. This theme is not affiliated with or endorsed by any of them.

## Artwork shown by the theme

Box art, marquees, screenshots, videos and descriptions shown in the game lists come from the user's own scraped
media.
