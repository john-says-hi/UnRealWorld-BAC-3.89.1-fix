# BAC 3.88.2 patched for UnReal World 3.89.1 (unofficial)

This is an unofficial patch of **BAC (Brygun and Community)**, the big UnReal World crafting mod, so that it works on game version **3.89.1**.

It is built on Thiebs's hand-made **"BAC 3.88.2 no ai"** ([UnReal World forum, topic 7693](https://www.unrealworld.fi/forums/index.php?topic=7693.0)). All of BAC's content is the work of Brygun, Thiebs and the BAC community. This repo only adds the changes listed below. It is not an official BAC release. Use the official 3.89 build once the BAC maintainers release one.

## Why it was needed

BAC 3.88.2 runs on 3.89.1, but it replaces the game's recipe file with a 3.88 copy. That removes the crafting recipes 3.89 added or changed:

- The 13 cloth garments disappeared (Make > Clothes > Cloth garments was empty).
- Leather trousers and fur boots disappeared.
- The 5 woollen nalbound items disappeared.
- Bandages, BAC's bag and BAC's dip net could only be made from cloth bought from villages.

## What this patch changes

- **Recipe file:** `diy_glossary.txt` is now the stock 3.89.1 file, with BAC's own two edits put back. The stock arrow recipes are commented out (BAC's fletching replaces them), and Cord and Rope get `[NOPAUSE]`.
- **Clothes:** all 13 cloth garments, leather trousers, fur boots and the nalbound woollens are back.
- **Bandages:** they again take any clothing, fur, leather or cloth, including BAC's homemade cloth (3.89's `{Bandage material}`).
- **Bag and dip net:** BAC's versions use `{Bandage material}` instead of `{Cloth}`, so they take homemade cloth, old clothes, fur or leather again. In 3.89, `{Cloth}` means only village-bought cloth.
- **Leather and fur menu:** BAC's "Armors of Leather and Fur" copies of the leather, fur and birch-bark garments take the 3.89.1 requirement lines, so short pieces of cord or yarn can be combined. "Fur footwear" is renamed "Fur boots" (the old name no longer shows in 3.89), and Leather trousers is added to the menu.
- **Kota walls:** they get the build time and skill bonus that 3.89 gave them.
- **Shingle basket:** the handles can be made of several shorter pieces.

## Homemade cloth and yarn

- BAC's woven cloth (nettle, linen, woollen) works in BAC's own garment menus (Modded > Cloth Garments, Modded > Wool Processing and Garments). It also works for bandages, bags and dip nets.
- BAC's spun wool yarn works for the stock nalbound woollens.
- The stock Make > Clothes > Cloth garments recipes only accept cloth bought from villages. A mod recipe can't make that kind of cloth, so make homemade garments from BAC's garment menus. Between them they cover every garment type.

## Tested

These were tested in UnReal World 3.89.1 (Steam, Linux) with an existing save:

- All menus open, and there are no duplicate arrow recipes.
- Homemade wool yarn was accepted by the stock woollen nalbound cap.
- A BAC nettle apron was made from homemade nettle cloth and yarn.
- A bag was made from homemade woollen cloth.
- Homemade woollen cloth was accepted as bandage material.

## Installing

1. Back up `diy_glossary.txt`, `biy_glossary.txt` and `cookery_glossary.txt` in your UnReal World game folder. This mod replaces them.
2. Copy every `.txt` file and the `truetile` folder from this repo into the game folder. Leave out `README.md` and `rebuild`.
3. Start the game.

Steam's "Verify integrity of game files" puts the three stock files back, which turns the mod off.

The `truetile` folder holds only BAC's own tile pictures. The game's stock tiles that the original BAC pack also carries are left out, because every install already has them.

## Rebuilding after a game update

`rebuild/build.py` remakes this patch from the original BAC 3.88.2 "no ai" files and the game's own files:

```
python3 build.py "<unpacked BAC 3.88 no ai folder>" "<UnReal World game folder>" "<output folder>"
```

## Tile permission notice

This work contains modifications based on UnReal World tiles and may be used with UnReal World game only. Using these tiles in any way for any other game/project is forbidden.
