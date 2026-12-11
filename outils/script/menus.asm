; =====================================================================
;  CT4-FR : textes des menus relogés
;  $04:EBB7 lit l'octet suivant d'un texte de menu : PHP / SEP #$30 / LDY $06 / INC $06 / LDA ($04),Y / PLP / RTS
;  (banque $01). Les textes français sont en banque $3D, aux adresses $8000-$BFFF (outils\script\menus.py) ;
;  les textes japonais d'origine sont tous à partir de $01:C05D. Pointeur < $C000 -> banque $3D, sinon $01.
; =====================================================================
org $04EBB7
        jml menu_octet

org $30F080
menu_octet:
        php
        sep #$30
        ldy $06
        inc $06
        lda $05
        cmp #$C0
        bcs .origine
        rep #$10                ; X/Y 16 bits (octet haut de Y = 0)
        phx
        rep #$20
        tya
        clc
        adc $04
        tax
        sep #$20
        lda.l $3D0000,x
        plx
        plp
        jml $04EBC1             ; RTS d'origine (après PLP) : pile intacte
.origine:
        lda ($04),y
        plp
        jml $04EBC1
