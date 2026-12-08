# Journal des modifications

Ce journal suit la traduction française de *Captain Tsubasa IV : Pro no Rival-tachi* (Tecmo, 1993, Super Famicom).
Chaque mise à jour du dépôt GitHub y est résumée, la plus récente en haut. Les lignes *Technique* donnent les détails bas niveau.

Qui fait quoi :
- **Hiei-** : direction du projet, traduction, relecture, tests sur la ROM.
- **Claude** (Anthropic) : analyse de la ROM, outils, scripts et documentation.

La ROM n'est jamais stockée dans ce dépôt.

## 8 décembre 2026

**`readme.txt` retiré du dépôt** (`2e79c83`)

- Les notes de contexte `readme.txt` restent en local et ne sont plus envoyées sur GitHub (ajoutées au `.gitignore`). (demandé par Hiei- ; Claude)

**Table complétée et dictionnaire du jeu** (`641edc6`)

- Les caractères douteux ont été affichés en jeu pour vérification : ◎, petit carré, □ et une icône de ballon ajoutés à la table ; `D2`, `3E`, `80` et `9B` ne sont pas de vrais caractères et sont retirés. (demandé par Hiei- ; Claude)
- `E1` affiche l'action du gardien (キャッチ, パンチング…), comme le pensait Hiei-. `F4` et `F6` identifiés (portrait et fenêtre). (Hiei- ; Claude)
- Extraction du dictionnaire du jeu dans `dictionnaire_jp.txt` : noms des joueurs, des équipes, des techniques et quelques mots courants, à traduire en plus des dialogues. (Claude)
- *Technique* : dictionnaire en `$00:B000` (23 pointeurs vers des tables de pointeurs 16 bits, mots terminés par un octet ≥ `E0`), lu par `$00:88D5` ; test d'affichage fait en remplaçant le texte de l'intro (offset `0x8FA77`) dans une copie de la ROM.

**Table de caractères japonaise** (`bf02a63`)

- Création de la table `ct4_jp.tbl` : tous les caractères du jeu (hiragana, katakana, avec et sans (han)dakuten, chiffres, lettres, ponctuation). (Claude)
- Identification des variables qui insèrent un nom de joueur, d'équipe ou de technique dans les dialogues. (idée et première liste : Hiei- ; vérification : Claude)
- Identification des codes de contrôle (nouvelle ligne, portrait, pause, attente, saut…) et du nombre de paramètres de chacun. (Claude)
- Notes techniques dans `readme.txt`, présentation des fichiers dans `README.md`, ROM exclue via `.gitignore`. (demandé par Hiei- ; Claude)
- *Technique* : texte non compressé, 1 octet par caractère, あ = `01` (ordre あいうえお). Routine d'affichage en `$03:80BC` : octet < `D3` = caractère, ≥ `D3` = table de sauts en `$03:80FB` (45 entrées, `D3`-`FF`). Mots du dictionnaire via `$03:8BFC`, noms de joueurs via `$03:8C56`. Police 8×8 2bpp en VRAM `$E000`. Dialogues vers les offsets `0x80000`-`0x98000`.
