# -*- coding: utf-8 -*-
"""
CT4-FR : extraction et réinsertion des scripts de dialogue.

  python outils\\script\\script.py extraire      -> scripts\\scriptNN_jp.txt (japonais, une entrée par bloc)
  python outils\\script\\script.py textes        -> scripts\\scriptNN_textes_jp.txt (phrases seules, numérotées)
  python outils\\script\\script.py fusionner     scripts\\scriptNN_textes_fr.txt -> scripts\\scriptNN_fr.txt (phrases remises entre les codes)
  python outils\\script\\script.py textes        -> scripts\\scriptNN_textes_jp.txt (phrases seules, numérotées)
  python outils\\script\\script.py fusionner     scripts\\scriptNN_textes_fr.txt -> scripts\\scriptNN_fr.txt
  La réinsertion est appelée par outils\\vwf\\build_vwf.py (fonction inserer) : elle lit scripts\\scriptNN_fr.txt.

Format des fichiers :
  <02-75>                 en-tête d'entrée (script 02, entrée 75)
  texte...                les retours à la ligne du fichier sont ignorés ; les vrais sont écrits [LIGNE]
  [PAUSE:09]              code de contrôle avec ses octets de paramètre (hexadécimal)
  <NOM_SAISI_1>           code de nom variable (sans paramètre)
  {A3}                    octet brut
Le fichier français contient toutes les entrées ; une entrée laissée en japonais garde le texte d'origine.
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
FIN_FR   = 0x1F0000          # banques $32-$3D (banque $3E = noms, voir noms.py)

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
            lignes.append('<%s-%02d>  ; 0x%X%s' % (s[0], i, a, '  ; BRUT (branchements) : voir le bloc <%s-Bxx>' % s[0] if brut else ''))
            lignes.append(decoder(rom[a:f], TBL_JP).rstrip('\n') if not brut else '; (texte dans le bloc ci-dessous)')
        lignes += texte_blocs(rom, s)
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
        if re.match(r'^<\d\d-B\d\d>', l): cle = None; continue          # bloc BRUT : lu par lire_blocs
        if l.startswith(';') or cle is None: continue
        ent[cle].append(l)
    return {k: '\n'.join(v).strip() for k, v in ent.items() if '\n'.join(v).strip()}

INV_JP = {}
for _k, _v in sorted(TBL_JP.items()):
    if _k < 0xD3 and len(_v) == 1 and _v not in INV_JP: INV_JP[_v] = _k

def _pareil(txt, octets):
    """Le texte est-il resté le japonais d'origine (comparaison octet par octet) ?"""
    try: return encoder(txt, INV_JP) == bytes(octets)
    except (ValueError, AssertionError): return False

def inserer(rom, enc):
    """Insère scripts\\scriptNN_fr.txt dans rom (bytearray). enc : caractère -> code (ct4_fr.tbl)."""
    pos = DEBUT_FR; n = 0
    orig = open(chemin('rom', 'Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc'), 'rb').read()
    for s in SCRIPTS:
        p = chemin('scripts', 'script%s_fr.txt' % s[0])
        if not os.path.exists(p): continue
        fr = lire_fr(p); ent = {i: (a, f, brut) for i, a, f, brut in entrees(rom, s)}
        for (num, i), txt in sorted(fr.items()):
            if num != s[0]: continue
            a, f, brut = ent[i]
            if brut: continue                          # entrée à branchements : gérée par les blocs (<NN-Bkk>)
            if _pareil(txt, orig[a:f]): continue      # resté en japonais : texte d'origine
            b = encoder(txt, enc)
            if b[-1:] not in (b'\xf8', b'\xfe'): b += b'\xf8'
            if f - a < 4: raise ValueError('<%s-%02d> : entrée trop courte pour le saut' % (num, i))
            if (pos & 0x7FFF) + len(b) > 0x8000: pos = (pos | 0x7FFF) + 1       # pas de texte à cheval sur deux banques
            assert pos + len(b) <= FIN_FR, 'plus de place pour les textes'
            rom[pos:pos+len(b)] = b
            snes = ((pos // 0x8000) << 16) | 0x8000 | (pos & 0x7FFF)
            rom[a:a+4] = bytes([0xFD, snes & 0xFF, (snes >> 8) & 0xFF, snes >> 16])
            pos += len(b); n += 1
        pos = inserer_blocs(rom, enc, s, orig, p, pos)
    print('textes réinsérés :', n, 'entrées, %d octets' % (pos - DEBUT_FR))

# ---------------------------------------------------------------------------
#  Textes seuls (pour traduire hors des codes) et fusion
#  scripts\scriptNN_textes_jp.txt : une ligne par segment de texte, « 02-75.03|texte »
#  Un segment = texte entre deux codes de contrôle [..] ; les noms variables <..> restent dans le texte.
#  Pour traduire : copier en scriptNN_textes_fr.txt et remplacer le texte après « | » (garder l'identifiant).
# ---------------------------------------------------------------------------
SEG = re.compile(r'(\[[^\]]*\]|\{[0-9A-Fa-f]{2}\}|\n)')

def segments(txt):
    """Découpe un texte décodé : [(est_texte, morceau)]."""
    return [(not SEG.fullmatch(m) , m) for m in SEG.split(txt) if m != '']

def _vide(m): return m.strip(' \u3000') == ''

def textes():
    rom = open(chemin('rom', 'Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc'), 'rb').read()
    for s in SCRIPTS:
        out = ['; Script %s : textes seuls. Garder « NN-EE.SS| » ; traduire après la barre. Ligne supprimée = non traduite ; texte vide = ligne vide à l\'écran.' % s[0]]
        for i, a, f, brut in entrees(rom, s):
            if brut: continue
            k = 0; bloc = []
            for est, m in segments(decoder(rom[a:f], TBL_JP)):
                if est and not _vide(m):
                    k += 1; bloc.append('%s-%02d.%02d|%s' % (s[0], i, k, m))
            if bloc: out.append(''); out += bloc
        p = chemin('scripts', 'script%s_textes_jp.txt' % s[0])
        open(p, 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('écrit', p)

def fusionner():
    rom = open(chemin('rom', 'Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc'), 'rb').read()
    for s in SCRIPTS:
        p = chemin('scripts', 'script%s_textes_fr.txt' % s[0])
        if not os.path.exists(p): continue
        tr = {}
        for l in open(p, encoding='utf-8'):
            l = l.rstrip('\r\n'); m = re.match(r'^(\d\d)-(\d+)\.(\d+)\|(.*)$', l)
            if m: tr[(int(m.group(2)), int(m.group(3)))] = m.group(4)      # présente mais vide = ligne vide
        out = ['; Script %s - français, généré par « script.py fusionner » depuis %s' % (s[0], os.path.basename(p))]
        manque = []; n = 0
        for i, a, f, brut in entrees(rom, s):
            if brut or not any(e == i and tr[(e, k)].strip() for e, k in tr):
                out += ['', '<%s-%02d>%s' % (s[0], i, '  ; BRUT (branchements)' if brut else ''), decoder(rom[a:f], TBL_JP).rstrip('\n')]
                continue
            k = 0; morceaux = []
            for est, m in segments(decoder(rom[a:f], TBL_JP)):
                if est and not _vide(m):
                    k += 1
                    if (i, k) in tr: morceaux.append(tr[(i, k)])
                    else: manque.append('%s-%02d.%02d' % (s[0], i, k)); morceaux.append(m)
                elif est: morceaux.append(' ' * len(m))
                else: morceaux.append(m)
            out += ['', '<%s-%02d>' % (s[0], i), ''.join(morceaux).rstrip('\n')]; n += 1
        if manque: print('script %s : segments non traduits (entrées ignorées à la réinsertion si japonais) :' % s[0], ' '.join(manque[:20]), '...' if len(manque) > 20 else '')
        q = chemin('scripts', 'script%s_fr.txt' % s[0])
        open(q, 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('écrit', q, '(%d entrées)' % n)

# ---------------------------------------------------------------------------
#  Entrées à branchements (BRUT) : FB = saut 16 bits, FF t = choix (t = type de condition, puis K[t] adresses 16 bits).
#  Tout le code atteint depuis ces entrées est extrait en blocs <NN-Bkk> (segments contigus) avec :
#    [ETIQ:AAAA]  point d'arrivée d'une branche (adresse d'origine)     [ALLER:AAAA]  saut (FB)
#    [CHOIX:tt:AAAA,BBBB,…]  choix (FF)                                  [ENTREE:NN-EE] le bloc rejoint une entrée normale
#  À la réinsertion, tous les blocs d'un script sont assemblés d'un seul tenant dans une banque libre, les adresses
#  recalculées, et chaque entrée BRUT reçoit le saut long FD à son adresse d'origine.
# ---------------------------------------------------------------------------
K_FF = {0: 3, 1: 4, 2: 2, 3: 4, 4: 14, 5: 7, 6: 6, 7: 110, 8: 2, 9: 2, 10: 3, 11: 4, 12: 2, 13: 2}
SPECIAL = re.compile(r'(\[ETIQ:[0-9A-F]{4}\]|\[ALLER:[0-9A-F]{4}\]|\[CHOIX:[0-9A-F]{2}:[0-9A-F,]+\]|\[ENTREE:\d\d-\d+\])')

def _adr(bank, v): return bank + v - 0x8000

def blocs(rom, s):
    """(segments [(début, fin_exclue)], étiquettes {fichier}, inclusions {fichier: n° entrée}, entrées BRUT {fichier: n°})"""
    E = entrees(rom, s); bank = s[3]
    brut = {a: i for i, a, f, b in E if b}; normal = {a: i for i, a, f, b in E if not b}
    R = set(); lab = set(brut); inc = {}; work = list(brut); vu = set()
    while work:
        x = work.pop()
        if x in vu: continue
        vu.add(x)
        while x not in R:
            if x in normal and x not in brut: inc[x] = normal[x]; break
            c = rom[x]
            if c == 0xFB:
                t = _adr(bank, int.from_bytes(rom[x+1:x+3], 'little')); R.update(range(x, x+3)); lab.add(t); work.append(t); break
            if c == 0xFF:
                k = K_FF[rom[x+1]]; R.update(range(x, x+2+2*k))
                for j in range(k):
                    t = _adr(bank, int.from_bytes(rom[x+2+2*j:x+4+2*j], 'little')); lab.add(t); work.append(t)
                break
            n = 1 + PARAM.get(c, 0); R.update(range(x, x+n)); x += n
            if c in FIN: break
    seg = []
    for x in sorted(R):
        if seg and x == seg[-1][1]: seg[-1][1] = x + 1
        else: seg.append([x, x + 1])
    fins = {f for d, f in seg}
    seg += [[x, x] for x in inc if x not in fins]          # entrée normale atteinte par un saut seulement
    seg.sort()
    return seg, lab, inc, brut

def decoder_bloc(rom, s, deb, fin, lab, inc):
    bank = s[3]; out = []; x = deb
    while x < fin:
        if x in lab: out.append('[ETIQ:%04X]' % (0x8000 + x - bank))
        c = rom[x]
        if c == 0xFB:
            out.append('[ALLER:%04X]' % int.from_bytes(rom[x+1:x+3], 'little')); x += 3; continue
        if c == 0xFF:
            t = rom[x+1]; k = K_FF[t]
            out.append('[CHOIX:%02X:%s]\n' % (t, ','.join('%04X' % int.from_bytes(rom[x+2+2*j:x+4+2*j], 'little') for j in range(k))))
            x += 2 + 2*k; continue
        n = 1 + PARAM.get(c, 0); out.append(decoder(rom[x:x+n], TBL_JP)); x += n
    if fin in inc:
        if fin in lab: out.append('[ETIQ:%04X]' % (0x8000 + fin - bank))
        out.append('[ENTREE:%s-%02d]' % (s[0], inc[fin]))
    return ''.join(out)

def texte_blocs(rom, s):
    seg, lab, inc, brut = blocs(rom, s); L = []
    for k, (d, f) in enumerate(seg):
        ent = sorted(brut[a] for a in brut if d <= a < f)
        L += ['', '<%s-B%02d>  ; BRUT : bloc 0x%X-0x%X, entrées %s. Garder tels quels [ETIQ] [ALLER] [CHOIX] [ENTREE].'
              % (s[0], k, d, f - 1, ' '.join('%s-%02d' % (s[0], e) for e in ent)), decoder_bloc(rom, s, d, f, lab, inc).rstrip('\n')]
    return L

def lire_blocs(p, num):
    d = {}; cle = None
    for l in open(p, encoding='utf-8-sig'):
        l = l.rstrip('\r\n'); m = re.match(r'^<(\d\d)-B(\d\d)>', l)
        if m: cle = int(m.group(2)) if m.group(1) == num else None; d.setdefault(cle, []); continue
        if re.match(r'^<\d\d-\d+>', l): cle = None; continue
        if cle is None or l.startswith(';'): continue
        d[cle].append(l)
    return {k: '\n'.join(v) for k, v in d.items() if k is not None}

def inserer_blocs(rom, enc, s, orig, p, pos, forcer=False):
    seg, lab, inc, brut = blocs(orig, s)
    if not seg: return pos
    jp = {k: decoder_bloc(orig, s, d, f, lab, inc) for k, (d, f) in enumerate(seg)}
    fr = lire_blocs(p, s[0])
    if not forcer and all(re.sub(r'\s', '', fr.get(k, jp[k])) == re.sub(r'\s', '', jp[k]) for k in jp): return pos   # rien de traduit
    ent_fr = lire_fr(p); E = {i: (a, f) for i, a, f, b in entrees(orig, s)}
    def code_entree(i):
        a, f = E[i]; t = ent_fr.get((s[0], i))
        if t is None or _pareil(t, orig[a:f]): return bytes(orig[a:f])
        b = encoder(t, enc)
        return b if b[-1:] in (b'\xf8', b'\xfe') else b + b'\xf8'
    # assemblage : passe 1 (tailles) puis passe 2 (adresses), tout dans une seule banque
    def assembler(base):
        out = bytearray(); pos_lab = {}; fix = []
        for k in range(len(seg)):
            t = fr.get(k, jp[k]); traduit = re.sub(r'\s', '', t) != re.sub(r'\s', '', jp[k])
            e = enc if traduit else INV_JP
            for m in SPECIAL.split(t.replace('\r', '').replace('\n', '')):
                if not m: continue
                if m.startswith('[ETIQ:'): pos_lab[int(m[6:10], 16)] = len(out)
                elif m.startswith('[ALLER:'): out.append(0xFB); fix.append((len(out), int(m[7:11], 16))); out += b'\0\0'
                elif m.startswith('[CHOIX:'):
                    t_, l_ = m[7:-1].split(':'); out += bytes([0xFF, int(t_, 16)])
                    for v in l_.split(','): fix.append((len(out), int(v, 16))); out += b'\0\0'
                elif m.startswith('[ENTREE:'): out += code_entree(int(m[8:-1].split('-')[1]))
                else: out += encoder(m, e)
        for o, v in fix:
            if v not in pos_lab: raise ValueError('script %s : étiquette %04X absente des blocs' % (s[0], v))
            a = base + pos_lab[v]; out[o:o+2] = (0x8000 | (a & 0x7FFF)).to_bytes(2, 'little')
        return out, pos_lab
    taille = len(assembler(0)[0])
    if (pos & 0x7FFF) + taille > 0x8000: pos = (pos | 0x7FFF) + 1
    assert pos + taille <= FIN_FR, 'plus de place pour les blocs'
    out, pos_lab = assembler(pos)
    rom[pos:pos+len(out)] = out
    for a, i in brut.items():                                  # saut long à l'adresse d'origine de chaque entrée BRUT
        v = 0x8000 + a - s[3]; snes = ((pos + pos_lab[v]) // 0x8000 << 16) | 0x8000 | ((pos + pos_lab[v]) & 0x7FFF)
        rom[a:a+4] = bytes([0xFD, snes & 0xFF, (snes >> 8) & 0xFF, snes >> 16])
    print('script %s : blocs BRUT réinsérés (%d octets)' % (s[0], len(out)))
    return pos + len(out)

if __name__ == '__main__':
    cmd = sys.argv[1:2]
    if cmd == ['extraire']: extraire()
    elif cmd == ['textes']: textes()
    elif cmd == ['fusionner']: fusionner()
    else: print(__doc__)
