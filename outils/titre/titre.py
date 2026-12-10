# -*- coding: utf-8 -*-
"""
CT4-FR : réinsertion de l'écran-titre (logo BG1 + sous-titre en sprites) depuis les BMP éditables de blocs\\.
Appelé par outils\\vwf\\build_vwf.py.  Voir blocs\\titre_infos.txt.

Logo  : blocs\\titre_logo_edit_latin.bmp (256x64, palette 6, indexé) -> tuiles 4bpp ROM 0x176400 (128 tuiles max,
        tuile 0 = transparente, tuile 1 = ciel), métatuiles 2x2 en $1C:8000 + n*4 (octet = tuile 7 bits, bit 7 = miroir H),
        super-blocs 2x2 métatuiles du logo en $1C:DEE0 (24 x 8 octets ; entrée = $C000 | n° de métatuile, palette 6).
Sous-titre : blocs\\titre_soustitre_edit_latin.bmp (144x24, palette 2 des sprites, 16 = hors sprite) -> tuiles des
        sprites OAM 0-14 de l'écran-titre (ROM 0x13D460 + tuile*32).
"""
from PIL import Image

LOGO_CHR = 0x176400
META = 0x1C * 0x8000            # $1C:8000 (fichier 0xE0000)
SUPER = 0xE5EE0                 # $1C:DEE0
META_LIBRES = list(range(0x5A0, 0x5D9)) + list(range(0x914, 0x1000))   # 5A0-5D8 : celles du logo d'origine ; 914+ : inutilisées
SPR_CHR = 0x13D460
# sprites du sous-titre : (x, y, tuile, 16x16 ?) tels que dans l'OAM de l'écran-titre
SPR = [(177,71,0xEE,0),(160,71,0xEE,0),(136,71,0xED,0),(104,71,0xEC,0),(96,71,0xEB,0),(57,71,0xEA,0),
       (176,79,0xE8,1),(160,79,0x6E,1),(144,79,0x6C,1),(128,79,0x6A,1),(112,79,0x68,1),(96,79,0x66,1),
       (80,79,0x64,1),(64,79,0x62,1),(48,79,0x60,1)]
SX, SY = 48, 71

def enc4(px):                   # 64 valeurs -> 32 octets 4bpp SNES
    b = bytearray(32)
    for y in range(8):
        for x in range(8):
            c = px[y*8+x]
            for k in range(4):
                if (c >> k) & 1:
                    b[(k//2)*16 + 2*y + (k % 2)] |= 0x80 >> x
    return bytes(b)

def logo(rom, chemin):
    im = Image.open(chemin); P = im.load()
    assert im.size == (256, 64) and im.mode == 'P', 'logo : BMP 256x64 indexé attendu'
    T = lambda tx, ty: tuple(P[tx*8+x, ty*8+y] & 15 for y in range(8) for x in range(8))
    H = lambda t: tuple(t[y*8+7-x] for y in range(8) for x in range(8))
    tiles = [tuple([0]*64), tuple([2]*64)]
    idx = {tiles[0]: 0, tiles[1]: 1}
    def tref(t):
        if t in idx: return idx[t]
        if H(t) in idx: return idx[H(t)] | 0x80
        assert len(tiles) < 128, 'logo : plus de 128 tuiles différentes'
        idx[t] = len(tiles); tiles.append(t); return idx[t]
    metas = {}; nums = {}
    for my in range(4):
        for mx in range(16):
            m = tuple(tref(T(2*mx+i, 2*my+j)) for j in (0, 1) for i in (0, 1))
            if m == (1, 1, 1, 1): nums[(mx, my)] = 1; continue
            if m not in metas:
                metas[m] = META_LIBRES[len(metas)]
            nums[(mx, my)] = metas[m]
    for i, t in enumerate(tiles): rom[LOGO_CHR+i*32:LOGO_CHR+i*32+32] = enc4(t)
    for i in range(len(tiles), 128): rom[LOGO_CHR+i*32:LOGO_CHR+i*32+32] = bytes(32)
    for m, n in metas.items(): rom[META+n*4:META+n*4+4] = bytes(m)
    for n in range(24):
        R, C = divmod(n, 8); e = []
        for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            g = 2*R + dy; mx = 2*C + dx
            e.append(0x0000 if g == 0 else 0x6000 if g == 5 else 0xC000 | nums[(mx, g-1)])
        for k, w in enumerate(e): rom[SUPER+n*8+2*k:SUPER+n*8+2*k+2] = w.to_bytes(2, 'little')
    return len(tiles), len(metas)

def soustitre(rom, chemin):
    im = Image.open(chemin); P = im.load()
    assert im.size == (144, 24) and im.mode == 'P', 'sous-titre : BMP 144x24 indexé attendu'
    def px(x, y):
        c = P[x, y] if 0 <= x < 144 and 0 <= y < 24 else 0
        return 0 if c >= 16 else c
    for (x, y, t, big) in SPR:
        n = 16 if big else 8
        for ty in range(n // 8):
            for tx in range(n // 8):
                tt = t + tx + 16*ty
                data = enc4([px(x-SX+tx*8+a, y-SY+ty*8+b) for b in range(8) for a in range(8)])
                rom[SPR_CHR+tt*32:SPR_CHR+tt*32+32] = data
