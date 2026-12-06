"""Build BAC 3.88.2 patched for UnReal World 3.89.1.
usage: python3 -I build.py <BAC source dir> <game dir> <output dir>
"""
import sys, os, re, shutil

SRC, GAME, OUT = sys.argv[1:4]

def rd(p):
    return open(p, encoding='latin-1', newline='').read()

def wr(p, t):
    open(p, 'w', encoding='latin-1', newline='').write(t)

def lines(t):
    return t.split('\r\n')

def join(ls):
    return '\r\n'.join(ls)

def block_ranges(ls):
    """{lowercase recipe name: (start, end)} for recipe blocks; end is exclusive (first blank line)."""
    out = {}
    for i, l in enumerate(ls):
        m = re.match(r'^\.([^.\n]+)\.', l)
        if m:
            j = i + 1
            while j < len(ls) and ls[j].strip() and not re.match(r'^\.([^.\n]+)\.', ls[j]):
                j += 1
            out.setdefault(m.group(1).strip().lower(), (i, j))
    return out

changes = []

if os.path.exists(OUT):
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)
for junk in ['Thiebs 3.87 to 3.88 changelog.txt']:
    pass  # keep BAC's own notes as shipped

van_diy = lines(rd(os.path.join(GAME, 'diy_glossary.txt')))
van_blocks = block_ranges(van_diy)

# 1. diy_glossary.txt: start from the 3.89.1 file, re-apply BAC's own two edits.
ls = list(van_diy)
br = block_ranges(ls)
for name in ['blunt arrow', 'arrow shaft', 'stone arrowhead', 'bone arrowhead']:
    a, b = br[name]
    for k in range(a, b):
        if not ls[k].startswith('//'):
            ls[k] = '//' + ls[k]
for name in ['cord', 'rope']:
    a, _ = br[name]
    if '[NOPAUSE]' not in ls[a]:
        ls[a] = ls[a].rstrip() + ' [NOPAUSE]'
wr(os.path.join(OUT, 'diy_glossary.txt'), join(ls))
changes.append('diy_glossary.txt: now the 3.89.1 file (cloth garments, leather trousers, fur boots, nalbound woollens, bandage material) with BAC\'s two edits re-applied: vanilla arrow recipes commented out (BAC fletching replaces them) and [NOPAUSE] on Cord and Rope.')

# 2. Kota wall headers: 3.89 gave every wall build time and skill bonus.
for fn in ['biy_glossary.txt', 'bin_BAC_kota_standard.txt', 'biy_BAC_kota_hideworking.txt']:
    p = os.path.join(OUT, fn)
    ls = lines(rd(p))
    n = 0
    for k, l in enumerate(ls):
        if re.match(r'^\.(North|South|Eastern|Western|Northern|Southern|Inside)[^.]* kota\.', l) and '/15/' not in l:
            ls[k] = l.rstrip() + '  /15/   %10%'
            n += 1
    wr(p, join(ls))
    changes.append(f'{fn}: build time and skill bonus added to {n} kota parts (3.89 fix).')

# 3. BAC copies of vanilla recipes: take the 3.89.1 requirement lines (adds [nominlen] etc.).
def sync_bodies(fn, names=None):
    p = os.path.join(OUT, fn)
    ls = lines(rd(p))
    done = []
    br = block_ranges(ls)
    # walk from the bottom so indexes stay valid
    for name, (a, b) in sorted(br.items(), key=lambda kv: -kv[1][0]):
        if name not in van_blocks or (names and name not in names):
            continue
        va, vb = van_blocks[name]
        vbody = van_diy[va + 1:vb]
        body = ls[a + 1:b]
        # only replace when the difference is tags/whitespace on the same requirement lines
        norm = lambda x: [re.sub(r'\[(nominlen|noquality)\]|\s+', '', y) for y in x if not y.strip().startswith('//')]
        if norm(body) == norm(vbody) and body != vbody:
            ls[a + 1:b] = vbody
            done.append(name)
    wr(p, join(ls))
    return done

for fn in ['mod_diy_BAC_Armor_Leather_Fur.txt', 'mod_diy_BAC_Barkware.txt']:
    d = sync_bodies(fn)
    if d:
        changes.append(f'{fn}: 3.89.1 requirement lines taken for {", ".join(sorted(d))}.')

# shingle basket: vanilla lives in diy_glossary too? (3.87 fix) handle by direct edit
p = os.path.join(OUT, 'mod_diy_BAC_Carpentry.txt')
t = rd(p)
t2 = t.replace("{Tying equipment} =8= [remove] '+(for the handles)'", "{Tying equipment} =8= [nominlen] [remove] '+(for the handles)'")
if t2 != t:
    wr(p, t2)
    changes.append('mod_diy_BAC_Carpentry.txt: shingle basket handles can be made of several shorter pieces (vanilla 3.87 fix).')

# 4. Fur footwear -> Fur boots, and add Leather trousers to BAC's leather and fur menu.
p = os.path.join(OUT, 'mod_diy_BAC_Armor_Leather_Fur.txt')
ls = lines(rd(p))
br = block_ranges(ls)
a, b = br['fur footwear']
hdr = ls[a].replace('.Fur footwear.', '.Fur boots.')
va, vb = van_blocks['fur boots']
ls[a:b] = [hdr] + van_diy[va + 1:vb]
br = block_ranges(ls)
a, b = br['leather shirt']
va, vb = van_blocks['leather trousers']
ls[b:b] = [''] + van_diy[va:vb]
wr(p, join(ls))
changes.append('mod_diy_BAC_Armor_Leather_Fur.txt: "Fur footwear" renamed to "Fur boots" (3.89 name; the old name no longer shows in the game) and Leather trousers added after Leather shirt.')

# 5. 3.89 made {Cloth} mean only village cloth (a mod recipe cannot make it). BAC's Bag and
#    Dip net used {Cloth} for "any clothing, fur or leather"; 3.89's word for that is
#    {Bandage material}, which also takes BAC's homemade cloth (tested in game).
for fn, old in [('diy_BAC_Utility.txt', '{Cloth}  			#1.0#  	[remove] '),
                ('mod_diy_BAC_Toolmaking.txt', "{Cloth}		#4#	[remove]			'+to make catching net from cloth, fur or leather'")]:
    p = os.path.join(OUT, fn)
    t = rd(p)
    assert t.count(old) == 1, (fn, old)
    wr(p, t.replace(old, old.replace('{Cloth}', '{Bandage material}')))
changes.append('diy_BAC_Utility.txt (Bag) and mod_diy_BAC_Toolmaking.txt (Dip net): {Cloth} changed to {Bandage material}, so they take homemade cloth, old clothes, fur or leather again (3.89 limited {Cloth} to bought cloth).')

def edit(fn, pairs, what):
    """Replace each old text exactly once in fn; stop the build if any is not found exactly once."""
    p = os.path.join(OUT, fn)
    t = rd(p)
    for old, new in pairs:
        assert t.count(old) == 1, (fn, old, t.count(old))
        t = t.replace(old, new)
    wr(p, t)
    changes.append(f'{fn}: {what}')

def comment_out(fn, names, what):
    """Comment out the first recipe block with each name (header to the blank line after it)."""
    p = os.path.join(OUT, fn)
    ls = lines(rd(p))
    br = block_ranges(ls)
    for name in names:
        a, b = br[name]
        for k in range(a, b):
            ls[k] = '//' + ls[k]
    wr(p, join(ls))
    changes.append(f'{fn}: {what}')

# 6. The game crashes ("buffer overflow detected") the moment an item whose picture name
#    is longer than 12 letters is made (tested: 13 and 14 crash, short names do not).
#    Give the three long-named BAC pictures short names.
for old, new in [('it-cheesebaked', 'it-chbaked'), ('ww-dry_lb_wood', 'ww-drylbwd'), ('ww-furnshell2', 'ww-furnsh2')]:
    shutil.copyfile(os.path.join(OUT, 'truetile', old + '.png'), os.path.join(OUT, 'truetile', new + '.png'))
    for fn in ['cookery_glossary.txt', 'OFF_EASIER_cookery_glossary.txt', 'diy_BAC_Fletching_and_Bowying.txt', 'mod_diy_BAC_Carpentry.txt']:
        p = os.path.join(OUT, fn)
        t = rd(p)
        if f'[TILEGFX:{old}]' in t:
            wr(p, t.replace(f'[TILEGFX:{old}]', f'[TILEGFX:{new}]'))
            changes.append(f'{fn}: picture {old} renamed {new} (names over 12 letters crash the game when the item is made).')

# 7. Pictures BAC names but never shipped: use the closest existing picture.
missing = {'it-beancake': 'it-flbread', 'it-kebab': 'org-meatcut', 'it-salo': 'org-fat',
           'it-kebabst': 'bc-shaft', 'wp-ubow': 'bc-staffbow', 'it_net': 'it-net'}
for fn in ['cookery_glossary.txt', 'OFF_EASIER_cookery_glossary.txt', 'diy_BAC_Fletching_and_Bowying.txt', 'mod_diy_BAC_Boats.txt']:
    p = os.path.join(OUT, fn)
    t = rd(p)
    done = []
    for old, new in missing.items():
        if f'[TILEGFX:{old}]' in t:
            t = t.replace(f'[TILEGFX:{old}]', f'[TILEGFX:{new}]')
            done.append(f'{old} -> {new}')
    if done:
        wr(p, t)
        changes.append(f'{fn}: missing pictures replaced: {", ".join(done)}.')

# 8. BAC's cooking submenus were in mod_menudef_BAC.txt, which only feeds the m[O]dded
#    make menu, so Utility recipes, Hot smoke and Tub cooking never appeared anywhere.
#    menudef_*.txt files add submenus to the Cookery menu. "Cutting and bait" has no recipes.
edit('mod_menudef_BAC.txt',
     [('.Utility recipes. \t-U- *COOKERY*\r\n.Hot smoke.\t-H-\t*COOKERY*\r\n.Tub cooking. -T- *COOKERY*\r\n.Cutting and bait. -C- *COOKERY* \r\n',
       '// Cooking submenus moved to menudef_BAC_cookery.txt (this file only feeds the [O] menu):\r\n'
       '//.Utility recipes. \t-U- *COOKERY*\r\n//.Hot smoke.\t-H-\t*COOKERY*\r\n//.Tub cooking. -T- *COOKERY*\r\n//.Cutting and bait. -C- *COOKERY* \r\n')],
     'cooking submenu lines moved to menudef_BAC_cookery.txt.')
wr(os.path.join(OUT, 'menudef_BAC_cookery.txt'), join([
    '// BAC cooking submenus for the Cookery menu (skills [s], COOKERY).',
    '// Moved here from mod_menudef_BAC.txt, where *COOKERY* lines do nothing.',
    '// "Cutting and bait" is left out: BAC has no recipes for it.',
    '',
    '.Utility recipes.\t-U- *COOKERY*',
    '.Hot smoke.\t-H- *COOKERY*',
    '.Tub cooking.\t-T- *COOKERY*',
    '',
    '// end of file',
    '']))
changes.append('menudef_BAC_cookery.txt: new; puts Utility recipes (U), Hot smoke (H) and Tub cooking (T) in the Cookery menu.')

# 9. Duplicates. BAC's copies of five stock recipes sit in the same Make submenus as the
#    3.89.1 originals, so each showed twice. Shingle and Spindle are identical; BAC's
#    Wooden stake, Staff and Wood slat are older stock versions. Keep the 3.89.1 ones.
comment_out('diy_BAC_Lumber.txt', ['wooden stake', 'staff', 'wood slat', 'shingle'],
            'BAC copies of Wooden stake, Staff, Wood slat and Shingle commented out (the 3.89.1 recipes stay, so each shows once in Lumber).')
comment_out('diy_BAC_Textilecraft.txt', ['spindle'],
            'BAC copy of Spindle commented out (the 3.89.1 recipe stays, so it shows once in Textilecraft).')

# 10. Kota: biy_glossary.txt and biy_BAC_kota_hideworking.txt both define the framework, the
#     nine walls and the doorway, so the Kota menu listed everything twice. The game finds a
#     recipe by its name and uses the first definition it loaded (files load in alphabetical
#     order; tested in game), so both doorway entries were always BAC's doorway, which takes
#     a fur, leather or woollen cover from BAC's Hide and Bone menu. Keep one of each part:
#     framework and walls from biy_glossary.txt, the doorway from the hideworking file.
p = os.path.join(OUT, 'biy_glossary.txt')
t = rd(p)
old = '.Kota doorway. -D- [effort:2] *BUILDING*\t[GFX_X:9] [GFX_Y:1]\r\n{Cover for kota} [remove] \r\n{Slender trunk}  [remove] [ground]\r\n'
assert t.count(old) == 1
t = t.replace(old, '// BAC: the kota doorway is in biy_BAC_kota_hideworking.txt (it takes a BAC fur, leather or woollen cover)\r\n'
              + ''.join('//' + l + '\r\n' for l in old.split('\r\n') if l))
wr(p, t)
changes.append('biy_glossary.txt: stock kota doorway commented out; the game only ever used BAC\'s doorway (same name, loaded first).')
p = os.path.join(OUT, 'biy_BAC_kota_hideworking.txt')
ls = lines(rd(p))
n = 0
for k, l in enumerate(ls):
    if re.match(r'^\.(Framework|North|South|Eastern|Western|Northern|Southern|Inside)[^.]*\.', l):
        ls[k] = '//' + l
        n += 1
        if l.startswith('.Framework.') and ls[k + 1].startswith('{Slender trunk} (8)'):
            ls[k + 1] = '//' + ls[k + 1]
assert n == 10, n
wr(p, join(ls))
changes.append('biy_BAC_kota_hideworking.txt: duplicate framework and walls commented out (biy_glossary.txt has them); its doorway stays.')

# 11. Recipes that could never be made.
edit('mod_diy_BAC_Clothing.txt', [('.Nettle cloak.\t\t\t/60/ *CLOTHCRAFT*', '.Nettle cloak.\t"Cloak"\t\t/60/ *CLOTHCRAFT*')],
     'Nettle cloak now built on the game\'s cloak (there is no "nettle cloak" base item, so it never showed).')
edit('mod_diy_BAC_Toolmaking.txt', [('.Adze head.  [effort:4]', '.Adze head. "Carving axe head" [effort:4]')],
     'Adze head now built on the carving axe head (there is no "adze head" base item, so it never showed and Haft an adze could not be made).')
edit('diy_BAC_Hafting.txt', [('{Short spear head}\t[remove]', '{Small spear head}\t[remove]'), ('{Spear handle} \t\t[remove]', '{Spear haft} \t\t[remove]')],
     'Haft a short spear now takes BAC\'s small spear head and the game\'s spear haft (nothing made a "short spear head" or "spear handle").')
# (BAC's {Herbs} lines stay as they are: 3.89.1 still has the Herbs category,
#  "Flowers and leaves of various plants", and its own Green soup requires it.)
edit('mod_diy_BAC_Boneworking.txt', [('{Teeth} (4) [optional]', '{Tooth} (4) [optional]')],
     'Animal headdress: optional {Teeth} changed to the game\'s Tooth category.')

# 12. it-biscuit.png carries a broken colour profile (iCCP chunk); libpng prints
#     "known incorrect sRGB profile" every time the game starts. Drop that chunk only;
#     the picture data is untouched.
import struct, zlib
p = os.path.join(OUT, 'truetile', 'it-biscuit.png')
d = open(p, 'rb').read()
assert d[:8] == b'\x89PNG\r\n\x1a\n'
out, i, dropped = [d[:8]], 8, 0
while i < len(d):
    n, = struct.unpack('>I', d[i:i + 4])
    typ = d[i + 4:i + 8]
    chunk = d[i:i + 12 + n]
    assert zlib.crc32(chunk[4:8 + n]) & 0xffffffff == struct.unpack('>I', chunk[8 + n:12 + n])[0]
    if typ == b'iCCP':
        dropped += 1
    else:
        out.append(chunk)
    i += 12 + n
assert dropped == 1
open(p, 'wb').write(b''.join(out))
changes.append('truetile/it-biscuit.png: broken colour profile chunk removed (libpng warned about it at every start).')

open(os.path.join(OUT, 'CHANGES_build.txt'), 'w').write('\n'.join(changes) + '\n')
print('\n'.join(changes))
