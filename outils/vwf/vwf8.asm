; =====================================================================
;  CT4-FR : VWF 8x8 simple pour les dialogues (Hiei- & Claude, 11/12/2026)
;  Principe (comme la VWF de DBZ) : on remplace le constructeur de lignes du
;  moteur de texte ($03:8B31). Les caractères du lot ($1116, $15 caractères)
;  sont dessinés au pixel dans des tuiles en RAM ; on écrit soi-même le paquet
;  de tilemap (rangée du bas de la ligne, colonnes touchées) et les tuiles
;  modifiées partent par DMA dans le NMI juste avant le paquet.
;  Les menus restent en police fixe (police de base, avec accents).
;  Code en $30:8000, données en $31:8000 (tables générées par build_vwf.py).
; =====================================================================

; ---------- variables (banque $7F, accès avec DB=$7F) ----------
V_LASTD = $8000   ; début de ligne ($0D du jeu) de la ligne en cours
V_PIX   = $8002   ; pixel atteint dans la ligne
V_FIRST = $8004   ; index (dans l'anneau) de la colonne 0 de la ligne
V_NEXT  = $8006   ; prochain index libre de l'anneau
V_PREP  = $8008   ; nombre de colonnes préparées dans la ligne
V_MODE  = $800A   ; 0 dialogue (fond transparent), 1 menu (fond couleur 1), mis à jour par le NMI
V_PCNT  = $800C   ; nombre de tuiles à envoyer
V_POOLN = $800E   ; taille de l'anneau de la ligne
V_POOLB = $8010   ; 0 = anneau hors match ($100-$17F), 1 = anneau du match
V_CH    = $8012
V_I     = $8014
V_CMIN  = $8016
V_CMAX  = $8018
V_W     = $801A
V_C     = $801C
V_INIT  = $801E
V_SH    = $8020
V_X1    = $8022
V_X2    = $8024
V_G     = $8026
V_R     = $8028
V_K     = $802A
PEND    = $8100   ; 64 x (tuile, décalage dans TB)
TB      = $9000   ; tuiles en RAM : 128 x 16 octets

L_MODE  = $7F800A
L_PCNT  = $7F800C
L_INIT  = $7F801E
L_PEND  = $7F8100

MAGIC   = $A85E          ; 16 bits : la RAM de départ peut être aléatoire (émulateurs, console)
SPACEW  = 4

; ---------- points d'entrée dans le code d'origine ----------
org $038B4F             ; après « $02A0 = 1 » du constructeur de lignes
        jml vwf_batch
org $008141             ; NMI : envoi du paquet $0100
        jml vwf_nmi
; =====================================================================
org $308000
vwf_batch:              ; entrée : M=8, $15 empilé par le jeu, D=$1100
        sep #$30
        pla
        phb
        lda #$7F
        pha
        plb
        rep #$30
        lda V_INIT
        cmp.w #MAGIC
        beq .ok
        lda.w #MAGIC
        sta V_INIT
        lda.w #$FFFF
        sta V_LASTD
        stz V_NEXT
        stz V_PCNT
        stz V_MODE
.ok:
        lda $0D                 ; nouvelle ligne ?
        cmp V_LASTD
        bne .nl
        lda $14
        and.w #$00FF
        bne .same
.nl:
        lda $0D
        sta V_LASTD
        stz V_PIX
        stz V_PREP
        lda.l $7E102C
        and.w #$00FF
        beq .pa
        lda.w #1
        sta V_POOLB
        lda.w #POOLBN
        sta V_POOLN
        bra .pd
.pa:
        stz V_POOLB
        lda.w #POOLAN
        sta V_POOLN
.pd:
        lda V_NEXT
        cmp V_POOLN
        bcc .pf
        lda.w #0
.pf:
        sta V_FIRST
.same:
        lda V_PIX
        lsr
        lsr
        lsr
        sta V_CMIN
        stz V_I
.loop:
        lda $15
        and.w #$00FF
        cmp V_I
        beq .done
        bcc .done
        ldx V_I
        lda $16,x
        and.w #$00FF
        sta V_CH
        beq .space
        jsr vb_draw
        bra .next
.space:
        lda V_PIX
        clc
        adc.w #SPACEW
        sta V_PIX
.next:
        inc V_I
        bra .loop
.done:
; paquet : une rangée, colonnes CMIN..CMAX
        stz V_PCNT
        lda V_PIX
        beq .empty
        dec
        lsr
        lsr
        lsr
        cmp.w #32
        bcc .c1
        lda.w #31
.c1:
        sta V_CMAX
        jsr vb_prep             ; espaces seules ou en fin : colonnes à effacer aussi
        lda V_CMAX
        cmp V_CMIN
        bcc .empty
        sec
        sbc V_CMIN
        inc
        sep #$20
        sta.l $7E0100           ; N
        rep #$20
        lda V_LASTD
        clc
        adc V_CMIN
        sta.l $7E0101           ; adresse VRAM (mot)
        ldy.w #$0003
        lda V_CMIN
        sta V_C
.pk:
        lda V_C
        jsr vb_pidx             ; A = index anneau
        jsr vb_tile             ; A = n° de tuile, X = décalage TB
        pha
        phx
        ora.w #$2000
        tyx
        sta.l $7E0100,x
        iny
        iny
        lda V_PCNT              ; tuile à envoyer
        asl
        asl
        tax
        pla
        sta PEND+2,x
        pla
        sta PEND,x
        inc V_PCNT
        inc V_C
        lda V_C
        cmp V_CMAX
        beq .pk
        bcc .pk
        tyx
        sep #$20
        lda #$00
        sta.l $7E0100,x
        bra .send
.empty:
        sep #$20
        lda #$00
        sta.l $7E0100
.send:
        rep #$20
        lda V_PREP              ; prochain index libre
        jsr vb_pidx
        sta V_NEXT
        sep #$20
        lda.l $7E02A0
        ora #$80
        sta.l $7E02A0
        plb
        sep #$30
        jml $038BA3

; A = colonne -> A = index dans l'anneau
vb_pidx:
        clc
        adc V_FIRST
        cmp V_POOLN
        bcc .r
        sec
        sbc V_POOLN
.r:
        rts

; A = index anneau -> A = n° de tuile, X = décalage dans TB
vb_tile:
        pha
        asl
        asl
        asl
        asl
        tax
        lda V_POOLB
        bne .b
        pla
        phx
        asl
        tax
        lda.l POOLA,x
        plx
        rts
.b:
        pla
        phx
        asl
        tax
        lda.l POOLB,x
        plx
        rts

; prépare (efface) les colonnes jusqu'à A incluse
vb_prep:
        cmp.w #32
        bcs .r
        sta V_K
.l:
        lda V_PREP
        cmp V_K
        beq .go
        bcs .r
.go:
        jsr vb_pidx
        asl
        asl
        asl
        asl
        tax
        ldy.w #8
        lda V_MODE
        beq .z
        lda.w #$00FF            ; menu : plan 0 plein (fond couleur 1)
        bra .f
.z:
        lda.w #$0000
.f:
        sta TB,x
        inx
        inx
        dey
        bne .f
        inc V_PREP
        bra .l
.r:
        rts

; dessine le caractère V_CH à V_PIX
vb_draw:
        ldx V_CH
        lda.l WID8,x
        and.w #$00FF
        sta V_W
        lda V_PIX
        lsr
        lsr
        lsr
        cmp.w #31
        bcc .in
        jmp .adv
.in:
        sta V_C
        inc
        jsr vb_prep             ; colonnes C et C+1
        lda V_C
        jsr vb_pidx
        asl
        asl
        asl
        asl
        sta V_X1
        lda V_C
        inc
        jsr vb_pidx
        asl
        asl
        asl
        asl
        sta V_X2
        lda V_PIX
        and.w #$0007
        sta V_SH
        lda V_CH
        asl
        asl
        asl
        sta V_G
        stz V_R
.row:
        ldx V_G
        lda.l INK8,x
        and.w #$00FF
        xba                     ; octet en haut
        ldx V_SH
        beq .ns
.sh:
        lsr
        dex
        bne .sh
.ns:
        pha
        lda V_R
        asl
        clc
        adc V_X2
        tax
        pla
        sep #$20
        pha
        ora TB,x                ; octet bas -> colonne suivante (plan 0)
        sta TB,x
        pla
        ora TB+1,x              ; plan 1
        sta TB+1,x
        xba
        pha
        rep #$20
        lda V_R
        asl
        clc
        adc V_X1
        tax
        sep #$20
        pla
        pha
        ora TB,x
        sta TB,x
        pla
        ora TB+1,x
        sta TB+1,x
        rep #$20
        inc V_G
        inc V_R
        lda V_R
        cmp.w #8
        beq .adv
        jmp .row
.adv:
        lda V_PIX
        clc
        adc V_W
        sta V_PIX
        rts

; =====================================================================
;  NMI : remplace le début de $00:8141 (DB = $00)
; =====================================================================
vwf_nmi:
        rep #$20
        lda.l L_INIT
        cmp.w #MAGIC
        sep #$30
        bne .orig
; mode (tuile $FF, plan 0, ligne 0) : $FF = menu
        lda #$80
        sta $2115
        rep #$20
        lda.w #$77F8
        sta $2116
        sep #$20
        lda $2139
        cmp #$FF
        beq .menu
        lda #$00
        bra .m2
.menu:
        lda #$01
.m2:
        sta.l L_MODE
; tuiles à envoyer
        rep #$30
        lda.l L_PCNT
        beq .orig
        cmp.w #33               ; sécurité : jamais plus de 32 tuiles par image
        bcs .clr
        tay
        ldx.w #$0000
        sep #$20
        lda #$01
        sta $4350
        lda #$18
        sta $4351
        lda #$7F
        sta $4354
        rep #$20
.t:
        lda.l L_PEND,x          ; tuile -> VRAM $7000 + tuile*8
        asl
        asl
        asl
        clc
        adc.w #$7000
        sta $2116
        lda.l L_PEND+2,x
        clc
        adc.w #TB
        sta $4352
        lda.w #16
        sta $4355
        sep #$20
        lda #$20
        sta $420B
        rep #$20
        inx
        inx
        inx
        inx
        dey
        bne .t
.clr:
        lda.w #0
        sta.l L_PCNT
.orig:
        sep #$30
        lda $02A0
        bmi .go
        jml $008148
.go:
        jml $008149
