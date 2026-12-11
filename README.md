# CT4-FR-SNES
Romhack par Claude de Captain Tsubasa IV : Pro no RIVAL-tachi sur Super Famicom en vue d'une traduction en Français

Projet de traduction française mené par **Hiei-**, avec l'aide de **Claude** (Anthropic).

> La ROM n'est **jamais** fournie dans ce dépôt. Il faut sa propre copie de
> *Captain Tsubasa IV - Pro no Rival-tachi (Japan).sfc* (LoROM, 1 572 864 octets, sans en-tête,
> SHA1 `7471d2d4ea7c3e9fe2349b624c4ae570b585475f`).

## Fichiers

| Fichier | Description |
|---|---|
| `ct4_jp.tbl` | Table de caractères japonaise du jeu (UTF-8). Associe chaque octet du texte à son caractère : kana, chiffres, lettres, ponctuation, plus les variables (`<JOUEUR_1>`, `<EQUIPE>`…) et les codes de contrôle (`[LIGNE]`, `[PORTRAIT]`…). |
| `scripts/dictionnaire_jp.txt` | Dictionnaire du jeu extrait de la ROM (`$00:B000`, 23 tables) : noms des joueurs, des équipes, des techniques et quelques mots courants. Ces mots sont insérés dans les dialogues par les variables ; ils devront être traduits aussi. Le dossier `scripts/` regroupe tous les textes à traduire. |
| `outils/vwf/vwf.asm` | Moteur VWF (police à largeur variable, 8×12) pour tous les textes du jeu : dialogues, menus, commentaire, match. Code en `$30:8000`, police en `$31:8000` (ROM étendue à 2 Mo). |
| `blocs/police_1E400.bin` / `.bmp` | Police japonaise d'origine du jeu (ROM `0x1E400`, 384 tuiles 8×8 2bpp), pour référence. |
| `blocs/police_vwf_fr.bin` / `.bmp` | Police VWF française : 512 glyphes 8×12 2bpp (24 octets), rangés par code de `ct4_fr.tbl` ; +256 = moitié droite des lettres larges (M, W, m, w…). |
| `blocs/largeurs_vwf_fr.bin` | 256 octets de largeurs (en pixels) puis 256 drapeaux « moitié droite ». |
| `blocs/police_fr_1E400.bin` / `.bmp` | Police 8×8 de base (lettres et chiffres), utilisée par les quelques routines qui recopient les glyphes du jeu. |
| `outils/vwf/build_vwf.py` | Construit la ROM de test : `python outils\vwf\build_vwf.py` depuis la racine (option `--sans-textes`). Seule la ROM japonaise est à fournir, dans `rom\` ; tout le reste est dans le dépôt. |
| `outils/vwf/vwf_full.asm` | Source complète générée par `build_vwf.py` : moteur + police + tables, telle qu'assemblée dans la ROM. |
| `outils/vwf/ct4_fr.tbl` | Table de caractères française (a-z, accents, A-Z, ponctuation, mêmes codes de contrôle). |
| `outils/titre/titre.py` | Réinsère le logo et le sous-titre de l'écran-titre depuis `blocs/titre_logo_edit_fr.bmp` et `blocs/titre_soustitre_edit_fr.bmp` (appelé par `build_vwf.py`). |
| `outils/asm65816.py` | Petit assembleur 65816 utilisé par `build_vwf.py`. |
| `blocs/titre_*` | BMP éditables du logo et du sous-titre de l'écran-titre (versions japonaises d'origine et versions françaises) ; adresses et règles de dessin dans `blocs/titre_infos.txt`. |
| `captures/` | Captures d'écran utilisées dans le CHANGELOG (avant / après des corrections). |
| `CHANGELOG.md` | Journal des modifications, une entrée par mise à jour du dépôt. |
| `.gitignore` | Exclut la ROM, les sauvegardes, les savestates, et l'émulateur. |

## État d'avancement

- [x] Table de caractères japonaise (`ct4_jp.tbl`)
- [x] Routine d'affichage du texte et codes de contrôle identifiés
- [x] Dictionnaire (noms, équipes, techniques) extrait
- [ ] Table des pointeurs des dialogues
- [ ] Script d'extraction / réinsertion
- [x] Police française à largeur variable (VWF), avec accents
- [x] Écran de saisie du nom
- [ ] Titres collés au cadre, noms de la formation limités à 7 lettres, petite police 8×8 sans accents
- [ ] Traduction
