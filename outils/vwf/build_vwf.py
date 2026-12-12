# -*- coding: utf-8 -*-
"""
CT4-FR : construit une ROM de test avec la VWF 8x8 des dialogues (outils\\vwf\\vwf8.asm).
A lancer depuis C:\\CT4-Claude :   python outils\\vwf\\build_vwf.py
Entrées : rom\\Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc
          blocs\\police8_fr.bin              (police 8x8 : 256 codes x 8 octets d'encre ; menus en largeur fixe + VWF des dialogues)
          outils\\vwf\\ct4_fr.tbl             (encodage français)
          blocs\\titre_logo_edit_fr.bmp, blocs\\titre_soustitre_edit_fr.bmp (écran-titre, via outils\\titre\\titre.py)
Sortie  : rom\\CT4_FR_vwf_test.sfc  (+ outils\\vwf\\vwf_full.asm)
Option  : --sans-textes  (n'insère pas les textes de test)
"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.dirname(ICI))
import asm65816

def chemin(*p): return os.path.join(RACINE, *p)
rom = bytearray(open(chemin('rom','Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc'),'rb').read())
enc = {}
for l in open(os.path.join(ICI,'ct4_fr.tbl'),encoding='utf-8'):
    k,v = l.rstrip('\r\n').split('=',1)
    if int(k,16) < 0xD3 and len(v) == 1: enc[v] = int(k,16)
enc[' '] = 0
rom += b'\xff' * (0x200000 - len(rom))          # ROM étendue à 2 Mo (banques $30-$3F libres)

# --- police 8x8 (blocs\\police8_fr.bin : 256 codes x 8 octets d'encre, cellule 8x8)
P8 = open(chemin('blocs','police8_fr.bin'),'rb').read()
codes_fr = sorted(set(enc.values()) - {0})
# police de base (menus, largeur fixe) : plan 0 plein, plan 1 = encre (format d'origine en ROM 0x1E400)
for c in codes_fr:
    rom[0x1E400+c*16:0x1E400+c*16+16] = bytes(v for r in range(8) for v in (0xFF, P8[c*8+r]))
# police VWF (dialogues) : encre calée à gauche + largeur (dessin + 1 pixel)
ink = bytearray(256*8); wid = bytearray(256)
for c in codes_fr:
    rows = P8[c*8:c*8+8]; m = 0
    for r in rows: m |= r
    if not m: wid[c] = 4; continue
    g = next(x for x in range(8) if m & (0x80 >> x)); d = max(x for x in range(8) if m & (0x80 >> x))
    for r in range(8): ink[c*8+r] = (rows[r] << g) & 0xFF
    wid[c] = d - g + 2
wid[0] = 4
# Réserves de tuiles de la VWF : uniquement des tuiles de la police dont le code est inutilisé en français
# (les tuiles $100-$17F contiennent des graphismes permanents : portrait du commentateur, ATH du match)
POOLB = list(range(0x26,0x33)) + list(range(0x3F,0x6D))   # match : le jeu recharge 33-3E et 6F-9A ; 6D = « ; », 6E = « / »
POOLA = POOLB + [c for c in list(range(0x6F,0x78)) + [0x80] if c not in codes_fr]
dbl = lambda d: '\n'.join('        db ' + ','.join('$%02X'%b for b in d[i:i+16]) for i in range(0,len(d),16))
dwl = lambda d: '\n'.join('        dw ' + ','.join('$%04X'%b for b in d[i:i+8]) for i in range(0,len(d),8))
tables = f"""
POOLBN = {len(POOLB)}
POOLAN = {len(POOLA)}
org $318000
INK8:
{dbl(ink)}
WID8:
{dbl(wid)}
POOLB:
{dwl(POOLB)}
POOLA:
{dwl(POOLA)}
"""

# --- textes de test (optionnels) ; les textes de menus sont maintenant dans scripts\menus_fr.txt (outils\script\menus.py)
if '--sans-textes' not in sys.argv:
    def e(s): return bytes(enc[c] for c in s)
    def put(off, s, n):
        b = e(s); assert len(b) <= n, (s, n); rom[off:off+n] = b + bytes(n-len(b))
    def setptr(po, addr): rom[po] = addr & 0xFF; rom[po+1] = (addr >> 8) & 0xFF
    put(0x8FA52,'De nouveaux rivaux',18); put(0x8FA69,'Enfin !',7); put(0x8FA77,'Que ça commence!',16)
    # noms (dictionnaire, banque 00) : chaînes placées dans des emplacements de techniques sacrifiées
    for s,ptrs,p in (('Chilavert',[0x3798],0x41BC),('Sao Paulo',[0x3E28,0x3E2A,0x3E2C,0x3E2E,0x3E30],0x4228),('Testa',[0x308A],0x44CD),('Kaltz',[0x308E],0x44D3)):
        b = e(s)+b'\xfc'; rom[p:p+len(b)] = b
        for po in ptrs: setptr(po, p+0x8000)
    put(0x9365B,':',1); put(0x9365D,'engage.',7); put(0x93665,'En jeu !',8)
    pools = [[0x45C7,0x45EC],[0x45F8,0x4630],[0x4638,0x4660],[0x4703,0x474B]]
    for s,ptrs in (('Falcao',[0x3088]),('Strat',[0x3066]),('Jiu',[0x308C]),('Tsubasa',[0x3030]),('Rivelino',[0x3086]),
                   ('Bernardo',[0x3084]),('Oscar',[0x3082]),('Junière',[0x3080]),('Cerezo',[0x307E]),('Renato',[0x307A]),('Ishizaki',[0x3038])):
        b = e(s)+b'\xfc'; pl = next(p for p in pools if p[1]-p[0] >= len(b))
        a = pl[0]; rom[a:a+len(b)] = b; pl[0] += len(b)
        for po in ptrs: setptr(po, a+0x8000)

# --- mise en page : textes collés au cadre descendus d'une rangée (la moitié haute des lettres VWF doit avoir de la place)
# écran-titre avec sauvegarde ($01:AD74, CONTINUE / KICK OFF / ALL STAR) : fenêtre plus haute d'une rangée, choix en rangées 2, 4, 6
for o, b in ((0xAD75, 7), (0xAD79, 7), (0xAD7B, 2), (0xAD7F, 4), (0xAD83, 6)): rom[o] = b
rom[0xAD6C] = 0x02                               # écran-titre ($01:AD6A : 06, nb de choix, puis rangée/colonne/pointeur) : « KICK OFF » rangée 1 -> 2

# --- écran de saisie du nom (permanent) : grille 9 x 10, table des codes $06:94B9 (2 pages de 90, ordre colonne par colonne,
#     index = colonne*10 + rangée ; index $57 = « fin »), textes affichés $01:C3FD+ (fenêtres $01:A470 et $01:A47F / $01:A4AC)
GRILLE = ["a b c d e f g h i",          # le curseur démarre en haut à gauche (« a »)
          "j k l m n o p q r",
          "s t u v w x y z _",
          "A B C D E F G H I",
          "J K L M N O P Q R",
          "S T U V W X Y Z _",
          "é è ê à â ç ù û ô",
          "î ï - . , ' ! ? _",           # _ en colonne 8, rangée 7 = case « Fin » (index $57)
          "0 1 2 3 4 5 6 7 8",
          "9 ( ) « » ; + % /"]           # _ ailleurs = case vide (insère une espace)
def _code(c): return 0 if c == '_' else enc[c]
cells = [r.split(' ') for r in GRILLE]
assert all(len(r) == 9 for r in cells)
tab = bytes(_code(cells[r][c]) for c in range(9) for r in range(10))
rom[0x314B9:0x314B9+90] = tab; rom[0x314B9+90:0x314B9+180] = tab       # les deux pages identiques
# cases que le curseur saute ($06:9496 page 1 : nb + index, 15 o max ; $06:94A5 page 2 : 10 o max) = cases vides « _ » (hors « Fin »)
vides = [c*10 + r for c in range(9) for r in range(10) if cells[r][c] == '_' and (r, c) != (7, 8)]
assert len(vides) <= 9
for p_ in (0x31496, 0x314A5): rom[p_:p_+1+len(vides)] = bytes([len(vides)] + vides)
# nom par défaut si « Fin » sur un nom vide ($06:94AF, copié par $06:907B) : 6 caractères au lieu de 5 (LDY #$04 -> #$05 en $06:9079 ;
# $06:94B4, 2e copie japonaise, n'est lue nulle part)
assert rom[0x31079:0x3107B] == b'\xa0\x04'
rom[0x3107A] = 0x05
rom[0x314AF:0x314AF+6] = bytes(enc[c] for c in 'Tornad')
titre_nom = bytes(enc[c] for c in 'Ton nom ?') + b'\xfc'
assert len(titre_nom) <= 15; rom[0xC3FD:0xC3FD+len(titre_nom)] = titre_nom
a = 0xC40C; ptrs = []
for r in range(10):
    b = bytearray()
    for c in range(9):
        if r == 7 and c == 8: b = b[:-1] + bytes(enc[x] for x in 'Fin'); break   # surbrillance = case -1 à +1 : « Fin » une tuile à gauche
        b += bytes([_code(cells[r][c])]) + (b'\x00\x00' if c < 8 else b'')
    b = bytes(b).rstrip(b'\x00') + b'\xfc'
    rom[a:a+len(b)] = b; ptrs.append(a); a += len(b)
assert a <= 0xC5F2, 'textes de la saisie du nom trop longs'
for base in (0xA486, 0xA4B5):                    # 10 entrées (rangée, colonne, pointeur) par page
    for r in range(10):
        e = base + r*4
        rom[e] = 1 + 2*r; rom[e+1] = 2; rom[e+2] = ptrs[r] & 0xFF; rom[e+3] = (ptrs[r] >> 8) | 0x80

# --- formation avant match : cadre de l'équipe de droite (fenêtre $6D, $01:AEF5) élargi de 11 à 12 tuiles -> noms sur 8 lettres
assert rom[0xAEF5] == 0x0B and rom[0xAEF9] == 0x0B
rom[0xAEF5] = 0x0C; rom[0xAEF9] = 0x0C
# cadre de gauche (fenêtre $6C, $01:AEC2) : 12 tuiles et décalé d'une tuile à gauche (position = LDA #$7C61 ; STA $04FB en $06:E0A2 -> $7C60)
assert rom[0xAEC2] == 0x0B and rom[0xAEC6] == 0x0B and rom[0x360A2:0x360A5] == b'\xa9\x61\x7c'
rom[0xAEC2] = 0x0C; rom[0xAEC6] = 0x0C; rom[0x360A3] = 0x60

# --- écran-titre : logo et sous-titre français (outils\titre\titre.py)
sys.path.insert(0, os.path.join(os.path.dirname(ICI), 'titre'))
import titre
titre.logo(rom, chemin('blocs', 'titre_logo_edit_fr.bmp'))
titre.soustitre(rom, chemin('blocs', 'titre_soustitre_edit_fr.bmp'))

# --- scripts de dialogue français (scripts\scriptNN_fr.txt, outils\script\script.py) + crochet du saut long
sys.path.insert(0, os.path.join(os.path.dirname(ICI), 'script'))
import script
enc['\u3000'] = 0                                # espace japonaise = espace
enc['⚽'] = 0x9F                                  # ballon des titres de menus (dessin d'origine de la police, pas dans ct4_fr.tbl)
script.inserer(rom, enc)
import noms
noms.inserer(rom, enc)                          # noms (joueurs, équipes, techniques) en banque $3E
import menus
menus.inserer(rom, enc)                         # textes des menus en banque $3D
import divers
divers.inserer(rom, enc)                        # textes isolés, traduits sur place

src = tables + open(os.path.join(ICI,'vwf8.asm'),encoding='utf-8').read() \
      + open(os.path.join(os.path.dirname(ICI),'script','textes.asm'),encoding='utf-8').read() \
      + open(os.path.join(os.path.dirname(ICI),'script','noms.asm'),encoding='utf-8').read() \
      + open(os.path.join(os.path.dirname(ICI),'script','menus.asm'),encoding='utf-8').read()
open(os.path.join(ICI,'vwf_full.asm'),'w',encoding='utf-8').write(src)
for off, data in asm65816.Asm().assemble(src):
    rom[off:off+len(data)] = data
sortie = chemin('rom','CT4_FR_vwf_test.sfc')
# checksum de l'en-tête (LoROM, $7FDC complément / $7FDE somme), recalculé à chaque construction
rom[0x7FDC:0x7FE0] = b'\xff\xff\x00\x00'
cs = sum(rom) & 0xFFFF
rom[0x7FDC:0x7FE0] = bytes([(cs ^ 0xFFFF) & 0xFF, (cs ^ 0xFFFF) >> 8, cs & 0xFF, cs >> 8])
open(sortie,'wb').write(rom)
print('ROM VWF écrite :', sortie)
