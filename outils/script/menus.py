# -*- coding: utf-8 -*-
"""
CT4-FR : textes des menus (fenêtres de la table $01:A000).

Une fenêtre : [largeur hauteur 00 00 largeur hauteur nb] puis nb x [rangée colonne pointeur16] ; le pointeur
vise un texte en banque $01 terminé par FC. Tous les textes sont lus octet par octet par $04:EBB7
(LDA ($04),Y). Les codes >= D3 ont leurs propres paramètres (comptes ajustés sur les 729 textes, tous
bien formés) ; E6 a un sous-code puis ses paramètres.

  python outils\\script\\menus.py extraire  -> scripts\\menus_jp.txt
  Traduction : scripts\\menus_fr.txt (même format, toutes les entrées ; resté en japonais = texte d'origine).
  inserer() est appelé par outils\\vwf\\build_vwf.py : un texte modifié va en banque $3D ($8000-$BFFF) et les
  fenêtres qui le visaient sont repointées ; le crochet outils\\script\\menus.asm fait lire en $3D tout pointeur < $C000.
Format : <M-C0C0>  ; fenêtres 06:0 …, largeur dispo N  puis le texte ; codes = [M_E6:051C] (code + paramètres
en hexadécimal, à garder tels quels). La police des menus est à largeur fixe : 1 caractère = 1 case.
"""
import os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import script as S

TABLE = 0xA000
NBFEN = 252
PARAM = {0xD3: 2, 0xD4: 1, 0xD5: 1, 0xD7: 1, 0xD9: 1, 0xDB: 1, 0xDD: 1, 0xDF: 1, 0xE0: 1, 0xE2: 1, 0xE3: 1,
         0xE4: 2, 0xE5: 1, 0xE7: 1, 0xE8: 1, 0xEB: 3, 0xEC: 2, 0xEF: 1, 0xF1: 1, 0xF7: 1, 0xF8: 1, 0xFE: 1}
E6_SANS = {0x05, 0x16, 0x17, 0x1A, 0x1B, 0x1C}      # sous-codes de E6 sans paramètre (les autres : 1) ; 05 = minutes du match
BANQUE = 0x3D
DEBUT, FIN = 0x8000, 0xC000                          # adresses SNES utilisées en banque $3D

def f(a): return (a & 0x7FFF) + 0x8000                # banque $01 -> fichier
def g(a): return BANQUE * 0x8000 + (a - 0x8000)        # banque $3D -> fichier

def rom_jp():
    return open(S.chemin('rom', 'Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc'), 'rb').read()

def fenetres(rom):
    """{fenêtre: (largeur, [(rangée, colonne, pointeur, position_fichier_du_pointeur)])}"""
    res = {}
    for w in range(NBFEN):
        p = int.from_bytes(rom[TABLE + 2*w:TABLE + 2*w + 2], 'little'); o = f(p); n = rom[o+6]
        if rom[o] != rom[o+4] or rom[o+1] != rom[o+5] or n > 40: continue
        it = []
        for k in range(n):
            q = o + 7 + 4*k
            it.append((rom[q], rom[q+1], int.from_bytes(rom[q+2:q+4], 'little'), q + 2))
        res[w] = (rom[o], it)
    return res

def lire_texte(rom, o):
    """octets du texte (sans le FC final) à la position fichier o"""
    x = o
    while True:
        c = rom[x]; x += 1
        if c == 0xFC: return bytes(rom[o:x-1])
        if c == 0xE6: s = rom[x]; x += 1 + (0 if s in E6_SANS else 1)
        elif c >= 0xD3: x += PARAM.get(c, 0)

def decoder(b, tbl):
    out = []; x = 0
    while x < len(b):
        c = b[x]; x += 1
        if c >= 0xD3:
            n = (1 + (0 if b[x] in E6_SANS else 1)) if c == 0xE6 else PARAM.get(c, 0)
            out.append('[M_%02X%s]' % (c, (':' + b[x:x+n].hex().upper()) if n else '')); x += n
        elif c in tbl and len(tbl[c]) == 1: out.append(tbl[c])
        else: out.append('{%02X}' % c)
    return ''.join(out)

def encoder(t, enc):
    out = bytearray(); x = 0
    while x < len(t):
        c = t[x]
        if t.startswith('[M_', x):
            j = t.index(']', x); corps = t[x+3:j]; x = j + 1
            code, _, prm = corps.partition(':'); out.append(int(code, 16)); out += bytes.fromhex(prm)
        elif c == '{':
            j = t.index('}', x); out += bytes.fromhex(t[x+1:j]); x = j + 1
        else:
            if c not in enc: raise ValueError('caractère absent de la police : %r' % c)
            out.append(enc[c]); x += 1
    return bytes(out)

def textes(rom):
    """{pointeur: (octets, [(fenêtre, n° choix)], largeur dispo)}"""
    F = fenetres(rom); T = {}
    for w, (larg, it) in sorted(F.items()):
        for k, (ra, co, p, _) in enumerate(it):
            if p not in T: T[p] = [lire_texte(rom, f(p)), [], 99]
            T[p][1].append((w, k)); T[p][2] = min(T[p][2], larg - co - 1)
    return T

ENTETE = ['; Textes des menus - %s. Un bloc <M-adresse> par texte ; « ; fenêtres FF:choix …, largeur N » = cases disponibles',
          '; (police à largeur fixe : 1 caractère = 1 case). Codes [M_xx:params] et {xx} à garder tels quels.',
          '; Toutes les entrées sont présentes ; un texte laissé en japonais garde le texte d\'origine.']

def ecrire(p, T, txt, langue):
    out = [ENTETE[0] % langue] + ENTETE[1:]
    for a in sorted(T):
        b, us, larg = T[a]
        out += ['', '<M-%04X>  ; fenêtres %s, largeur %d' % (a, ' '.join('%02X:%d' % u for u in us), larg), txt[a]]
    open(p, 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('écrit', p, '(%d textes)' % len(T))

def extraire():
    T = textes(rom_jp())
    ecrire(S.chemin('scripts', 'menus_jp.txt'), T, {a: decoder(v[0], S.TBL_JP) for a, v in T.items()}, 'japonais')

def lire(p):
    d = {}; cle = None
    for l in open(p, encoding='utf-8-sig'):
        l = l.rstrip('\r\n'); m = re.match(r'^<M-([0-9A-Fa-f]{4})>', l)
        if m: cle = int(m.group(1), 16); d[cle] = ''; continue
        if cle is None or l.startswith(';'): continue
        d[cle] += l
    return d

def inserer(rom, enc):
    """Texte de menus_fr.txt différent du japonais -> banque $3D, fenêtres repointées."""
    jp = rom_jp(); T = textes(jp)
    p = S.chemin('scripts', 'menus_fr.txt')
    if not os.path.exists(p): return
    fr = lire(p); pos = DEBUT; n = 0
    F = fenetres(rom)
    for a in sorted(T):
        if a not in fr: continue
        t = fr[a]
        if t == decoder(T[a][0], S.TBL_JP): continue                 # resté en japonais
        b = encoder(t, enc) + b'\xfc'
        assert pos + len(b) <= FIN, 'menus : banque $3D pleine'
        rom[g(pos):g(pos) + len(b)] = b
        for w, (larg, it) in F.items():                              # repointer les fenêtres qui visent encore ce texte
            for ra, co, q, fp in it:
                if q == a: rom[fp:fp+2] = pos.to_bytes(2, 'little')
        pos += len(b); n += 1
    print('menus : %d textes réinsérés, %d octets en banque $%02X' % (n, pos - DEBUT, BANQUE))

if __name__ == '__main__':
    if sys.argv[1:2] == ['extraire']: extraire()
    else: print(__doc__)
