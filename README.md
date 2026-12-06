# BAC 3.88.2 patched for UnReal World 3.89.1 (unofficial)

This is an unofficial patch of **BAC (Brygun and Community)**, the big UnReal World crafting mod, so that it works on game version **3.89.1**.

It is built on Thiebs's hand-made **"BAC 3.88.2 no ai"** ([UnReal World forum, topic 7693](https://www.unrealworld.fi/forums/index.php?topic=7693.0)). All of BAC's content is the work of Brygun, Thiebs and the BAC community. This repo only adds the changes listed below. It is not an official BAC release. Use the official 3.89 build once the BAC maintainers release one.

## Why it was needed

BAC 3.88.2 runs on 3.89.1, but it replaces the game's recipe file with a 3.88 copy. That removes the crafting recipes 3.89 added or changed:

- The 13 cloth garments disappeared (Make > Clothes > Cloth garments was empty).
- Leather trousers and fur boots disappeared.
- The 5 woollen nalbound items disappeared.
- Bandages, BAC's bag and BAC's dip net could only be made from cloth bought from villages.

Testing every BAC recipe in 3.89.1 also turned up problems that were already in BAC 3.88.2:

- **The game crashed** when you made Munajuusto, Juustoleipä, Dry quarter log or Furniture section. Their picture names are longer than 12 letters, and making an item with such a name ends the game with "buffer overflow detected".
- BAC's three cooking submenus (Utility recipes, Hot smoke, Tub cooking) never appeared in the game, so none of their recipes could be made.
- Some recipes showed twice: Wooden stake, Staff, Wood slat, Shingle, Spindle, and every kota part.
- Some recipes could never be made: Nettle cloak, Adze head (and so the iron adze) and Haft a short spear.
- Six items had no picture, and one picture made the game print a libpng warning at every start.

## What this patch changes

Changes for 3.89.1:

- **Recipe file:** `diy_glossary.txt` is now the stock 3.89.1 file, with BAC's own two edits put back. The stock arrow recipes are commented out (BAC's fletching replaces them), and Cord and Rope get `[NOPAUSE]`.
- **Clothes:** all 13 cloth garments, leather trousers, fur boots and the nalbound woollens are back.
- **Bandages:** they again take any clothing, fur, leather or cloth, including BAC's homemade cloth (3.89's `{Bandage material}`).
- **Bag and dip net:** BAC's versions use `{Bandage material}` instead of `{Cloth}`, so they take homemade cloth, old clothes, fur or leather again. In 3.89, `{Cloth}` means only village-bought cloth.
- **Leather and fur menu:** BAC's "Armors of Leather and Fur" copies of the leather, fur and birch-bark garments take the 3.89.1 requirement lines, so short pieces of cord or yarn can be combined. "Fur footwear" is renamed "Fur boots" (the old name no longer shows in 3.89), and Leather trousers is added to the menu.
- **Kota walls:** they get the build time and skill bonus that 3.89 gave them.
- **Shingle basket:** the handles can be made of several shorter pieces.

Fixes for problems already in BAC 3.88.2:

- **Crash:** the three long picture names get short copies (`it-chbaked`, `ww-drylbwd`, `ww-furnsh2`), so those four items can be made.
- **Cooking submenus:** they move from `mod_menudef_BAC.txt`, which only feeds the Modded menu, to a new `menudef_BAC_cookery.txt`. Utility recipes (U), Hot smoke (H) and Tub cooking (T) now show in the Cookery menu. BAC's empty "Cutting and bait" submenu is left out.
- **Duplicates:** the game finds a recipe by its name and uses the first copy it loads, so a second copy only clutters the menu. BAC's copies of Wooden stake, Staff, Wood slat, Shingle and Spindle are commented out, and the 3.89.1 versions stay. BAC's kota framework and walls are commented out, and the stock ones stay. For the Kota doorway it is the other way round: the stock doorway is commented out and BAC's stays. It takes a fur, leather or woollen kota cover from Modded > Hide and Bone (a single pelt becomes a fur cover in 5 minutes).
- **Recipes that could not be made:**
  - Nettle cloak is now made on the game's cloak.
  - Adze head is now made on the carving axe head.
  - Haft a short spear now takes BAC's small spear head and the game's spear haft.
  - Animal headdress's optional teeth use the game's Tooth category.
- **Pictures:** Bean taco, Shishkebab, Salo slice, Kebab stick, Unfinished bow and Woven boating frame now use the closest existing picture. `it-biscuit.png` loses a broken colour profile; the picture itself is unchanged.

Birch-bark strip still doesn't show in the Make menu, as in the original BAC. You get birch-bark strips by peeling birch bark anyway.

## Homemade cloth and yarn

- BAC's woven cloth (nettle, linen, woollen) works in BAC's own garment menus (Modded > Cloth Garments, Modded > Wool Processing and Garments). It also works for bandages, bags and dip nets.
- BAC's spun wool yarn works for the stock nalbound woollens.
- The stock Make > Clothes > Cloth garments recipes only accept cloth bought from villages. A mod recipe can't make that kind of cloth, so make homemade garments from BAC's garment menus. Between them they cover every garment type.

## Tested

Tested in UnReal World 3.89.1 (Steam, Linux), installed as described below:

- **Every recipe made:** all 407 BAC recipes (348 Make and Modded, 59 Cookery) were made in game from test copies that keep the item and picture but need only a knife. None crashed the game. Cooking that takes time finished ("It smells like ... is ready").
- **Menus:** the Cookery menu shows Utility recipes, Hot smoke and Tub cooking, and each opens with its recipes. Lumber, Textilecraft, Trapping and Kota show every recipe once.
- **Fixed recipes:** Nettle cloak (Modded > Cloth Garments) asks for yarn, Adze head (Modded > Toolmaking) asks for a small axehead shape, and Haft a short spear asks for a small spear head.
- **Saving:** an existing character with 50 BAC items saved and reloaded with all of them.
- **New game:** a new character was created, entered the world, saved and reloaded.
- **Start-up:** the game prints no warnings.

## Installing

1. Copy `diy_glossary.txt`, `biy_glossary.txt` and `cookery_glossary.txt` from your UnReal World game folder to a folder **outside** the game folder. This mod replaces them. Don't keep backups inside the game folder: the game loads every file whose name starts with `diy_`, `biy_` or `cookery_`, so a backup there would show every recipe twice.
2. Copy every `.txt` file and the `truetile` folder from this repo into the game folder. Leave out `README.md` and `rebuild`.
3. Start the game.

The `truetile` folder holds only BAC's own tile pictures. The game's stock tiles that the original BAC pack also carries are left out, because every install already has them.

## Removing

1. Delete the files this mod added to the game folder: every file whose name starts with `bin_BAC_`, `biy_BAC_`, `diy_BAC_`, `mod_diy_BAC_`, `mod_menudef_BAC`, `menudef_BAC_` or `flora_BAC_`, plus `OFF_EASIER_cookery_glossary.txt`, `_modguide.txt` and `Thiebs 3.87 to 3.88 changelog.txt`.
2. Put your three backed-up files back, or use Steam's "Verify integrity of game files", which restores them.

Steam's "verify" alone doesn't remove the mod. It restores the three stock files but leaves BAC's own files, and the game still loads those.

## Rebuilding after a game update

`rebuild/build.py` remakes this patch from the original BAC 3.88.2 "no ai" files and the game's own files:

```
python3 build.py "<unpacked BAC 3.88 no ai folder>" "<UnReal World game folder>" "<output folder>"
```

## Tile permission notice

This work contains modifications based on UnReal World tiles and may be used with UnReal World game only. Using these tiles in any way for any other game/project is forbidden.
