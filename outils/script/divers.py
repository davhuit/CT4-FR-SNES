# -*- coding: utf-8 -*-
"""
CT4-FR : textes isolés hors des scripts, des noms et des menus (trouvés par balayage de la ROM).
Traduits SUR PLACE : le texte français ne doit pas dépasser la longueur japonaise (complété par des espaces),
le code du jeu n'est pas modifié.

  python outils\\script\\divers.py extraire  -> scripts\\divers_jp.txt
  Traduction : scripts\\divers_fr.txt (même format ; « ; longueur N » = nombre de cases maximum).
  inserer() est appelé par outils\\vwf\\build_vwf.py.
Non traités (lus 2 octets par 2 via des tables, à vérifier en jeu) : choix des coups francs ($04:D680-D720).
"""
import os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import script as S, menus as M

# (adresse fichier, description) ; texte japonais jusqu'au FC
TEXTES = [(0x25BF9, 'sélection : choisir une équipe ($04:DBF9, LDA #$DBF9)'),
          (0x25C06, 'sélection : choisir un joueur ($04:DC06)'),
          (0x25C14, 'sélection : choisir l\'équipe adverse ($04:DC14)'),
          (0x25C23, 'sélection : choisir un joueur adverse ($04:DC23)'),
          (0x25D16, 'tactique ($04:DD16, champ de 8)'),
          (0x25D1F, 'tactique ($04:DD1F, champ de 8)'),
          (0x25D28, 'tactique ($04:DD28, champ de 8)'),
          (0x0C3B8, 'options : mode son ($01:C3B8)')]

def jp(rom, o):
    e = o
    while rom[e] != 0xFC: e += 1
    return bytes(rom[o:e])

def extraire():
    rom = S.chemin('rom', 'Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc'); rom = open(rom, 'rb').read()
    out = ['; Textes isolés - japonais. Traduits sur place : ne pas dépasser la longueur indiquée (police à largeur fixe).']
    for o, d in TEXTES:
        b = jp(rom, o)
        out += ['', '<D-%06X>  ; %s ; longueur %d' % (o, d, len(b)), M.decoder(b, S.TBL_JP)]
    p = S.chemin('scripts', 'divers_jp.txt'); open(p, 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('écrit', p)

def lire(p):
    d = {}; cle = None
    for l in open(p, encoding='utf-8-sig'):
        l = l.rstrip('\r\n'); m = re.match(r'^<D-([0-9A-Fa-f]{6})>', l)
        if m: cle = int(m.group(1), 16); d[cle] = ''; continue
        if cle is None or l.startswith(';'): continue
        d[cle] += l
    return d

def inserer(rom, enc):
    p = S.chemin('scripts', 'divers_fr.txt')
    if not os.path.exists(p): return
    orig = open(S.chemin('rom', 'Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc'), 'rb').read()
    fr = lire(p); n = 0
    for o, d in TEXTES:
        b0 = jp(orig, o); t = fr.get(o)
        if t is None or t == M.decoder(b0, S.TBL_JP): continue
        b = M.encoder(t, enc)
        if len(b) > len(b0): raise ValueError('divers %06X : « %s » trop long (%d > %d)' % (o, t, len(b), len(b0)))
        rom[o:o + len(b0)] = b + bytes(len(b0) - len(b)); n += 1
    print('divers : %d textes traduits sur place' % n)

if __name__ == '__main__':
    if sys.argv[1:2] == ['extraire']: extraire()
    else: print(__doc__)
