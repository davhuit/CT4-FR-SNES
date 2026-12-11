; =====================================================================
;  CT4-FR : noms relogés (joueurs, équipes, techniques, mots du commentaire)
;  Routine du jeu $00:88D5 (vecteur JSL $00FF2C) : A = n° de table (octet haut) / n° d'entrée (octet bas),
;  renvoie l'adresse du nom dans $C3-$C5 (banque 0). Les appelants lisent avec LDA [$C3],Y.
;  Crochet : mêmes recherches dans la copie des tables en banque $3E (outils\script\noms.py), $C5 = $3E.
; =====================================================================
org $0088E6                 ; après TAY : M=16, X=16, X = table x 2, Y = entrée x 2
        jml noms_ptr

org $30F040
noms_ptr:
        sep #$20
        lda #$3E
        sta $C5
        rep #$20
        lda.l $3E8000,x         ; adresse de la table
        sta $C3
        lda [$C3],y             ; adresse du nom
        sta $C3
        sep #$20
        jml $0088FB             ; PLP / PLB / PLY / PLX / PLA / RTL d'origine
