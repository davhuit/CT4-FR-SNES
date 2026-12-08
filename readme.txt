CT4-FR — Contexte (à relire en début de conversation)
Projet : traduction FR de Captain Tsubasa IV - Pro no Rival-tachi (SFC, Japon)
GitHub : davhuit/CT4-FR-SNES (accès écriture OK). Envoi uniquement sur « mets à jour le github ».
Règle : mettre à jour ce readme.txt après chaque modif (compact).
Règle : à chaque push, entrée dans CHANGELOG.md, même modèle que DBZ-RPG1-SNES :
  H1 « Journal des modifications » + intro (qui a fait quoi, ROM jamais dans le dépôt) ;
  sections H2 « 8 décembre 2026 », la plus récente en haut ; titres en gras + hash (`abc1234` et suivant) ;
  puces en français + crédit (Hiei- ; Claude ; signalé/repéré/demandé/validé par…) ;
  dernière puce *Technique* : fichiers, adresses ROM ($01:XXXX), formats.

ROM : rom/Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc
  LoROM, 1 572 864 o (12 Mbit), sans en-tête copieur, checksum OK (77FB/8804)
  SHA1 7471d2d4ea7c3e9fe2349b624c4ae570b585475f
Outils : outils/mesen-agent-linux-x64.tar.gz. Extrait dans outils/mesen mais ne tourne pas dans la VM du PC
  (glibc trop vieille) : Claude le lance dans son conteneur cloud (ROM copiée là-bas).
  Repères intro (sans touche) : texte JP vers frame 5600-5900, écran-titre vers 6300.

Table : ct4_jp.tbl (UTF-8, CRLF). Texte NON compressé, 1 octet/caractère.
  00 espace | 01-2E あ..ん (ordre あいうえお) | 2F-32 っゃゅょ | 33-3C 0-9 | 3D ＋ 3F ・ 40 「
  41-6E ア..ン | 6F-76 ッャュョァィェォ | 78 ？ 79 ！ 7A 、 7B 。 7C ～ 7D ー 7E ． 7F ”
  77 ◎ | 81-9A A-Z | 9C ▫ 9D ／ 9E □ 9F ⚽(ballon) | A0-B3 が..ぼ | B4-C7 ガ..ボ | C8-CC ぱ..ぽ | CD-D1 パ..ポ
  Routine texte $03:80BC (lit [$07],Y ; ≥D3 → table de sauts $03:80FB, 45 mots, D3..FF ; <D3 → caractère, $03:8BF0).
  Mots de dictionnaire via $03:8BFC (A = table<<8 | index) ; noms de joueurs via $03:8C56. Table 16 : 00 ボール 01 ゴール 02 タイ！
  Variables (sans paramètre) : D6 nom saisi RAM 7E920E | D7 nom saisi 7E9200 | D8/DA tech. attaquant ($0406/07) |
    D9/DB tech. défenseur ($0409/0A) | DC/DD/E0/ED/EE/EF joueur $0403/$0404/$0408/$045A/$045B/$045C | E2 joueur ($0415^0B) |
    E6/E7 joueur ($0405+$0408) | DF/DE équipe ($0415 / adverse) | E4/E5 équipe $040B/$040C | E1 action gardien (tables 0A/0B/0C/14/15) |
    E3 « ～ » fixe | E8/E9/EB mots 16:00/01/02 | EC chiffre ($0459)
  Contrôles (nb de paramètres) : D3 rien | D4 attribut(1) | D5 palette(1) | EA n×～(1) | F0 attente | F1 vitesse(1) |
    F2 pause(1) | F3 portrait(1) | F4 portrait+fenêtre(2 : attente, portrait<<4|fenêtre) | F5 position VRAM(2) | F6 fenêtre 8 sans portrait ?(1 : pause) | F7 attente anim | F8/FE fin fenêtre |
    F9 attente touche | FA effacer(1, FF=tout) | FB saut(2, pointeur) | FC nouvelle ligne (+$40 VRAM) | FD rien | FF choix (variable)
  Inutilisés/sans sens (testés en jeu) : D2 (= マ゜), 3E, 80, 9B. Les tuiles A0+ de la VRAM ne sont pas des codes texte.
  Dictionnaire : $00:B000, 23 tables (noms joueurs 00/01, équipes 02, techniques 03-15, mots 16) → dictionnaire_jp.txt. À TRADUIRE AUSSI.
  Police 8x8 2bpp en VRAM $E000 (octets), tuile n = code n pour 00-9F. Dialogues vus vers les offsets fichier 0x80000-0x98000 (LoROM : banques $10-$12).

Journal
08/12 : dossier et ROM analysés, accès GitHub vérifié. Rien modifié. Règles readme/CHANGELOG notées.
08/12 : table ct4_jp.tbl créée et vérifiée (dialogues décodés proprement, ex. 0x85600).
08/12 : routine texte désassemblée, tous les codes D3-FF identifiés et renommés dans le .tbl.
08/12 : 1er push GitHub (bf02a63 + 0068c38) : ct4_jp.tbl, readme.txt, README.md, CHANGELOG.md, .gitignore (rom/ outils/ exclus).
08/12 : table complétée (tests d'affichage en jeu), dictionnaire extrait dans dictionnaire_jp.txt.
