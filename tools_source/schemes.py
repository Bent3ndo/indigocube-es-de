"""The six GameCube colourways, as theme colours."""

SCHEMES = {
    # id: label, glass (light, mid, dark), rim (light, dark), bar (start, end), led, accent, list text, selected text
    'indigo': dict(label='Indigo (PAL, NA, JP)',
                   glass=('#7cc4ff', '#3c6cff', '#2a1fb8'), rim=('#d8f0ff', '#3a4ad8'),
                   bar=('#3a22d8', '#8a1cc4'), led='#8a7cff', accent='#b4a8ff', soft='#b8b2e8'),
    'jetblack': dict(label='Jet Black (PAL, NA, JP)',
                     glass=('#8a8aa0', '#3a3a4a', '#121218'), rim=('#e0e0f0', '#4a4a5a'),
                     bar=('#26262e', '#4e4e60'), led='#e8e8f4', accent='#d8d8e8', soft='#a8a8b8'),
    'platinum': dict(label='Platinum Silver (PAL, NA, JP)',
                     glass=('#f4f6fc', '#b4bccc', '#6a7288'), rim=('#ffffff', '#7a8298'),
                     bar=('#4a5270', '#7a82a0'), led='#d8e4ff', accent='#e4ecff', soft='#b4bccc'),
    'spice': dict(label='Spice Orange (JP)',
                  glass=('#ffd08a', '#ff8c2a', '#c84a08'), rim=('#fff0d0', '#c85a10'),
                  bar=('#d04a0a', '#f09a2a'), led='#ffa83a', accent='#ffc078', soft='#e8c0a0'),
    'pearlwhite': dict(label='Pearl White (PAL, JP)',
                       glass=('#ffffff', '#e4e2f0', '#a8a6c4'), rim=('#ffffff', '#9a98b8'),
                       bar=('#5e5a96', '#8e8abc'), led='#ffffff', accent='#f0eeff', soft='#c8c6dc'),
    'starlightgold': dict(label='Starlight Gold (JP)',
                          glass=('#fff0a8', '#e0b030', '#8a6008'), rim=('#fffae0', '#a87810'),
                          bar=('#9a6a08', '#d8a830'), led='#ffd84a', accent='#ffe08a', soft='#e0d0a0'),
}
ORDER = ['indigo', 'jetblack', 'platinum', 'spice', 'pearlwhite', 'starlightgold']
