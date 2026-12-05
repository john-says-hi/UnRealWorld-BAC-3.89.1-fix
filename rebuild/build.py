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

open(os.path.join(OUT, 'CHANGES_build.txt'), 'w').write('\n'.join(changes) + '\n')
print('\n'.join(changes))
