# -*- coding: utf-8 -*-
"""
CT4-FR : vérifie (et corrige) un script français complet scripts\\scriptNN_fr.txt par rapport au japonais.

  python outils\\script\\verifier.py 01            -> rapport seulement
  python outils\\script\\verifier.py 01 --corriger -> écrit scripts\\scriptNN_fr.txt corrigé
  python outils\\script\\verifier.py 01 --corriger --couper -> idem + lignes trop larges coupées net (test)

Contrôles : toutes les entrées présentes ; codes [..] identiques au japonais, dans le même ordre ;
caractères présents dans la police ; largeur de chaque ligne en pixels (VWF).
Corrections automatiques : caractères remplacés (É->E, "..." -> « ... », œ -> oe…), <LIGNE> -> [LIGNE],
[LIGNE] manquant (ligne fusionnée recoupée au mot le plus proche de la coupure japonaise),
code différent remplacé par celui du japonais quand le nombre de codes est le même.
"""
import os, re, sys, difflib
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import script as S

PROVISOIRE = 'Texte provisoire'
LIMITE = 176                       # pixels : 22 caractères japonais de 8 pixels (lignes JP du script 01 : 22 max)
CODE = re.compile(r'(\[[^\]]*\]|\{[0-9A-Fa-f]{2}\})')
REMPL = {'É':'E','È':'E','Ê':'E','Ë':'E','À':'A','Â':'A','Ç':'C','Î':'I','Ï':'I','Ô':'O','Ù':'U','Û':'U',
         'œ':'oe','Œ':'OE','æ':'ae','ã':'a','õ':'o','ñ':'n','ü':'u','ë':'e','ö':'o','ä':'a','á':'a','í':'i','ó':'o','ú':'u',
         '’':"'", '‘':"'", '–':'-', '—':'-', '　':' ', '！':'!', '？':'?', '：':':'}

def largeurs():
    P8 = open(S.chemin('blocs', 'police8_fr.bin'), 'rb').read()
    enc = {v: k for k, v in S.lire_tbl(S.chemin('outils', 'vwf', 'ct4_fr.tbl'), 0xD3).items() if len(v) == 1}
    enc[' '] = 0
    w = {}
    for ch, c in enc.items():
        m = 0
        for r in P8[c*8:c*8+8]: m |= r
        if not m: w[ch] = 4; continue
        g = next(x for x in range(8) if m & (0x80 >> x)); d = max(x for x in range(8) if m & (0x80 >> x))
        w[ch] = d - g + 2
    w[' '] = 4
    return w

def nettoyer(t):
    t = t.replace('<LIGNE>', '[LIGNE]')
    for a, b in REMPL.items(): t = t.replace(a, b)
    # guillemets droits par paires -> « »
    n = [0]
    def g(m):
        n[0] += 1; return '«' if n[0] % 2 else '»'
    return re.sub('"', g, t)

def texte_px(s, W):
    s = re.sub(r'<[^>]*>', 'MMMMMMMM', s)         # nom variable : compté large (8 lettres)
    return sum(W.get(c, 8) for c in s)

def recouper(fr, jp):
    """Remet les [LIGNE] manquants : aligne les codes et coupe le texte fusionné."""
    pj = CODE.split(jp); pf = CODE.split(fr)
    cj = [x for x in pj if CODE.fullmatch(x)]; cf = [x for x in pf if CODE.fullmatch(x)]
    if cj == cf: return fr
    sm = difflib.SequenceMatcher(a=cf, b=cj, autojunk=False)
    ops = sm.get_opcodes()
    if any(op not in ('equal', 'insert', 'replace') for op, *_ in ops): return None
    # textes JP entre codes : tj[k] = texte avant le code k
    tj = [pj[0]]; k = 1
    while k < len(pj): tj.append(pj[k+1] if k+1 < len(pj) else ''); k += 2
    tf = [pf[0]]; k = 1
    while k < len(pf): tf.append(pf[k+1] if k+1 < len(pf) else ''); k += 2
    out = tf[0]
    for op, a1, a2, b1, b2 in ops:
        if op == 'equal':
            for a in range(a1, a2): out += cf[a] + tf[a+1]
        elif op == 'replace' and a2 - a1 == b2 - b1:
            for a, b in zip(range(a1, a2), range(b1, b2)): out += cj[b] + tf[a+1]
        elif op == 'insert' and all(cj[b] == '[LIGNE]' for b in range(b1, b2)) and b2 - b1 == 1:
            # le texte qui précède (fin de out) a fusionné deux lignes JP : couper au mot le plus proche
            m = re.search(r'([^\]\n]*)$', out); seg = m.group(1); avant = out[:m.start(1)]
            j1 = len(tj[b1].replace('\n', '')); j2 = len(tj[b1+1].replace('\n', '')) if b1+1 < len(tj) else 0
            cible = len(seg) * j1 / max(1, j1 + j2)
            esp = [i for i, c in enumerate(seg) if c == ' ' and 0 < i < len(seg) - 1]
            if not esp:                                  # rien à couper : ligne bidon à la place de la ligne manquante
                out += PROVISOIRE + '[LIGNE]\n'; continue
            i = min(esp, key=lambda i: abs(i - cible))
            out = avant + seg[:i] + '[LIGNE]\n' + seg[i+1:]
        else: return None
    return out

def couper(t, W):
    """Coupe net le texte de chaque ligne au-delà de LIMITE pixels (les codes sont gardés)."""
    out = []
    for ligne in re.split(r'(\[LIGNE\]|\[EFFACER:..\])', t):
        if re.fullmatch(r'\[LIGNE\]|\[EFFACER:..\]', ligne): out.append(ligne); continue
        px = 0; res = ''
        for m in re.split(r'(\[[^\]]*\]|\{..\}|<[^>]*>|\n)', ligne):
            if m == '': continue
            if re.fullmatch(r'\[[^\]]*\]|\{..\}|\n', m): res += m; continue
            if m.startswith('<'):
                px += 64
                if px <= LIMITE: res += m
                continue
            for c in m:
                px += W.get(c, 8)
                if px <= LIMITE: res += c
        out.append(res)
    return ''.join(out)

def verifier(num, corriger=False, coupe=False):
    W = largeurs()
    jp = S.lire_fr(S.chemin('scripts', 'script%s_jp.txt' % num))
    p = S.chemin('scripts', 'script%s_fr.txt' % num)
    fr = S.lire_fr(p)
    ok_ch = set(W) | {'\n'}
    pb = []; res = {}; jpo = []
    for k in sorted(jp):
        if k not in fr: pb.append('%s-%02d : entrée absente' % k); continue
        if re.sub(r'\s', '', fr[k]) == re.sub(r'\s', '', jp[k]):        # resté en japonais : normal, pas vérifié
            jpo.append('%s-%02d' % k); res[k] = fr[k]; continue
        t = nettoyer(fr[k]) if corriger else fr[k]
        cj = CODE.findall(jp[k]); cf = CODE.findall(t)
        if cj != cf and corriger:
            r = recouper(t, jp[k])
            if r is not None: t = r; cf = CODE.findall(t)
        if cj != cf: pb.append('%s-%02d : codes différents du japonais (%d / %d)' % (k[0], k[1], len(cj), len(cf)))
        if coupe: t = couper(t, W)
        corps = re.sub(r'\[[^\]]*\]|<[^>]*>|\{..\}', '', t)
        hors = sorted(set(c for c in corps if c not in ok_ch))
        if hors: pb.append('%s-%02d : caractères hors police %s' % (k[0], k[1], ' '.join(hors)))
        for ligne in re.split(r'\[LIGNE\]|\[EFFACER:..\]', t):
            txt = re.sub(r'\[[^\]]*\]|\{..\}|\n', '', ligne)
            px = texte_px(txt, W)
            if px > LIMITE: pb.append('%s-%02d : ligne trop large (%d px > %d) : %s' % (k[0], k[1], px, LIMITE, txt.strip()))
        res[k] = t
    for k in sorted(set(fr) - set(jp)): pb.append('%s-%02d : entrée en trop' % k)
    if corriger:
        brut = set(int(m) for m in re.findall(r'^<%s-(\d+)>.*BRUT' % num, open(S.chemin('scripts', 'script%s_jp.txt' % num), encoding='utf-8').read(), re.M))
        out = ['; Script %s - français (vérifié/corrigé par outils\\script\\verifier.py). Toutes les entrées ; non traduite = japonais.' % num]
        for k in sorted(res): out += ['', '<%s-%02d>%s' % (k[0], k[1], '  ; BRUT (branchements)' if k[1] in brut else ''), res[k]]
        open(p, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('script %s : %d entrées, %d en japonais (non traduites), %d problème(s)' % (num, len(fr), len(jpo), len(pb)))
    for x in pb: print('  ' + x)
    return pb

if __name__ == '__main__':
    verifier(sys.argv[1], '--corriger' in sys.argv, '--couper' in sys.argv)
