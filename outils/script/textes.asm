; =====================================================================
;  CT4-FR : textes relogés (saut long)
;  Le jeu choisit une entrée de script ($03:8DC3 / $8DE0 / $8DFD : script 01 / 02 / 03),
;  met son adresse dans $07-$09 puis saute en $03:8E18 (PLP ; RTS).
;  Si l'entrée commence par FD (code inutilisé par le jeu), les 3 octets suivants
;  donnent l'adresse longue du texte français (banques $32 et suivantes).
; =====================================================================
org $038DC3
        jml txt_saut
org $038DE0
        jml txt_saut
org $038DFD
        jml txt_saut

org $30F000
txt_saut:               ; entrée : M=16, X=16, A = pointeur 16 bits, $09 = banque
        sta $07
        sep #$20
        lda [$07]
        cmp #$FD
        bne .fin
        rep #$20
        ldy.w #$0001
        lda [$07],y
        pha
        sep #$20
        ldy.w #$0003
        lda [$07],y
        sta $09
        rep #$20
        pla
        sta $07
.fin:
        rep #$30
        jml $038E18
