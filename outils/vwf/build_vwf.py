# -*- coding: utf-8 -*-
"""
CT4-FR : construit une ROM de test avec le moteur VWF.
A lancer depuis C:\\CT4-Claude :   python outils\\vwf\\build_vwf.py
Entrées : rom\\Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc
          rom\\Chrono Trigger (FR).sfc        (police VWF et largeurs)
          blocs\\police_fr_1E400.bin          (police 8x8 de base, lettres/chiffres)
          outils\\vwf\\ct4_fr.tbl             (encodage français)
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
ct  = open(chemin('rom','Chrono Trigger (FR).sfc'),'rb').read()
enc = {}
for l in open(os.path.join(ICI,'ct4_fr.tbl'),encoding='utf-8'):
    k,v = l.rstrip('\r\n').split('=',1)
    if int(k,16) < 0xD3 and len(v) == 1: enc[v] = int(k,16)
enc[' '] = 0
rom += b'\xff' * (0x200000 - len(rom))          # ROM étendue à 2 Mo (banques $30-$3F libres)

# --- police 8x8 de base (routines qui recopient les glyphes, ex. titre d'équipe)
old = open(chemin('blocs','police_fr_1E400.bin'),'rb').read()
for t in list(range(0x01,0x1B)) + list(range(0x33,0x3D)) + list(range(0x81,0x9B)) + [0x78,0x79]:
    rom[0x1E400+t*16:0x1E400+t*16+16] = old[t*16:t*16+16]

# --- police VWF (Chrono Trigger FR) : glyphes 8x12 2bpp + moitiés droites + largeurs
CTB, CTW = 0x3F2000, 0x260E2
ctchars = "    ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!?/“”:&()'.,=-+%♪ ♡… #èéêàùâîçïûô"
ctcode = {}
for i,c in enumerate(ctchars):
    if c != ' ' and c not in ctcode: ctcode[c] = 0xA0 + i
RIGHT = {'M':0x15A,'W':0x15F,'m':0x167,'w':0x16C,'&':0x176,'%':0x17A,'♡':0x17C}
glyph = lambda cc: ct[CTB+cc*24:CTB+cc*24+24]
font = bytearray(512*24); widths = bytearray(256); wide = bytearray(256)
qg = glyph(ctcode['?']); qw = ct[CTW + ctcode['?'] - 0xA0]
for code in range(256):
    if code == 0 or code >= 0xA0: widths[code] = 4; continue
    font[code*24:code*24+24] = qg; widths[code] = min(qw, 8)
for ch, code in enc.items():
    if ch == ' ' or ch not in ctcode: continue
    cc = ctcode[ch]; w = ct[CTW + cc - 0xA0]
    font[code*24:code*24+24] = glyph(cc); widths[code] = w
    if ch in RIGHT:
        font[0x1800+code*24:0x1800+code*24+24] = glyph(RIGHT[ch]); wide[code] = 1
    elif w > 8: widths[code] = 8
# réservoir de tuiles : en match, 01-32 et 3F-6E seulement ; hors match, tout
pool = list(range(0x01,0x33)) + list(range(0x3F,0x6F)) + list(range(0x33,0x3F)) + list(range(0x6F,0x9B)) + list(range(0x100,0x180))
NSLOTS1 = 0x32 + 0x30
t2s = [0xFFFF]*0x180
for i,t in enumerate(pool): t2s[t] = i
dbl = lambda d: '\n'.join('        db ' + ','.join('$%02X'%b for b in d[i:i+16]) for i in range(0,len(d),16))
dwl = lambda d: '\n'.join('        dw ' + ','.join('$%04X'%b for b in d[i:i+8]) for i in range(0,len(d),8))
tables = f"""
NSLOTS = {len(pool)}
NSLOTS1 = {NSLOTS1}
NSLOTSX2 = {2*len(pool)}
org $318000
FONT:
{dbl(font)}
WIDTHS:
{dbl(widths)}
WIDE:
{dbl(wide)}
SLOTTILE:
{dwl(pool)}
TILE2SLOT:
{dwl(t2s)}
"""

# --- textes de test (optionnels)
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
    put(0xC05D,'Infos',5); put(0xC063,'Equipe',6); put(0xC06A,'Plan',4); put(0xC06F,'Match',5); put(0xC636,'Top',3)
    put(0xC63A,'Début réunion.',14)
    put(0x9365B,':',1); put(0x9365D,'engage.',7); put(0x93665,'En jeu !',8)
    put(0xCC2A,'Quoi?',5); put(0xCD9A,'Attaq.',6); put(0xCDA1,'Défen.',6)
    pools = [[0x45C7,0x45EC],[0x45F8,0x4630],[0x4638,0x4660],[0x4703,0x474B]]
    for s,ptrs in (('Falcao',[0x3088]),('Strat',[0x3066]),('Jiu',[0x308C]),('Tsubasa',[0x3030]),('Rivelino',[0x3086]),
                   ('Bernardo',[0x3084]),('Oscar',[0x3082]),('Junière',[0x3080]),('Cerezo',[0x307E]),('Renato',[0x307A]),('Ishizaki',[0x3038])):
        b = e(s)+b'\xfc'; pl = next(p for p in pools if p[1]-p[0] >= len(b))
        a = pl[0]; rom[a:a+len(b)] = b; pl[0] += len(b)
        for po in ptrs: setptr(po, a+0x8000)
    a = 0xC6C9; tp = 0xA63E
    for s in ('Schéma','Défense','Rempl.','Niveau','Marque','Fin'):
        b = e(s)+b'\xfc'; rom[a:a+len(b)] = b; setptr(tp, a); a += len(b); tp += 4
    put(0xC67D,'Onze',4); put(0xC6AE,'Banc',6)

src = tables + open(os.path.join(ICI,'vwf.asm'),encoding='utf-8').read()
open(os.path.join(ICI,'vwf_full.asm'),'w',encoding='utf-8').write(src)
for off, data in asm65816.Asm().assemble(src):
    rom[off:off+len(data)] = data
sortie = chemin('rom','CT4_FR_vwf_test.sfc')
open(sortie,'wb').write(rom)
print('ROM VWF écrite :', sortie)
