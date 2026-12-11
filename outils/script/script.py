# -*- coding: utf-8 -*-
"""
CT4-FR : extraction et réinsertion des scripts de dialogue.

  python outils\\script\\script.py extraire      -> scripts\\scriptNN_jp.txt (japonais, une entrée par bloc)
  La réinsertion est appelée par outils\\vwf\\build_vwf.py (fonction inserer) : elle lit scripts\\scriptNN_fr.txt.

Format des fichiers :
  <02-75>                 en-tête d'entrée (script 02, entrée 75)
  texte...                les retours à la ligne du fichier sont ignorés ; les vrais sont écrits [LIGNE]
  [PAUSE:09]              code de contrôle avec ses octets de paramètre (hexadécimal)
  <NOM_SAISI_1>           code de nom variable (sans paramètre)
  {A3}                    octet brut
Dans le fichier français, seules les entrées présentes et non vides sont réinsérées.
Les entrées avec branchements (codes FB / FF) sont marquées « BRUT » : pas encore réinsérables.

Réinsertion : le texte français va dans les banques $32 et suivantes ; l'entrée japonaise
est remplacée par FD + adresse longue (crochet outils\\script\\textes.asm).
"""
import os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
def chemin(*p): return os.path.join(RACINE, *p)

# script : (n°, table de pointeurs (fichier), nb d'entrées, début de banque (fichier), fin du texte (exclue))
SCRIPTS = [('01', 0x80008, 100, 0x80000, 0x871BC),
           ('02', 0x88000, 76,  0x88000, 0x8FA89),
           ('03', 0x90000, 382, 0x90000, 0x94F48)]
# octets de paramètre de chaque code de contrôle (lu dans les routines du moteur $03:80FB)
PARAM = {0xD4:1, 0xD5:1, 0xEA:1, 0xF1:1, 0xF2:1, 0xF3:1, 0xF6:1, 0xFA:1, 0xF4:2, 0xF5:2, 0xFB:2}
FIN = (0xF8, 0xFE)
DEBUT_FR = 0x190000          # banque $32
FIN_FR   = 0x200000

def lire_tbl(p, maxi=0x100):
    t = {}
    for l in open(p, encoding='utf-8'):
        l = l.rstrip('\r\n')
        if '=' in l:
            k, v = l.split('=', 1)
            if len(k) == 2 and int(k, 16) < maxi: t[int(k, 16)] = v
    return t

TBL_JP = lire_tbl(chemin('ct4_jp.tbl'))
CODES = {k: v for k, v in TBL_JP.items() if k >= 0xD3}          # noms des codes de contrôle
NOMS = {v.strip('[]<>'): k for k, v in CODES.items()}

def pointeurs(rom, s):
    n, tab, nb, banque, fin = s
    return [banque + int.from_bytes(rom[tab+2*i:tab+2*i+2], 'little') - 0x8000 for i in range(nb)]

def entrees(rom, s):
    """[(index, début, fin, brut)] ; fin = après [FIN] ; brut = contient des branchements."""
    ps = pointeurs(rom, s); res = []
    for i, a in enumerate(ps):
        x = a; brut = False
        while True:
            c = rom[x]; x += 1 + PARAM.get(c, 0)
            if c in (0xFB, 0xFF): brut = True
            if c in FIN or c == 0xFB or x >= s[4] + 0x400: break
        res.append((i, a, x, brut))
    return res

def decoder(b, tbl):
    out = []; x = 0
    while x < len(b):
        c = b[x]; x += 1
        if c in CODES:
            n = PARAM.get(c, 0); nom = CODES[c]
            if n:
                out.append('%s:%s]' % (nom[:-1], ''.join('%02X' % v for v in b[x:x+n]))); x += n
            else: out.append(nom)
            if c in (0xFC,) : out.append('\n')
            if c in (0xFA,) : out.append('\n')
        elif c in tbl and tbl[c] not in ('', None): out.append(tbl[c])
        else: out.append('{%02X}' % c)
    return ''.join(out)

def extraire():
    rom = open(chemin('rom', 'Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc'), 'rb').read()
    for s in SCRIPTS:
        lignes = ['; Script %s (table 0x%X) - japonais. Généré par outils\\script\\script.py extraire.' % (s[0], s[1])]
        for i, a, f, brut in entrees(rom, s):
            lignes.append('')
            lignes.append('<%s-%02d>  ; 0x%X%s' % (s[0], i, a, '  BRUT (branchements, pas encore réinsérable)' if brut else ''))
            lignes.append(decoder(rom[a:f], TBL_JP).rstrip('\n'))
        p = chemin('scripts', 'script%s_jp.txt' % s[0])
        open(p, 'w', encoding='utf-8').write('\n'.join(lignes) + '\n'); print('écrit', p)

def encoder(txt, enc):
    out = bytearray(); x = 0
    txt = txt.replace('\r', '').replace('\n', '')
    while x < len(txt):
        c = txt[x]
        if c in '[<':
            j = txt.index(']' if c == '[' else '>', x); corps = txt[x+1:j]; x = j + 1
            nom, _, prm = corps.partition(':')
            if nom not in NOMS: raise ValueError('code inconnu : ' + corps)
            out.append(NOMS[nom]); out += bytes.fromhex(prm)
            assert len(bytes.fromhex(prm)) == PARAM.get(NOMS[nom], 0), 'paramètres de ' + corps
        elif c == '{':
            j = txt.index('}', x); out += bytes.fromhex(txt[x+1:j]); x = j + 1
        else:
            if c not in enc: raise ValueError('caractère absent de ct4_fr.tbl : %r' % c)
            out.append(enc[c]); x += 1
    return bytes(out)

def lire_fr(p):
    ent = {}; cle = None
    for l in open(p, encoding='utf-8'):
        l = l.rstrip('\r\n')
        m = re.match(r'^<(\d\d)-(\d+)>', l)
        if m: cle = (m.group(1), int(m.group(2))); ent[cle] = []; continue
        if l.startswith(';') or cle is None: continue
        ent[cle].append(l)
    return {k: '\n'.join(v).strip() for k, v in ent.items() if '\n'.join(v).strip()}

def inserer(rom, enc):
    """Insère scripts\\scriptNN_fr.txt dans rom (bytearray). enc : caractère -> code (ct4_fr.tbl)."""
    pos = DEBUT_FR; n = 0
    for s in SCRIPTS:
        p = chemin('scripts', 'script%s_fr.txt' % s[0])
        if not os.path.exists(p): continue
        fr = lire_fr(p); ent = {i: (a, f, brut) for i, a, f, brut in entrees(rom, s)}
        for (num, i), txt in sorted(fr.items()):
            if num != s[0]: continue
            a, f, brut = ent[i]
            if brut: raise ValueError('<%s-%02d> : entrée à branchements, pas encore gérée' % (num, i))
            b = encoder(txt, enc)
            if b[-1:] not in (b'\xf8', b'\xfe'): b += b'\xf8'
            if f - a < 4: raise ValueError('<%s-%02d> : entrée trop courte pour le saut' % (num, i))
            if (pos & 0x7FFF) + len(b) > 0x8000: pos = (pos | 0x7FFF) + 1       # pas de texte à cheval sur deux banques
            assert pos + len(b) <= FIN_FR, 'plus de place pour les textes'
            rom[pos:pos+len(b)] = b
            snes = ((pos // 0x8000) << 16) | 0x8000 | (pos & 0x7FFF)
            rom[a:a+4] = bytes([0xFD, snes & 0xFF, (snes >> 8) & 0xFF, snes >> 16])
            pos += len(b); n += 1
    print('textes réinsérés :', n, 'entrées, %d octets' % (pos - DEBUT_FR))

if __name__ == '__main__':
    if sys.argv[1:] == ['extraire']: extraire()
    else: print(__doc__)
