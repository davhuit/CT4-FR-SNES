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
| `dictionnaire_jp.txt` | Dictionnaire du jeu extrait de la ROM (`$00:B000`, 23 tables) : noms des joueurs, des équipes, des techniques et quelques mots courants. Ces mots sont insérés dans les dialogues par les variables ; ils devront être traduits aussi. |
| `readme.txt` | Notes techniques compactes du projet (format du texte, routine d'affichage, rôle et paramètres de chaque code, journal). Sert à retrouver le contexte d'une séance à l'autre. |
| `CHANGELOG.md` | Journal des modifications, une entrée par mise à jour du dépôt. |
| `.gitignore` | Exclut la ROM, les sauvegardes, les savestates et les outils binaires. |

## État d'avancement

- [x] Table de caractères japonaise (`ct4_jp.tbl`)
- [x] Routine d'affichage du texte et codes de contrôle identifiés
- [x] Dictionnaire (noms, équipes, techniques) extrait
- [ ] Table des pointeurs des dialogues
- [ ] Script d'extraction / réinsertion
- [ ] Police française (accents)
- [ ] Traduction
