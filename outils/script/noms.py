# -*- coding: utf-8 -*-
"""
CT4-FR : noms du jeu (joueurs, équipes, techniques, mots du commentaire).

23 tables de pointeurs en banque $00, listées par une table de tables en $00:B000 (fichier 0x3000).
Toutes passent par la routine $00:88D5 (vecteur JSL $00FF2C) qui renvoie l'adresse du nom dans $C3-$C5 ;
les 6 appelants lisent le nom avec LDA [$C3],Y. Le crochet outils\\script\\noms.asm fait chercher la routine
dans une copie des tables en banque $3E (NOMS_BANQUE) : plus de limite de place.

  python outils\\script\\noms.py extraire  -> scripts\\noms_jp.txt   (même format que les scripts : <00-001> puis つばさ[LIGNE])
  Traduction : scripts\\noms_fr.txt, même format, toutes les entrées présentes ; entrée laissée en japonais = nom d'origine.
  La réinsertion (inserer) est appelée par outils\\vwf\\build_vwf.py.
Chaque nom se termine par [LIGNE] (FC), ajouté automatiquement.
"""
import os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import script as S

MAITRE = 0x3000                 # table des 23 tables ($00:B000)
NB = [256, 256, 85, 78, 17, 15, 6, 6, 4, 4, 1, 7, 2, 2, 2, 2, 1, 2, 3, 1, 1, 1, 10]
DESC = ['joueurs (1)', 'joueurs (2)', 'équipes / villes', 'tirs', 'dribbles', 'tacles', 'passes', 'combinaisons',
        'interceptions', 'contres', 'dégagement poings', 'arrêts', 'sauts', 'dégagements', 'dégagements (2)', 'contrôles',
        'laisser passer', 'duels', 'sorties', 'se placer', 'parer le tir', 'parer le dribble', 'mots du commentaire']
NOMS_BANQUE = 0x3E
NOMS_FICHIER = NOMS_BANQUE * 0x8000          # 0x1F0000

def rom_jp():
    return open(S.chemin('rom', 'Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc'), 'rb').read()

def noms_jp(rom):
    """[[octets du nom sans FC, ...] par table]"""
    res = []
    for t in range(23):
        tab = int.from_bytes(rom[MAITRE+2*t:MAITRE+2*t+2], 'little') - 0x8000
        L = []
        for i in range(NB[t]):
            p = int.from_bytes(rom[tab+2*i:tab+2*i+2], 'little') - 0x8000
            e = p
            while rom[e] != 0xFC: e += 1
            L.append(rom[p:e])
        res.append(L)
    return res

ENTETE = ('; Noms du jeu - %s. Même format que les scripts : un bloc <TT-EEE> par nom (table-entrée), texte terminé par [LIGNE].',
          '; Toutes les entrées sont présentes ; une entrée non traduite garde le japonais d\'origine.')

def ecrire(p, N, textes, langue):
    out = [ENTETE[0] % langue, ENTETE[1]]
    for t, L in enumerate(N):
        mx = max(len(S.decoder(b, S.TBL_JP)) for b in L)
        out += ['', '; --- table %02d : %s (%d entrées, %d caractères max en japonais)' % (t, DESC[t], len(L), mx)]
        for i in range(len(L)):
            out += ['', '<%02d-%03d>' % (t, i), textes[(t, i)]]
    open(p, 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('écrit', p)

def textes_jp(N):
    return {(t, i): S.decoder(b + b'\xfc', S.TBL_JP).rstrip('\n') for t, L in enumerate(N) for i, b in enumerate(L)}

def extraire():
    N = noms_jp(rom_jp())
    ecrire(S.chemin('scripts', 'noms_jp.txt'), N, textes_jp(N), 'japonais')

def lire(p):
    d = {}; cle = None
    for l in open(p, encoding='utf-8-sig'):
        l = l.rstrip('\r\n')
        m = re.match(r'^<(\d\d)-(\d\d\d)>', l)
        if m: cle = (int(m.group(1)), int(m.group(2))); d[cle] = ''; continue
        if cle is None or l.startswith(';'): continue
        d[cle] += l
    return d

def inserer(rom, enc):
    """Écrit les tables de noms en banque $3E depuis scripts\\noms_fr.txt (entrée restée en japonais = octets d'origine)."""
    N = noms_jp(rom_jp()); jp = textes_jp(N)
    p = S.chemin('scripts', 'noms_fr.txt')
    fr = lire(p) if os.path.exists(p) else {}
    tables = 2 * 23; taille_tab = 2 * sum(NB)
    textes = bytearray(); vus = {}; tab_bytes = bytearray(); n = 0
    for t, L in enumerate(N):
        for i, b in enumerate(L):
            f = fr.get((t, i), jp[(t, i)])
            if f.strip() and f != jp[(t, i)]:
                b = S.encoder(f, enc); n += 1
            else:
                b = bytes(b) + b'\xfc'
            if not b.endswith(b'\xfc'): b += b'\xfc'
            if b not in vus:
                vus[b] = tables + taille_tab + len(textes); textes += b
            tab_bytes += (0x8000 + vus[b]).to_bytes(2, 'little')
    m = bytearray(); off = tables
    for t in range(23):
        m += (0x8000 + off).to_bytes(2, 'little'); off += 2 * NB[t]
    zone = m + tab_bytes + textes
    assert len(zone) <= 0x8000, 'noms : banque $3E pleine'
    rom[NOMS_FICHIER:NOMS_FICHIER+len(zone)] = zone
    print('noms : %d traduits, %d octets en banque $%02X' % (n, len(zone), NOMS_BANQUE))

if __name__ == '__main__':
    if sys.argv[1:2] == ['extraire']: extraire()
    else: print(__doc__)
