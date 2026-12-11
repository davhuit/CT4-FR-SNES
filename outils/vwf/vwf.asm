; =====================================================================
;  CT4-FR : moteur VWF (police à largeur variable) pour Captain Tsubasa IV
;  Hiei- & Claude
;  - $00:8459 (gestionnaire de tâches, appelé par JSL $00FF03) : conversion
;    du paquet de tuiles $0100 en VWF (programme principal)
;  - $00:8141 (NMI, envoi du paquet $0100) : envoi des tuiles VWF + paquets
;  - $00:88A2 (code -> tuiles) : tuile du haut toujours vide
;  Code en $30:8000, police en $31:8000 (ROM étendue à 2 Mo)
; =====================================================================

; ---------- variables (banque $7F, accès avec DB=$7F) ----------
STATE   = $8000   ; 0 libre, 1 conversion en cours, 2 prêt à envoyer
DEFER   = $8001
MODE    = $8002   ; 0 dialogue (fond transparent), 1 menu (fond couleur 1)
INVAL   = $8003   ; 1 = police rechargée, tout libérer
LASTEND = $8004   ; position (cellule) qui suit la dernière suite écrite
LASTPX  = $8006   ; pixel atteint à la fin de cette suite
FREECNT = $8008
ROVER   = $800A
JOBCNT  = $800C
STGPTR  = $800E
GCREQ   = $8010   ; 1 demande de relecture tilemap, 2 faite
INIT    = $8011
DCNT    = $8070
TEXTF   = $8013   ; 1 = un moteur de texte a écrit dans le paquet en cours
NPK     = $8016
PX      = $8020
ROWBASE = $8022
RS      = $8024
HP      = $8028
FIRSTCOL= $802A
FFC     = $802C
ATTR    = $802E
PKX     = $8030
PKN     = $8032
PKA     = $8034
IDX     = $8036
CODE    = $8038
SH      = $803A
GX      = $803C
COL     = $8040
UPP     = $8042
CEND    = $8044
LASTI   = $8046
TT      = $8048
T2      = $804A
T3      = $804C
T4      = $804E
T5      = $8050
T6      = $8052
T7      = $8054
T8      = $8056
T9      = $8058
T6A     = $8090
LASTCP  = $80A4   ; position de la dernière colonne dessinée par la suite précédente (B2/B3)
RR      = $805A
PLANE   = $805C
ROWI    = $805E
PW      = $8060
PKA2    = $8062
CNT     = $8064
COLI    = $8066
HP1     = $8068
JIDX    = $806A
TMPN    = $806C   ; (long, utilisé en NMI)
COLLO   = $8100   ; 32 mots : slot de la tuile du bas par colonne
COLUP   = $8140   ; 32 mots : slot de la tuile du haut par colonne
POSMAP  = $8200   ; 1024 mots : position -> slot
OWNER   = $FA00   ; 288 mots : slot -> position
DIRTY   = $E000   ; 512 octets
DLIST   = $E400   ; slots à envoyer (mots)
PKTS    = $8F00   ; décalages des paquets
PKSTG   = $8F80   ; copie de chaque paquet dans STAGE
KIND    = $E200   ; 1 = tuile du haut
JFLAG   = $8072   ; 0 = DMA, 1 = écriture si case vide ou VWF, 2 = blanc sauf si case VWF
PREVOFF = $807A
BREAK   = $8078
SLOTBUF = $E800   ; 288 x 16 octets : contenu logique des tuiles
JOBS    = $A000   ; tâches DMA (src, vram, taille, -)
STAGE   = $B000   ; données à envoyer
CELLREF = $D000   ; 1024 mots : cellule -> entrée de paquet (+1)
GCBUF   = $D800   ; copie de la tilemap BG3 (relecture)

L_STATE = $7F8000
L_DEFER = $7F8001
L_MODE  = $7F8002
L_INVAL = $7F8003
L_JOBCNT= $7F800C
L_GCREQ = $7F8010
L_INIT  = $7F8011
L_TEXTF = $7F8013
L_CNT   = $7F8074
L_VA    = $7F8076
L_BREAK = $7F8078
L_RPOS0 = $7F8096
L_RPOS1 = $7F8097
L_RFLAG = $7F8092   ; 1 = rafraîchir les tuiles VWF (police rechargée)
L_RSTATE= $7F8093   ; 2 = lot de rafraîchissement prêt
L_RCNT  = $7F8094   ; nombre de tâches du lot (mot)
L_G0    = $7F8098   ; première tâche « dessin de tuile »
L_JPOS  = $7F809A   ; progression dans la liste (reprise à l'image suivante)
L_RJPOS = $7F809C
L_V     = $7F809E
L_LINE  = $7F80A0
G0      = $8098
JPOS    = $809A
RJPOS   = $809C
L_JOBS2 = $7FC800
L_RCNT  = $7F8094
RFLAG   = $8092
RSTATE  = $8093
RCNT    = $8094
RPOS    = $8096
JOBS2   = $C800
STAGE2  = $CA00
L_JT    = $7F807C
L_CUR   = $7F807E
L_TMPN  = $7F806C
L_JOBS  = $7FA000

MAGIC   = $5E      ; à changer quand la disposition mémoire change
OFFY    = 4       ; décalage vertical du glyphe 8x12 dans la cellule 8x16
SPACEW  = 4       ; largeur d'une espace

; ---------- points d'entrée dans le code d'origine ----------
org $008141
        jml vwf_nmi
org $008459
        jml vwf_main
org $0081B8
        jsl vwf_dmahook
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
org $0088A2
        jml vwf_code2tile

; =====================================================================
org $308000
vwf_code2tile:          ; remplace $00:88A2 : A = code -> A = tuile du bas, Y = 0 (haut vide)
        php
        sep #$20
        pha
        lda #$01
        sta.l L_TEXTF
        pla
        sep #$10
        ldy #$00
        plp
        rtl

vwf_dmahook:            ; file DMA (NMI, M=8, X=8, DB=0) : adresse VRAM de destination
        lda.w $0089,x
        sta $2116
        lda.w $008A,x
        sta $2117
        cmp #$70
        bcc .r
        cmp #$7C
        bcs .r
        lda #$01
        sta.l L_RFLAG
        lda #$00
        sta.l L_RPOS0
        sta.l L_RPOS1
.r:
        rtl

vwf_main:
        php
        rep #$30
        pha
        phx
        phy
        phb
        phd
        sep #$20
        lda #$7F
        pha
        plb
        rep #$20
        lda.w #$0000
        tcd
        sep #$20
        lda INIT
        cmp #MAGIC
        beq .inited
        jsr vwf_init
.inited:
        sep #$20
        lda.l $7E02A0           ; B5 : paquet « octets hauts seulement » (surlignage de menu)
        and #$C0
        cmp #$C0
        bne .nofix
        rep #$30
        jsr fixhi
        sep #$20
.nofix:
        php
        sei
        lda.l $7E02A0
        bpl .none
        and #$42
        bne .none
        lda STATE
        bne .none
        lda TEXTF
        beq .none
        lda #$01
        sta STATE
        plp
        jsr convert
        sep #$20
        lda.l $7E02A0
        bpl .stale
        lda #$02
        sta STATE
        bra .out
.stale:
        stz STATE
        bra .out
.none:
        plp
        jsr refresh
.out:
        rep #$30
        pld
        plb
        ply
        plx
        pla
        plp
        php
        rep #$10
        phx
        jml $00845D

; ---------------------------------------------------------------------
refresh:                ; prépare un lot de 48 tuiles VWF à renvoyer (M=8 à l'entrée)
        php
        sep #$20
        lda RFLAG
        bne .go
        plp
        rts
.go:
        lda RSTATE
        bne .rr
        lda STATE
        beq .go2
.rr:
        jmp .r
.go2:
        rep #$30
        stz RCNT
        lda.w #STAGE2
        sta T7
        ldx RPOS
.l:
        cpx.w #NSLOTS
        bcc .l1
        jmp .fin
.l1:
        lda RCNT
        cmp.w #48
        bcc .l2
        jmp .ready
.l2:
        txa
        asl
        tay
        lda OWNER,y
        cmp.w #$FFFF
        beq .next
        phx
        stx T8
        lda RCNT
        asl
        asl
        asl
        tay
        lda T7
        sta JOBS2,y
        ldx T8
        txa
        asl
        tax
        lda.l SLOTTILE,x
        asl
        asl
        asl
        clc
        adc.w #$7000
        sta JOBS2+2,y
        lda.w #16
        sta JOBS2+4,y
        inc RCNT
        lda T8
        asl
        asl
        asl
        asl
        tax
        ldy T7
        lda.w #8
        sta CNT
.cv:
        lda SLOTBUF,x
        sta T9
        sep #$20
        lda MODE
        rep #$20
        and.w #$00FF
        beq .dl
        lda T9                  ; mode menu : plan 0 plein (fond = couleur 1), plan 1 = corps de la lettre (couleur 3) ;
        ora.w #$00FF            ; l'ombre (couleur 1 du glyphe) devient du fond au lieu d'être transparente
        bra .st
.dl:
        lda T9
.st:
        sta.w $0000,y
        iny
        iny
        inx
        inx
        dec CNT
        bne .cv
        sty T7
        plx
.next:
        inx
        jmp .l
.fin:
        sep #$20
        stz RFLAG
        rep #$20
.ready:
        stx RPOS
        lda RCNT
        beq .r
        stz RJPOS
        sep #$20
        lda #$02
        sta RSTATE
.r:
        plp
        rts

; ---------------------------------------------------------------------
vwf_init:
        php
        rep #$30
        jsr reset_alloc
        ldx.w #$0000
        lda.w #$0000
.c:     sta CELLREF,x
        inx
        inx
        cpx.w #$0800
        bne .c
        ldx.w #$0000
.d:     sta DIRTY,x
        sta KIND,x
        inx
        inx
        cpx.w #$0200
        bne .d
        sep #$20
        stz STATE
        stz DEFER
        stz INVAL
        stz GCREQ
        stz RFLAG
        stz RSTATE
        lda #MAGIC
        sta INIT
        plp
        rts

reset_alloc:            ; A,X,Y 16 bits
        ldx.w #$0000
        lda.w #$FFFF
.a:     sta POSMAP,x
        inx
        inx
        cpx.w #$0800
        bne .a
        ldx.w #$0000
.b:     sta OWNER,x
        inx
        inx
        cpx.w #NSLOTSX2
        bne .b
        lda.w #NSLOTS
        sta FREECNT
        stz ROVER
        lda.w #$FFFF
        sta LASTEND
        rts

; =====================================================================
;  Conversion du paquet $0100
; =====================================================================
convert:
        php
        sep #$20
        lda INVAL
        beq .noinv
        stz INVAL
        rep #$30
        jsr reset_alloc
.noinv:
        rep #$30
        lda FREECNT
        cmp.w #128             ; écran de saisie du nom : ~170 tuiles d un coup -> relecture plus tôt
        bcs .nogc
        jsr gc
.nogc:
        rep #$30
        lda BREAK
        and.w #$00FF
        beq .nobrk
        sep #$20
        stz BREAK
        rep #$20
        lda.w #$FFFF
        sta LASTEND
.nobrk:
        stz JOBCNT
        stz DCNT
        stz NPK
        lda.w #$FFFF
        sta PREVOFF
        lda.w #STAGE
        sta STGPTR
; ---- passe 1 : recopie des paquets d'origine + table des cellules
        ldx.w #$0000
.p1:
        lda.l $7E0100,x
        and.w #$00FF
        bne .p1go
        jmp .p1end
.p1go:
        sta PKN
        stx T2
        lda.l $7E0101,x
        sta PKA
        ldy NPK
        txa
        sta PKTS,y
        iny
        iny
        sty NPK
        lda PKA
        sta PKA2
        lda PKN
        asl
        sta TT
        jsr kindof
        lda STGPTR
        sta PKSTG-2,y
        jsr newjob
        lda T2
        clc
        adc.w #3
        tax
        ldy STGPTR
        lda PKN
        sta T3
.cp:
        lda.l $7E0100,x
        sta.w $0000,y
        inx
        inx
        iny
        iny
        dec T3
        bne .cp
        sty STGPTR
        lda PKA
        cmp.w #$7C00
        bcc .nomap
        sec
        sbc.w #$7C00
        asl
        tay
        lda T2
        clc
        adc.w #4
        sta TT
        lda PKN
        sta T3
.cr:
        cpy.w #$0800
        bcs .nomap
        lda TT
        sta CELLREF,y
        clc
        adc.w #2
        sta TT
        iny
        iny
        dec T3
        bne .cr
.nomap:
        lda T2
        sta PREVOFF
        lda PKN
        asl
        clc
        adc.w #3
        adc T2
        tax
        jmp .p1
.p1end:
; ---- passe 2 : suites de texte -> VWF
        stz JIDX
.p2:
        lda JIDX
        cmp NPK
        bcc .p2go
        jmp .p2end
.p2go:
        tay
        lda PKTS,y
        sta PKX
        tax
        lda.l $7E0100,x
        and.w #$00FF
        sta PKN
        lda.l $7E0101,x
        sta PKA
        cmp.w #$7C00
        bcs .inmap
        jmp .p2next
.inmap:
        stz IDX
.scan:
        lda IDX
        cmp PKN
        bcc .sc1
        jmp .p2next
.sc1:
        jsr getentry
        jsr istext
        bcs .runstart
        jsr getentry
        and.w #$E3FF
        cmp.w #$20FF
        bne .skipc
        lda PKA
        sec
        sbc.w #$7C00
        clc
        adc IDX
        and.w #$03FF
        cmp LASTEND
        bne .skipc
        inc
        sta LASTEND
        lda LASTPX
        clc
        adc.w #SPACEW
        sta LASTPX
.skipc:
        inc IDX
        bra .scan
.runstart:
        jsr dorun
        bra .scan
.p2next:
        inc JIDX
        inc JIDX
        jmp .p2
.p2end:
; ---- passe 3 : envoi des tuiles modifiées (envoyées en premier par le NMI)
        lda JOBCNT
        sta G0
        stz JPOS
        ldy.w #$0000
.d3:
        cpy DCNT
        bcc .d3go
        jmp .d3end
.d3go:
        phy
        lda DLIST,y
        sta T8
        tax
        sep #$20
        stz DIRTY,x
        rep #$20
        lda T8
        asl
        tax
        lda.l SLOTTILE,x
        asl
        asl
        asl
        clc
        adc.w #$7000
        sta PKA2
        lda.w #16
        sta TT
        stz JFLAG
        jsr newjob
        lda PKA2                ; adresse VRAM (mots) -> décalage dans la copie RAM de la police
        sec
        sbc.w #$7000
        asl
        sta T7
        lda T8
        asl
        asl
        asl
        asl
        tax
        ldy STGPTR
        lda.w #8
        sta CNT
.cv:
        lda SLOTBUF,x
        sta T9
        sep #$20
        lda MODE
        rep #$20
        and.w #$00FF
        beq .dlg
        lda T9                  ; mode menu : plan 0 plein (fond = couleur 1), plan 1 = corps de la lettre (couleur 3) ;
        ora.w #$00FF            ; l'ombre (couleur 1 du glyphe) devient du fond au lieu d'être transparente
        bra .st
.dlg:
        lda T9
        phx
        ldx T7
        cpx.w #$1800
        bcs .nocp
        sta.l $7E6000,x
.nocp:
        inx
        inx
        stx T7
        plx
.st:
        sta.w $0000,y
        iny
        iny
        inx
        inx
        dec CNT
        bne .cv
        sty STGPTR
        ply
        iny
        iny
        jmp .d3
.d3end:
; ---- passe 4 : nettoyage de la table des cellules
        stz JIDX
.p4:
        lda JIDX
        cmp NPK
        bcs .p4end
        tay
        lda PKTS,y
        tax
        lda.l $7E0100,x
        and.w #$00FF
        sta T3
        lda.l $7E0101,x
        cmp.w #$7C00
        bcc .p4n
        sec
        sbc.w #$7C00
        asl
        tax
.p4c:
        cpx.w #$0800
        bcs .p4n
        stz CELLREF,x
        inx
        inx
        dec T3
        bne .p4c
.p4n:
        inc JIDX
        inc JIDX
        bra .p4
.p4end:
        plp
        rts

; ---------------------------------------------------------------------
kindof:                 ; JFLAG = 2 si le paquet (T2) n'est que du blanc et suit une ligne de texte juste au-dessus
        phx
        phy
        stz JFLAG
        lda PREVOFF
        bmi .r
        tax
        lda.l $7E0101,x
        clc
        adc.w #32
        cmp PKA
        bne .r
        lda.l $7E0100,x         ; le paquet précédent contient-il du texte ?
        and.w #$00FF
        sta T6
        txa
        clc
        adc.w #3
        tax
.pt:
        lda.l $7E0100,x
        jsr istext
        bcs .hastext
        inx
        inx
        dec T6
        bne .pt
        bra .r
.hastext:
        ldx T2                  ; le paquet courant n'est-il que du blanc ?
        lda PKN
        sta T6
        txa
        clc
        adc.w #3
        tax
.ct:
        lda.l $7E0100,x
        and.w #$00FF
        cmp.w #$00FF
        bne .r
        inx
        inx
        dec T6
        bne .ct
        lda.w #2
        sta JFLAG
.r:
        ply
        plx
        rts

protect:                ; case IDX non texte : garder une tuile du haut VWF au lieu d'un blanc
        jsr getentry
        sta TT
        and.w #$E3FF
        cmp.w #$20FF
        bne .r
        lda PKA
        sec
        sbc.w #$7C00
        clc
        adc IDX
        and.w #$03FF
        sta T9
        clc
        adc.w #32
        and.w #$03FF
        asl
        tax
        lda CELLREF,x
        bne .r
        lda T9
        jsr lookup
        bmi .r
        sta T8
        tax
        lda KIND,x
        and.w #$00FF
        beq .r
        lda TT
        xba
        and.w #$00FC
        sta ATTR
        lda T8
        jsr slotentry
        pha
        lda JIDX
        tax
        lda PKSTG,x
        clc
        adc IDX
        adc IDX
        tax
        pla
        sta.w $0000,x
.r:
        rts

newjob:                 ; source = STGPTR, vram = PKA2, taille = TT
        lda JOBCNT
        cmp.w #300
        bcs .full
        asl
        asl
        asl
        tay
        lda STGPTR
        sta JOBS,y
        lda PKA2
        sta JOBS+2,y
        lda TT
        sta JOBS+4,y
        lda JFLAG
        sta JOBS+6,y
        inc JOBCNT
.full:
        rts

getentry:               ; A = entrée IDX du paquet courant
        lda IDX
        asl
        clc
        adc PKX
        tax
        lda.l $7E0103,x
        rts

istext:                 ; C=1 si l'entrée A est un code de texte
        pha
        and.w #$E300
        cmp.w #$2000
        bne .no
        pla
        pha
        and.w #$00FF
        beq .no
        cmp.w #$00A0
        bcs .no
        pla
        sec
        rts
.no:
        pla
        clc
        rts

cellcol8:
        lda PKA
        clc
        adc IDX
        and.w #$001F
        asl
        asl
        asl
        rts

; ---------------------------------------------------------------------
;  Une suite de texte commençant à IDX
; ---------------------------------------------------------------------
dorun:
        lda PKA
        sec
        sbc.w #$7C00
        clc
        adc IDX
        and.w #$03FF
        sta RS
        and.w #$03E0
        sta ROWBASE
        jsr getentry
        xba
        and.w #$00FC
        sta ATTR
        lda RS
        sec
        sbc.w #32
        and.w #$03FF
        asl
        tax
        lda CELLREF,x
        sta UPP
        lda RS
        cmp LASTEND
        bne .fresh
        lda LASTPX
        sta PX
        and.w #$0007
        beq .fresh2
        lda PX
        lsr
        lsr
        lsr
        sta HP
        sta FIRSTCOL
        clc                     ; B2/B3 : ne reprendre la colonne que si la suite précédente l'a dessinée
        adc ROWBASE             ; (sinon ancienne tuile d'un autre texte au même endroit -> lettres abîmées)
        cmp LASTCP              ; colonne <= dernière colonne préparée -> déjà dessinée, on la reprend
        beq .cont
        bcc .cont
        dec HP
        bra .go
.cont:
        jsr loadcol
        bra .go
.fresh2:
        lda PX
        lsr
        lsr
        lsr
        sta FIRSTCOL
        dec
        sta HP
        bra .go
.fresh:
        lda RS
        and.w #$001F
        sta FIRSTCOL
        asl
        asl
        asl
        sta PX
        lda FIRSTCOL
        dec
        sta HP
.go:
        stz FFC
        lda IDX
        sta LASTI
.cell:
        lda IDX
        cmp PKN
        bcs .endrun
        jsr getentry
        sta TT
        and.w #$E3FF
        cmp.w #$20FF
        bne .notff
        inc FFC
        inc IDX
        bra .cell
.notff:
        lda TT
        jsr istext
        bcc .endrun
        lda FFC
        beq .nosp
        cmp.w #1
        beq .onesp
        jsr cellcol8            ; 2 blancs ou plus : si la case visée est au-delà de la colonne suivante,
        lsr                     ; on termine la suite ici (sinon toutes les colonnes vides entre les deux
        lsr                     ; seraient préparées -> tuiles gaspillées, ex. grille de la saisie du nom)
        lsr
        dec
        cmp HP
        beq .near
        bcc .near
        jmp .brk
.near:
        lda PX
        clc
        adc.w #SPACEW
        sta PX
        jsr cellcol8
        cmp PX
        bcc .sp0
        sta PX
        bra .sp0
.onesp:
        lda PX
        clc
        adc.w #SPACEW
        sta PX
.sp0:
        stz FFC
.nosp:
        lda IDX
        sta LASTI
        lda TT
        and.w #$00FF
        sta CODE
        jsr drawglyph
        inc IDX
        bra .cell
.endrun:
        lda LASTI
        inc
        sta IDX
        jsr emitrun
        lda PKA
        sec
        sbc.w #$7C00
        clc
        adc IDX
        and.w #$03FF
        sta LASTEND
        lda PX
        sta LASTPX
        lda HP
        clc
        adc ROWBASE
        sta LASTCP
        rts
.brk:
        lda LASTI
        inc
        sta IDX
        jsr emitrun
        lda.w #$FFFF            ; pas de continuité : la suite suivante repart sur la grille
        sta LASTEND
        lda HP
        clc
        adc ROWBASE
        sta LASTCP
        rts

; ---------------------------------------------------------------------
fixhi:                  ; B5 : le jeu réécrit seulement les octets hauts (attributs) d'une ligne de menu ($02A0 bit 6) ;
                        ; pour les cases VWF dont la tuile est >= $100, remettre le bit 8 du numéro de tuile (A/X/Y 16 bits)
        ldx.w #$0000
.pk:
        lda.l $7E0100,x
        and.w #$00FF
        beq .done
        sta T8
        lda.l $7E0101,x
        sec
        sbc.w #$7C00
        sta T9
        txa
        clc
        adc T8
        adc T8
        adc.w #3
        sta T6
        inx
        inx
        inx
        inx
.w:
        lda T9
        cmp.w #$0400
        bcs .nx
        stx T7
        jsr lookup
        ldx T7
        cmp.w #$8000
        bcs .nx
        asl
        phx
        tax
        lda.l SLOTTILE,x
        plx
        xba
        and.w #$0003
        beq .nx
        sep #$20
        ora.l $7E0100,x
        sta.l $7E0100,x
        rep #$20
.nx:
        inx
        inx
        inc T9
        dec T8
        bne .w
        ldx T6
        cpx.w #$0100
        bcc .pk
.done:
        rts

; ---------------------------------------------------------------------
drawglyph:
        lda PX
        lsr
        lsr
        lsr
        sta COL
        cmp.w #31
        bcc .ok
        jmp .adv
.ok:
        lda PX
        and.w #$0007
        sta SH
        lda COL
        jsr ensurecol
        lda SH
        beq .one
        lda COL
        inc
        jsr ensurecol
.one:
        lda CODE
        asl
        asl
        asl
        sta TT
        asl
        clc
        adc TT
        sta GX
        jsr drawrows
        ldx CODE
        lda.l WIDE,x
        and.w #$00FF
        beq .adv
        lda COL
        inc
        cmp.w #31
        bcs .adv
        sta COL
        inc
        jsr ensurecol
        lda GX
        clc
        adc.w #$1800
        sta GX
        jsr drawrows
        dec COL
.adv:
        ldx CODE
        lda.l WIDTHS,x
        and.w #$00FF
        clc
        adc PX
        sta PX
        rts
drawrows:
        stz ROWI
.row:
        lda ROWI
        cmp.w #12
        bcs .rdone
        asl
        clc
        adc GX
        tax
        lda.l FONT,x
        sta PW
        stz PLANE
        and.w #$00FF
        jsr putbyte
        lda.w #1
        sta PLANE
        lda PW
        xba
        and.w #$00FF
        jsr putbyte
        inc ROWI
        bra .row
.rdone:
        rts

putbyte:                ; A = octet du plan PLANE, ligne ROWI
        bne .go
        rts
.go:
        xba
        ldy SH
        beq .ns
.sh:
        lsr
        dey
        bne .sh
.ns:
        sta T2
        lda ROWI
        clc
        adc.w #OFFY
        cmp.w #8
        bcs .lower
        sta RR
        lda T2
        xba
        and.w #$00FF
        beq .ur
        ldy COL
        jsr upslot
        bcs .ur
        jsr orbyte
.ur:
        lda T2
        and.w #$00FF
        beq .ret
        ldy COL
        iny
        jsr upslot
        bcs .ret
        jsr orbyte
        rts
.lower:
        sec
        sbc.w #8
        sta RR
        lda T2
        xba
        and.w #$00FF
        beq .lr
        ldy COL
        jsr loslot
        bcs .lr
        jsr orbyte
.lr:
        lda T2
        and.w #$00FF
        beq .ret
        ldy COL
        iny
        jsr loslot
        bcs .ret
        jsr orbyte
.ret:
        rts

orbyte:                 ; X = base de la tuile, A = octet
        pha
        txa
        clc
        adc RR
        adc RR
        adc PLANE
        tax
        pla
        sep #$20
        ora SLOTBUF,x
        sta SLOTBUF,x
        rep #$20
        rts

loslot:                 ; Y = colonne -> X = base de la tuile du bas
        pha
        tya
        asl
        tax
        lda COLLO,x
        bmi .none
        asl
        asl
        asl
        asl
        tax
        pla
        clc
        rts
.none:
        pla
        sec
        rts

upslot:                 ; Y = colonne -> X = base de la tuile du haut (alloue)
        pha
        sty T3
        tya
        asl
        tax
        lda COLUP,x
        bpl .have
        lda ROWBASE
        clc
        adc T3
        sec
        sbc.w #32
        and.w #$03FF
        sta T9
        jsr lookup              ; case déjà prise par le bas d'une autre ligne ?
        bmi .free
        tax
        lda KIND,x
        and.w #$00FF
        beq .fail
.free:
        lda T9
        jsr alloc
        bmi .fail
        pha
        lda T3
        asl
        tax
        pla
        sta COLUP,x
        tax
        sep #$20
        lda #$01
        sta KIND,x
        rep #$20
        txa
        jsr clearslot
.have:
        asl
        asl
        asl
        asl
        tax
        pla
        clc
        rts
.fail:
        pla
        sec
        rts

ensurecol:              ; A = colonne
        sta T6
.loop:
        lda HP
        inc
        cmp T6
        beq .prep
        bcs .done
.prep:
        sta HP
        jsr preparecol
        bra .loop
.done:
        rts

preparecol:
        lda HP
        asl
        tax
        lda.w #$FFFF
        sta COLUP,x
        lda ROWBASE
        clc
        adc HP
        sec
        sbc.w #32
        and.w #$03FF
        jsr freepos
        lda ROWBASE
        clc
        adc HP
        jsr alloc
        pha
        lda HP
        asl
        tax
        pla
        sta COLLO,x
        bmi .x
        tax
        sep #$20
        stz KIND,x
        rep #$20
        txa
        jsr clearslot
.x:
        rts

loadcol:
        lda ROWBASE
        clc
        adc HP
        jsr lookup
        pha
        lda HP
        asl
        tax
        pla
        sta COLLO,x
        bpl .lok
        jmp preparecol
.lok:
        jsr markdirty
.l2:
        lda ROWBASE
        clc
        adc HP
        sec
        sbc.w #32
        and.w #$03FF
        jsr lookup
        pha
        lda HP
        asl
        tax
        pla
        sta COLUP,x
        bmi .l3
        jsr markdirty
.l3:
        rts

lookup:                 ; A = position -> A = slot ou $FFFF
        sta T4
        asl
        tax
        lda POSMAP,x
        bmi .no
        pha
        asl
        tax
        lda OWNER,x
        cmp T4
        bne .bad
        pla
        rts
.bad:
        pla
.no:
        lda.w #$FFFF
        rts

alloc:                  ; A = position -> A = slot ou $FFFF
        sta T5
        lda.w #NSLOTS
        sta T6A
        lda.l $7E102C
        and.w #$00FF
        beq .lim
        lda.w #NSLOTS1
        sta T6A
.lim:
        lda T5
        jsr lookup
        bmi .new
        cmp T6A
        bcs .reject
        rts
.reject:
        asl
        tax
        lda.w #$FFFF
        sta OWNER,x
        inc FREECNT
        lda T5
        asl
        tax
        lda.w #$FFFF
        sta POSMAP,x
.new:
        lda ROVER
        sta T7
        ldy T6A
.f:
        lda T7
        cmp T6A
        bcc .in
        lda.w #$0000
        sta T7
.in:
        asl
        tax
        lda OWNER,x
        cmp.w #$FFFF
        beq .found
        inc T7
        dey
        bne .f
        lda.w #$FFFF
        rts
.found:
        lda T5
        sta OWNER,x
        asl
        tax
        lda T7
        sta POSMAP,x
        dec FREECNT
        lda T7
        inc
        sta ROVER
        lda T7
        rts

freepos:                ; A = position
        sta T5
        jsr lookup
        bmi .r
        asl
        tax
        lda.w #$FFFF
        sta OWNER,x
        inc FREECNT
        lda T5
        asl
        tax
        lda.w #$FFFF
        sta POSMAP,x
.r:
        rts

clearslot:              ; A = slot (conservé)
        pha
        asl
        asl
        asl
        asl
        tax
        lda.w #$0000
        sta SLOTBUF,x
        sta SLOTBUF+2,x
        sta SLOTBUF+4,x
        sta SLOTBUF+6,x
        sta SLOTBUF+8,x
        sta SLOTBUF+10,x
        sta SLOTBUF+12,x
        sta SLOTBUF+14,x
        pla
        jsr markdirty
        rts

markdirty:              ; A = slot (conservé)
        pha
        tax
        sep #$20
        lda DIRTY,x
        bne .d
        lda #$01
        sta DIRTY,x
        rep #$20
        ldy DCNT
        pla
        pha
        sta DLIST,y
        iny
        iny
        sty DCNT
        pla
        rts
.d:
        rep #$20
        pla
        rts

slotentry:              ; A = slot -> A = entrée de tilemap
        asl
        tax
        lda.l SLOTTILE,x
        sta T8
        xba
        and.w #$0003
        ora ATTR
        xba
        and.w #$FF00
        sta T9
        lda T8
        and.w #$00FF
        ora T9
        rts

; ---------------------------------------------------------------------
emitrun:
        lda PKA
        clc
        adc LASTI
        and.w #$001F
        sta CEND
        lda HP
        cmp.w #$8000
        bcs .c1
        cmp CEND
        bcc .c1
        sta CEND
.c1:
        lda HP
        inc
        sta HP1
        lda CEND
        sec
        sbc FIRSTCOL
        inc
        asl
        sta TT
; tuiles du bas
        lda ROWBASE
        clc
        adc.w #$7C00
        adc FIRSTCOL
        sta PKA2
        stz JFLAG
        jsr newjob
        ldy STGPTR
        lda FIRSTCOL
        sta COLI
.el:
        lda COLI
        cmp HP1
        bcs .lb
        asl
        tax
        lda COLLO,x
        bmi .lb
        jsr slotentry
        bra .lput
.lb:
        lda ROWBASE
        clc
        adc COLI
        jsr freepos
        lda ATTR
        xba
        ora.w #$00FF
.lput:
        sta.w $0000,y
        iny
        iny
        inc COLI
        lda COLI
        cmp CEND
        beq .el
        bcc .el
        sty STGPTR
; tuiles du haut (écriture conditionnelle)
        lda.w #1
        sta JFLAG
        lda ROWBASE
        clc
        adc.w #$7C00
        adc FIRSTCOL
        sec
        sbc.w #32
        sta PKA2
        jsr newjob
        ldy STGPTR
        lda FIRSTCOL
        sta COLI
.eu:
        lda COLI
        cmp HP1
        bcs .ub
        asl
        tax
        lda COLUP,x
        bmi .ub
        jsr slotentry
        bra .uput
.ub:
        lda ROWBASE
        clc
        adc COLI
        sec
        sbc.w #32
        and.w #$03FF
        jsr freepos
        lda ATTR
        xba
        ora.w #$00FF
.uput:
        sta.w $0000,y
        iny
        iny
        inc COLI
        lda COLI
        cmp CEND
        beq .eu
        bcc .eu
        sty STGPTR
        rts

; ---------------------------------------------------------------------
gc:                     ; relecture de la tilemap BG3 et reconstruction
        sep #$20
        lda #$01
        sta GCREQ
        rep #$20
        ldx.w #$0000
        ldy.w #$0003
.w:
        sep #$20
        lda GCREQ
        cmp #$02
        rep #$20
        beq .got
        dex
        bne .w
        dey
        bne .w
        sep #$20
        stz GCREQ
        rep #$20
        rts
.got:
        jsr reset_alloc
        ldx.w #$0000
.g:
        lda GCBUF+2,x
        and.w #$03FF
        cmp.w #$0180
        bcs .n
        phx
        asl
        tax
        lda.l TILE2SLOT,x
        plx
        cmp.w #$FFFF
        beq .n
        sta T8
        asl
        tay
        lda OWNER,y
        cmp.w #$FFFF
        bne .n
        txa
        lsr
        sta OWNER,y
        lda T8
        sta POSMAP,x
        dec FREECNT
.n:
        inx
        inx
        cpx.w #$0800
        bne .g
        sep #$20
        stz GCREQ
        rep #$20
        lda.w #$FFFF
        sta LASTEND
        rts

; =====================================================================
;  NMI : remplace le début de $00:8141 (DB = $00)
; =====================================================================
; DMA du moteur sur le canal 5 ($4350) : les canaux 0 et 1 sont réservés au HDMA du jeu (fenêtres, réglés une seule fois)
vwf_nmi:
        sep #$30
        lda.l L_INIT
        cmp #MAGIC
        beq .ready
        lda $02A0
        bmi .orig2
        jml $008148
.orig2:
        jml $008149
.ready:
; mode (tuile $FF, plan 0, ligne 0) et témoin (tuile $9E, ligne 7)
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
        rep #$20
        lda.w #$74F7
        sta $2116
        sep #$20
        lda $2139
        cmp #$5A
        beq .sok
        lda #$01
        sta.l L_RFLAG
        lda #$00
        sta.l L_RPOS0
        sta.l L_RPOS1
        rep #$20
        lda.w #$74F7
        sta $2116
        lda.w #$5A5A
        sta $2118
        sta.l $7E69EE
        sep #$20
.sok:
; relecture de la tilemap si demandée
        lda.l L_GCREQ
        cmp #$01
        bne .nogc
        lda #$80
        sta $2115
        rep #$20
        lda.w #$7C00
        sta $2116
        sep #$20
        lda #$81
        sta $4350
        lda #$39
        sta $4351
        rep #$20
        lda.w #GCBUF
        sta $4352
        lda.w #$0802            ; le 1er mot lu est l'ancien contenu du tampon de lecture VRAM (décalage d'un mot) :
        sta $4355               ; on lit un mot de plus et gc saute le premier
        sep #$20
        lda #$7F
        sta $4354
        lda #$20
        sta $420B
        lda #$02
        sta.l L_GCREQ
.nogc:
        lda.l L_RSTATE
        cmp #$02
        bne .norf
        rep #$30
        lda.l L_RCNT
        asl
        asl
        asl
        sta.l L_TMPN
        lda.l L_RJPOS
        tax
.rl:
        txa
        cmp.l L_TMPN
        bcs .rdone
        lda.w #250
        jsr vbok
        bcs .rl2
        txa
        sta.l L_RJPOS
        sep #$30
        jml $008148
.rl2:
        lda.l L_JOBS2+2,x
        sta $2116
        lda.l L_JOBS2,x
        sta $4352
        lda.l L_JOBS2+4,x
        sta $4355
        sep #$20
        lda #$80
        sta $2115
        lda #$01
        sta $4350
        lda #$18
        sta $4351
        lda #$7F
        sta $4354
        lda #$20
        sta $420B
        rep #$20
        txa
        clc
        adc.w #8
        tax
        bra .rl
.rdone:
        sep #$30
        lda #$00
        sta.l L_RSTATE
.norf:
        lda $02A0
        bmi .pending
        jml $008148
.pending:
        lda.l L_STATE
        cmp #$02
        beq .send
        cmp #$01
        beq .skip
        lda.l L_TEXTF
        beq .orig
        lda $02A0
        and #$42
        bne .orig
        lda.l L_DEFER
        inc
        sta.l L_DEFER
        cmp #$06
        bcs .orig
.skip:
        jml $008148
.orig:                          ; paquet envoyé tel quel : ne casser la continuité du texte que s'il touche la tilemap BG3 ($7C00+)
        php
        rep #$30
        ldx.w #$0000
.ob:
        lda.l $7E0100,x
        and.w #$00FF
        beq .obno
        tay
        lda.l $7E0101,x
        cmp.w #$7C00
        bcs .obyes
        tya
        asl
        clc
        adc.w #3
        sta.l $7F80A6
        txa
        clc
        adc.l $7F80A6
        tax
        cpx.w #$0100
        bcc .ob
        bra .obno
.obyes:
        sep #$20
        lda #$01
        sta.l L_BREAK
.obno:
        plp
        lda #$00
        sta.l L_DEFER
        sta.l L_TEXTF
        lda $02A0
        jml $008149
.send:
        rep #$30
        lda.l L_JPOS
        sta.l L_V
.jl:
        lda.l L_V
        cmp.l L_JOBCNT
        bcc .jgo0
        jmp .jdone
.jgo0:
        clc
        adc.l L_G0
        cmp.l L_JOBCNT
        bcc .jix
        sec
        sbc.l L_JOBCNT
.jix:
        asl
        asl
        asl
        tax
        lda.l L_JOBS+6,x
        beq .jdmachk
        lda.w #238
        jsr vbok
        bcc .jstop
        jsr nmi_cond
        bra .jnext
.jdmachk:
        lda.w #252
        jsr vbok
        bcc .jstop
        lda.l L_JOBS+2,x
        sta $2116
        lda.l L_JOBS,x
        sta $4352
        lda.l L_JOBS+4,x
        sta $4355
        sep #$20
        lda #$80
        sta $2115
        lda #$01
        sta $4350
        lda #$18
        sta $4351
        lda #$7F
        sta $4354
        lda #$20
        sta $420B
        rep #$20
.jnext:
        lda.l L_V
        inc
        sta.l L_V
        bra .jl
.jstop:
        lda.l L_V
        sta.l L_JPOS
        sep #$30
        jml $008148
.jdone:
        lda.w #$0000
        sta.l L_JPOS
        sep #$30
        stz $02A0
        lda #$00
        sta.l L_STATE
        sta.l L_DEFER
        sta.l L_TEXTF
        jml $008148

; écriture conditionnelle (NMI, A/X/Y 16 bits, DB=$00) : X = indice de la tâche
nmi_cond:
        phx
        lda.l L_JOBS+4,x
        lsr
        sta.l L_CNT
        lda.l L_JOBS+2,x
        sta.l L_VA
        lda.l L_JOBS+6,x
        sta.l L_JT
        lda.l L_JOBS,x
        tay
        sep #$20
        lda #$80
        sta $2115
        rep #$20
.e:
        lda.l L_VA
        sta $2116
        lda $2139
        and.w #$03FF
        sta.l L_CUR
        lda.l L_JT
        cmp.w #2
        bne .t1
        lda.l L_CUR             ; type 2 : écrire sauf si la case montre une tuile VWF
        cmp.w #$0180
        bcs .ok
        asl
        tax
        lda.l TILE2SLOT,x
        cmp.w #$FFFF
        beq .ok
        bra .no
.t1:
        lda.l L_CUR
        cmp.w #$00FF
        beq .ok
        cmp.w #$0180
        bcs .no
        asl
        tax
        lda.l TILE2SLOT,x
        cmp.w #$FFFF
        beq .no
.ok:
        lda.l L_VA
        sta $2116
        tyx
        lda.l $7F0000,x
        sta $2118
.no:
        iny
        iny
        lda.l L_VA
        inc
        sta.l L_VA
        lda.l L_CNT
        dec
        sta.l L_CNT
        bne .e
        plx
        rts

; C=1 si la ligne de balayage courante est dans le retour vertical et < A (A/X 16 bits)
vbok:
        sta.l L_LINE
        phx
        sep #$20
        lda $2137
        lda $213F
        lda $213D
        xba
        lda $213D
        and #$01
        xba
        rep #$20
        plx
        cmp.w #225
        bcc .no
        cmp.l L_LINE
        bcs .no
        sec
        rts
.no:
        clc
        rts

