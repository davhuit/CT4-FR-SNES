#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mini-assembleur 65816 pour le projet CT4-FR (LoROM).
Usage : python asm65816.py source.asm rom_entree.sfc rom_sortie.sfc

Syntaxe :
  org $03:8BC0        ; adresse SNES (LoROM) où écrire la suite
  label:              ; étiquette (globale) ; .local = étiquette locale au dernier label global
  lda #$12            ; immédiat 8 bits ; lda.w #$1234 / lda #$1234 (16 bits si > $FF)
  lda $12 / lda $1234 / lda $7E1234 (long)  ; taille déduite, forçable : lda.b / lda.w / lda.l
  lda ($12),y  lda [$12],y  lda $1234,x  lda ($12,x)  lda $12,s  lda ($12,s),y
  jsl label / jml label / jsr label / bra .boucle
  db $01,$02,"texte"   dw $1234,label   dl label
  base $7E2000        ; (optionnel) adresse d'exécution différente de l'adresse d'écriture
Commentaires : ';'.  Nombres : $hex, %bin, décimal.  Expressions simples : label+2, label-1, <label (octet bas), >label (octet haut), ^label (banque).
"""
import sys, re

OPC = {}
def op(name, mode, code): OPC[(name, mode)] = code
# modes : imp, acc, imm, dp, dpx, dpy, abs, absx, absy, long, longx, ind, indx, indy, indl, indly, sr, sry, absind, absindx, absindl, rel, rell, blk
tab = """
adc 69 imm 65 dp 75 dpx 6D abs 7D absx 79 absy 6F long 7F longx 72 ind 61 indx 71 indy 67 indl 77 indly 63 sr 73 sry
and 29 imm 25 dp 35 dpx 2D abs 3D absx 39 absy 2F long 3F longx 32 ind 21 indx 31 indy 27 indl 37 indly 23 sr 33 sry
cmp C9 imm C5 dp D5 dpx CD abs DD absx D9 absy CF long DF longx D2 ind C1 indx D1 indy C7 indl D7 indly C3 sr D3 sry
eor 49 imm 45 dp 55 dpx 4D abs 5D absx 59 absy 4F long 5F longx 52 ind 41 indx 51 indy 47 indl 57 indly 43 sr 53 sry
lda A9 imm A5 dp B5 dpx AD abs BD absx B9 absy AF long BF longx B2 ind A1 indx B1 indy A7 indl B7 indly A3 sr B3 sry
ora 09 imm 05 dp 15 dpx 0D abs 1D absx 19 absy 0F long 1F longx 12 ind 01 indx 11 indy 07 indl 17 indly 03 sr 13 sry
sbc E9 imm E5 dp F5 dpx ED abs FD absx F9 absy EF long FF longx F2 ind E1 indx F1 indy E7 indl F7 indly E3 sr F3 sry
sta 85 dp 95 dpx 8D abs 9D absx 99 absy 8F long 9F longx 92 ind 81 indx 91 indy 87 indl 97 indly 83 sr 93 sry
asl 0A acc 06 dp 16 dpx 0E abs 1E absx
lsr 4A acc 46 dp 56 dpx 4E abs 5E absx
rol 2A acc 26 dp 36 dpx 2E abs 3E absx
ror 6A acc 66 dp 76 dpx 6E abs 7E absx
inc 1A acc E6 dp F6 dpx EE abs FE absx
dec 3A acc C6 dp D6 dpx CE abs DE absx
bit 89 imm 24 dp 34 dpx 2C abs 3C absx
cpx E0 imm E4 dp EC abs
cpy C0 imm C4 dp CC abs
ldx A2 imm A6 dp B6 dpy AE abs BE absy
ldy A0 imm A4 dp B4 dpx AC abs BC absx
stx 86 dp 96 dpy 8E abs
sty 84 dp 94 dpx 8C abs
stz 64 dp 74 dpx 9C abs 9E absx
trb 14 dp 1C abs
tsb 04 dp 0C abs
jmp 4C abs 5C long 6C absind 7C absindx DC absindl
jml 5C long DC absindl
jsr 20 abs FC absindx
jsl 22 long
rep C2 imm
sep E2 imm
pea F4 abs
pei D4 ind
mvn 54 blk
mvp 44 blk
bcc 90 rel
bcs B0 rel
beq F0 rel
bmi 30 rel
bne D0 rel
bpl 10 rel
bra 80 rel
bvc 50 rel
bvs 70 rel
brl 82 rell
per 62 rell
"""
for line in tab.strip().splitlines():
    p = line.split(); name = p[0]
    for i in range(1, len(p), 2): op(name, p[i+1], int(p[i], 16))
for name, code in dict(clc=0x18, cld=0xD8, cli=0x58, clv=0xB8, sec=0x38, sed=0xF8, sei=0x78,
        dex=0xCA, dey=0x88, inx=0xE8, iny=0xC8, nop=0xEA, pha=0x48, phb=0x8B, phd=0x0B, phk=0x4B,
        php=0x08, phx=0xDA, phy=0x5A, pla=0x68, plb=0xAB, pld=0x2B, plp=0x28, plx=0xFA, ply=0x7A,
        rti=0x40, rtl=0x6B, rts=0x60, tax=0xAA, tay=0xA8, tcd=0x5B, tcs=0x1B, tdc=0x7B, tsc=0x3B,
        tsx=0xBA, txa=0x8A, txs=0x9A, txy=0x9B, tya=0x98, tyx=0xBB, wai=0xCB, xba=0xEB, xce=0xFB,
        stp=0xDB).items():
    op(name, 'imp', code)
SIZE = dict(imp=0, acc=0, dp=1, dpx=1, dpy=1, abs=2, absx=2, absy=2, long=3, longx=3, ind=1, indx=1,
            indy=1, indl=1, indly=1, sr=1, sry=1, absind=2, absindx=2, absindl=2, rel=1, rell=2, blk=2)

def lorom_to_file(a):
    bank = (a >> 16) & 0x7F; off = a & 0xFFFF
    if off < 0x8000: raise ValueError('adresse LoROM hors ROM : $%06X' % a)
    return bank * 0x8000 + (off - 0x8000)

class Asm:
    def __init__(self):
        self.labels = {}; self.out = []  # (fichier, octets)
    def num(self, s, pc, final):
        s = s.strip()
        m = re.match(r'^([<>^])(.*)$', s)
        if m:
            v = self.num(m.group(2), pc, final)
            if v is None: return None
            return {'<': v & 0xFF, '>': (v >> 8) & 0xFF, '^': (v >> 16) & 0xFF}[m.group(1)]
        parts = re.split(r'(?<=[^\s+\-])\s*([+\-])\s*', s)
        total = 0; sign = 1
        for t in parts:
            if t == '+': sign = 1; continue
            if t == '-': sign = -1; continue
            t = t.strip()
            if t.startswith('$'): v = int(t[1:].replace(':', ''), 16)
            elif t.startswith('%'): v = int(t[1:], 2)
            elif re.match(r'^\d+$', t): v = int(t)
            elif t == '*': v = pc
            else:
                k = self.scope(t)
                if k in self.labels: v = self.labels[k]
                elif final: raise ValueError('étiquette inconnue : ' + t)
                else: return None
            total += sign * v; sign = 1
        return total
    def scope(self, t):
        return (self.glob + t) if t.startswith('.') else t
    def assemble(self, text):
        for final in (False, True):
            self.out = []; self.pc = None; self.base = None; self.glob = ''; self.cur = None
            for ln, raw in enumerate(text.splitlines(), 1):
                try: self.line(raw, final)
                except Exception as e: raise SystemExit('ligne %d : %s\n  %s' % (ln, e, raw))
        return self.out
    def emit(self, b):
        self.cur[1].extend(b); self.pc += len(b)
    def line(self, raw, final):
        s = re.sub(r';.*$', '', raw).strip()
        if not s: return
        m = re.match(r'^([A-Za-z_.][\w.]*):\s*(.*)$', s)
        if m:
            name = m.group(1)
            if not name.startswith('.'): self.glob = name
            self.labels[self.scope(name)] = self.pc
            s = m.group(2).strip()
            if not s: return
        mc = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', s)
        if mc:
            self.labels[mc.group(1)] = self.num(mc.group(2), self.pc or 0, True); return
        mm = re.match(r'^(\w+)(?:\.([bwl]))?\s*(.*)$', s)
        mn, sz, arg = mm.group(1).lower(), mm.group(2), mm.group(3).strip()
        if mn == 'org':
            a = self.num(arg, 0, True); self.pc = a
            self.cur = (lorom_to_file(a), bytearray()); self.out.append(self.cur); return
        if mn == 'base':
            self.pc = self.num(arg, 0, True); return
        if mn in ('db', 'dw', 'dl'):
            n = {'db': 1, 'dw': 2, 'dl': 3}[mn]
            for item in re.findall(r'"[^"]*"|[^,]+', arg):
                item = item.strip()
                if item.startswith('"'): self.emit(item[1:-1].encode('latin-1')); continue
                v = self.num(item, self.pc, final) or 0
                self.emit(bytes((v >> (8 * i)) & 0xFF for i in range(n)))
            return
        if mn == 'fill':
            n, v = [x.strip() for x in arg.split(',')]
            self.emit(bytes([self.num(v, self.pc, True)]) * self.num(n, self.pc, True)); return
        self.instr(mn, sz, arg, final)
    def instr(self, mn, sz, arg, final):
        pc = self.pc
        if arg == '' :
            mode = 'acc' if (mn, 'acc') in OPC else 'imp'; val = None
        elif arg.lower() == 'a': mode = 'acc'; val = None
        elif arg.startswith('#'):
            mode = 'imm'; val = self.num(arg[1:], pc, final)
            if sz is None: sz = 'w' if (val is not None and val > 0xFF) else 'b'
        else:
            pats = [(r'^\((.+),s\),y$', 'sry'), (r'^\[(.+)\],y$', 'indly'), (r'^\[(.+)\]$', 'indl'),
                    (r'^\((.+),x\)$', 'indx'), (r'^\((.+)\),y$', 'indy'), (r'^\((.+)\)$', 'ind'),
                    (r'^(.+),s$', 'sr'), (r'^(.+),x$', 'X'), (r'^(.+),y$', 'Y'), (r'^(.+),(.+)$', 'blk'), (r'^(.+)$', 'N')]
            for p, k in pats:
                mt = re.match(p, arg, re.I)
                if mt: break
            if k == 'blk':
                mode = 'blk'; val = (self.num(mt.group(1), pc, final), self.num(mt.group(2), pc, final))
            else:
                val = self.num(mt.group(1), pc, final)
                if mn in ('jmp', 'jsr', 'jml') and k in ('ind', 'indx', 'indl'):
                    mode = {'ind': 'absind', 'indx': 'absindx', 'indl': 'absindl'}[k]
                elif (mn, 'rel') in OPC: mode = 'rel'
                elif (mn, 'rell') in OPC: mode = 'rell'
                elif k in ('N', 'X', 'Y'):
                    if sz == 'b': w = 1
                    elif sz == 'w': w = 2
                    elif sz == 'l': w = 3
                    elif mn in ('jsl', 'jml'): w = 3
                    elif mn in ('jmp', 'jsr'): w = 2
                    elif val is None: w = 2
                    elif val > 0xFFFF: w = 3
                    elif val > 0xFF: w = 2
                    else: w = 1
                    base = {1: 'dp', 2: 'abs', 3: 'long'}[w]
                    mode = base + {'N': '', 'X': 'x', 'Y': 'y'}[k]
                    if (mn, mode) not in OPC and w == 1:
                        mode = 'abs' + {'N': '', 'X': 'x', 'Y': 'y'}[k]
                else: mode = k
        if (mn, mode) not in OPC: raise ValueError('mode non supporté : %s %s' % (mn, mode))
        code = OPC[(mn, mode)]
        if mode == 'imm': n = 2 if sz == 'w' else 1
        else: n = SIZE[mode]
        b = bytearray([code])
        v = 0 if val is None else val
        if mode == 'rel':
            d = v - (pc + 2)
            if final and not -128 <= d <= 127: raise ValueError('branche trop loin (%d)' % d)
            b.append(d & 0xFF)
        elif mode == 'rell':
            b += ((v - (pc + 3)) & 0xFFFF).to_bytes(2, 'little')
        elif mode == 'blk':
            b += bytes([v[1] & 0xFF if final else 0, v[0] & 0xFF if final else 0]) if isinstance(v, tuple) else b'\0\0'
        else:
            b += (v & ((1 << (8 * n)) - 1)).to_bytes(n, 'little') if n else b''
        self.emit(b)

def main():
    src, rin, rout = sys.argv[1:4]
    rom = bytearray(open(rin, 'rb').read())
    out = Asm().assemble(open(src, encoding='utf-8').read())
    for off, data in out:
        rom[off:off + len(data)] = data
        print('  écrit %5d octets en 0x%06X' % (len(data), off))
    open(rout, 'wb').write(rom)

if __name__ == '__main__':
    main()
