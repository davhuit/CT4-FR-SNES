# Journal des modifications

Ce journal suit la traduction française de *Captain Tsubasa IV : Pro no Rival-tachi* (Tecmo, 1993, Super Famicom).
Chaque mise à jour du dépôt GitHub y est résumée, la plus récente en haut. Les lignes *Technique* donnent les détails bas niveau.

Qui fait quoi :
- **Hiei-** : direction du projet, traduction, relecture, tests sur la ROM.
- **Claude** (Anthropic) : analyse de la ROM, outils, scripts et documentation.

La ROM n'est jamais stockée dans ce dépôt.

## 12 décembre 2026

**Textes isolés traduits sur place, balayage de la ROM terminé** (`2afdc2c`)

- Balayage complet de la ROM pour trouver les textes pas encore extraits. Les banques `$19` à `$27` ne contiennent que des graphismes. Les 3 fenêtres hors de la table des menus n'apportent aucun texte nouveau. (demandé par Hiei- ; Claude)
- Il restait 8 textes isolés. Ils sont maintenant dans `scripts/divers_jp.txt` / `divers_fr.txt`, traduits en **provisoire** par Claude :
  - les écrans de sélection : « Choix équipe », « Choix joueur », « Equipe adverse », « Joueur adverse » ;
  - les tactiques : « Attaque! », « Assaut », « Contre » ;
  - les options : « Mode son ».
  Pas encore vus en jeu. (Claude)
- **Reporté** : les choix des coups francs (côté du tir, position du mur…). Hiei- essaiera de provoquer un coup franc en jeu pour les voir à l'écran. (Hiei- ; Claude)
- *Technique* :
  - `outils/script/divers.py` écrit ces textes à leur adresse d'origine, sans dépasser la longueur japonaise, et complète avec des espaces. Le code du jeu n'est pas modifié. Il est appelé par `build_vwf.py` après les menus.
  - Adresses : sélections `$04:DBF9/DC06/DC14/DC23` ; tactiques `$04:DD16/DD1F/DD28` (champs de 8) ; mode son `$01:C3B8`.
  - Coups francs : textes en `$04:D680-D720`, lus 2 octets par 2 via `LDA $04D653/D661/D66D/D67A/D703,X`. Non traités.

## 11 décembre 2026

**Entrées à branchements réinsérables et traduites, noms complétés** (`5813632`)

- Les 23 entrées à branchements des scripts 02 et 03 (choix selon une condition, sauts) sont maintenant extraites en entier, branches comprises, et réinsérables. On y trouve les analyses de l'adversaire avant chaque match, une branche par équipe, le commentaire du match (passes, arrêts, mi-temps, prolongation, tirs au but) et les messages cachés de l'annonceur Charlie quand on n'appuie sur aucun bouton. (demandé par Hiei- ; Claude)
- Ces textes sont traduits en **provisoire** par Claude (748 phrases). Testé dans l'émulateur : « Coup d'envoi de Paysandu, le match commence ! », « Claudio réceptionne la passe ! ».
- `noms_fr.txt` complété par Hiei- : les 762 noms sont traduits. (Hiei-)
- Script 01 : la ligne en trop de l'entrée 01-01 est corrigée. (signalé par Hiei- ; Claude)
- L'autre chemin des messages, à partir du message `$45`, a été vérifié : il ne contient pas de texte à traduire. (Claude)

![Commentaire de match tiré des blocs à branchements](captures/blocs_match.png)

- *Technique* :
  - `FB` = saut 16 bits ; `FF t` = choix, où `t` désigne l'une des 14 conditions (`$03:8998`). Nombre d'adresses par type : 0:3 1:4 2:2 3:4 4:14 5:7 6:6 7:110 8:2 9:2 10:3 11:4 12:2 13:2. Le type 7, avec ses 110 branches, dépend de l'équipe adverse.
  - `script.py` suit tout le code atteint depuis ces entrées et l'écrit en blocs `<NN-Bkk>` avec `[ETIQ:AAAA]`, `[ALLER:AAAA]`, `[CHOIX:tt:AAAA,…]` et `[ENTREE:NN-EE]`. Le script 03 rejoint les entrées normales 206 et 365.
  - À la réinsertion, tous les blocs d'un script sont assemblés d'un seul tenant dans une banque, les adresses sont recalculées, et chaque entrée reçoit un saut long `FD` à son adresse d'origine. Testé en relogeant les blocs japonais : le déroulé reste identique (02 : 4/4, 03 : 18/18).
  - Messages à partir de `$45` : 4ᵉ table en banque `$13` (1 306 entrées, dont 344 pointeurs vers la RAM). Elle est surtout lue par `$03:CE1C` pendant l'intro, comme commandes de mise en scène.

**Textes des menus extraits et relogés, menu ALL STAR en français provisoire** (`5c95530`)

- Les textes des menus sont extraits : 728 textes répartis dans 252 fenêtres, dans `scripts/menus_jp.txt` et `scripts/menus_fr.txt`, au même format que le reste. Chaque bloc indique les fenêtres qui l'utilisent et la largeur disponible ; la police des menus est à largeur fixe. (Claude)
- Plus de limite de place pour les menus : un texte modifié est relogé, et les fenêtres sont repointées. (Claude)
- Menu du mode ALL STAR en français **provisoire** (« Choix du mode », « Joueurs », « Equipe », « Choix », « Durée »…), à remplacer par la traduction de Hiei-. Les anciens textes de menus écrits directement dans la ROM (Infos, Equipe, Plan, Match, Schéma…) passent dans `menus_fr.txt`. Testé dans l'émulateur par Claude. (signalé par Hiei- ; Claude)
- Le ballon des titres de menus est de retour : le « ; » ajouté à la police l'avait remplacé. Il s'écrit `⚽` dans les fichiers. (Claude)

![Menu ALL STAR en français provisoire](captures/menu_allstar.png)

- *Technique* :
  - Fenêtres en `$01:A000` : largeur, hauteur, 00, 00, largeur, hauteur, nombre de choix, puis pour chaque choix : rangée, colonne et pointeur 16 bits vers un texte terminé par `FC`. Tous ces textes sont lus octet par octet par `$04:EBB7` (`LDA ($04),Y`).
  - La banque `$01` est pleine. Crochet `outils/script/menus.asm` (`$04:EBB7` → `$30:F080`) : un pointeur sous `$C000` est lu en banque `$3D`, sinon en `$01`. Les textes japonais sont tous à `$C05D` ou plus loin.
  - Les codes de menus n'ont pas les mêmes paramètres que les scripts. Les comptes ont été ajustés sur les données, et les 729 textes sont bien formés. `E6` = sous-code puis 1 paramètre (aucun pour `05` = minutes du match, `16`, `17`, `1A`, `1B` et `1C`). Format `[M_E6:05]`.
  - Police : `9F` = ballon (38 fois dans les menus), donc le « ; » passe de `9F` à `6D`, retiré des réserves de la VWF.

**Ménage dans les scripts** (`b7a04f9`)

- Fichiers supprimés car devenus inutiles :
  - `scripts/dictionnaire_jp.txt` : ancienne extraction des 23 tables de noms, remplacée par `noms_jp.txt` ;
  - `scripts/script03_textes_jp.txt` et `scripts/script03_textes_fr.txt` : le script 03 est déjà fusionné dans `script03_fr.txt`. (Hiei- ; Claude)

**Formation avant match : cadres élargis, noms sur 8 lettres** (`f3d5042`)

- Les noms de la formation étaient coupés à 7 lettres (« Rivelin », « Chilave »). Les deux cadres passent de 11 à 12 tuiles de large, et celui de gauche est décalé d'une tuile vers la gauche pour laisser de la place au cadre du milieu. Les noms s'affichent maintenant sur 8 lettres des deux côtés. (demandé par Hiei- ; Claude)

![Formation avant / après](captures/formation_avant_apres.png)

- *Technique* : fenêtres `$6C` (gauche, `$01:AEC2`) et `$6D` (droite, `$01:AEF5`), au format largeur, hauteur, 00, 00, largeur, hauteur, nombre de choix…, largeur passée de `0B` à `0C`. Le jeu donne la position d'une fenêtre dans `$04FB` (adresse dans la carte de tuiles) juste avant `JSL $04D000` : pour la gauche, `LDA #$7C61` en `$06:E0A2` devient `#$7C60`. Le texte est placé par rapport à la fenêtre, il suit donc le cadre.

**Scripts 01 à 03 en français provisoire, noms relogés, fichiers complets, saisie du nom corrigée** (`47df888`)

- Scripts 02 et 03 en français **provisoire** : traduction automatique fournie par Hiei-, réinsérée avec les lignes trop longues coupées net. Les 535 entrées sans branchement des trois scripts sont maintenant en français. (Hiei- ; Claude)
- Script 01, entrées 01-00 à 01-16 : texte de l'ancienne traduction manuelle de Hiei-, remis avec exactement les codes de l'extraction japonaise. (Hiei- ; Claude)
- Noms du jeu extraits et relogés : joueurs, équipes et villes, techniques (tirs, dribbles, tacles, passes, gardien) et mots du commentaire, soit 762 noms dans 23 tables. Adresses des tables fournies par Hiei-. 680 noms repris de ses anciens dumps ; les équipes et villes restent en japonais. Testé dans l'émulateur par Claude : la formation et l'ATH du match affichent les noms français. (Hiei- ; Claude)
- Tous les fichiers français ont le même format que les extractions et contiennent **toutes** les entrées ; une entrée non traduite garde le japonais d'origine. Les entrées à branchements sont marquées `BRUT`. (demandé par Hiei- ; Claude)
- Saisie du nom : le curseur sautait q, H, é, ù, û, ô, ?, 0, 6, 7, 8, % et /. Ce sont les cases qui étaient vides dans la grille japonaise. (signalé par Hiei- ; Claude)
- Saisie du nom : « Fin » est maintenant surligné en entier. (signalé par Hiei- ; Claude)
- Saisie du nom : nom par défaut « トルネード » (Tornado) traduit en « Tornad ». Le jeu le met quand on valide « Fin » sans nom dans la **seconde** routine de saisie (`$06:907B`), sans doute celle du 2ᵉ nom (`<NOM_SAISI_2>`). L'écran qui l'utilise n'est pas encore identifié. Sur l'écran de départ, valider « Fin » sans nom ne fait rien, comme en japonais. (choix de Hiei- ; Claude)

![Match avec le commentaire du script 03](captures/script03_match.png)

![Formation avec les noms des anciens dumps](captures/noms_formation.png)

- *Technique* :
  - Noms : table des 23 tables en `$00:B000`, la banque `$00` est pleine. Toutes les lectures passent par la routine `$00:88D5` (vecteur `JSL $00FF2C`), qui renvoie l'adresse du nom dans `$C3`-`$C5`. Ses 6 appelants lisent le nom avec `LDA [$C3],Y`. Crochet `outils/script/noms.asm` (`$00:88E6` → `$30:F040`) : il cherche dans une copie des tables en banque `$3E` et renvoie `$C5` = `$3E`. Outil `outils/script/noms.py`. Les adresses de Hiei- étaient décalées de `0x180000`.
  - Textes des scripts limités aux banques `$32` à `$3D`.
  - Réinsertion : une entrée restée identique au japonais (comparaison octet par octet avec la ROM d'origine) garde son texte d'origine. `fusionner` écrit le fichier complet. `verifier.py` compte à part les entrées en japonais. Une phrase présente mais vide dans `textes_fr` donne une ligne vide.
  - `ct4_jp.tbl` : `9B` = ゛ et `9C` = ゜ (les marques du dakuten), au lieu de `9C` = ▫ ; fichiers japonais réextraits.
  - Saisie du nom : liste des cases sautées en `$06:9496` (page 1) et `$06:94A5` (page 2), réécrite à partir de la grille. Surbrillance du curseur = 3 tuiles centrées sur le caractère, d'où « Fin » décalé d'une tuile à gauche. Nom par défaut en `$06:94AF`, copié par `$06:907B` (`LDY #$04` → `#$05` en `$06:9079` pour 6 caractères).
  - Fichiers supprimés : `script01_textes_jp.txt`, `script02_textes_jp.txt` et `script02_textes_fr.txt`, devenus inutiles.

**Script 01 en français provisoire, export des textes seuls, vérificateur** (`b17097e`)

- Script 01 entièrement en français **provisoire** : traduction automatique fournie par Hiei-, adaptée pour passer. Les lignes trop longues sont coupées net à la largeur de la fenêtre, quitte à finir en milieu de mot, et 12 lignes manquantes sont remplacées par « Texte provisoire ». Testé dans l'émulateur par Claude : la première scène de l'histoire s'affiche en français. La vraie traduction viendra plus tard. (Hiei- ; Claude)
- Export des textes seuls pour traduire hors des codes : `script.py textes` sort une phrase par ligne (`02-75.07|…`) dans `scripts/scriptNN_textes_jp.txt`, et `script.py fusionner` remet les phrases traduites entre les codes japonais. Testé sur l'intro : le résultat est identique au fichier fait à la main. (demandé par Hiei- ; Claude)
- Liste des caractères utilisables : `scripts/caracteres_fr.txt`. (demandé par Hiei- ; Claude)
- Nouvel outil `outils/script/verifier.py` : il contrôle qu'aucune entrée ne manque, que les codes sont identiques au japonais, que les caractères existent dans la police, et mesure la largeur de chaque ligne en pixels. Avec `--corriger`, il remplace les caractères absents, `"` → « », et remet les `[LIGNE]` manquants. Avec `--couper`, il coupe net les lignes trop longues (pour tester seulement). (Claude)

![Première scène du script 01 en français provisoire](captures/script01_test.png)

- *Technique* :
  - Largeur d'une ligne : 176 pixels au plus. Dans le script 01, les lignes japonaises font 22 caractères au maximum, et à l'écran le texte part de x = 56. La traduction automatique dépassait sur environ 750 lignes sur 1 800, souvent du double. La plupart des scènes défilent toutes seules, comme l'intro, donc on ne peut pas ajouter de pages qui attendent un appui sur A : il faudra retraduire court, environ 28 caractères par ligne.
  - Les noms variables `<…>` sont comptés à 64 pixels dans le calcul de largeur.

**Outil des scripts, intro relogée, grille du nom réordonnée, nouveaux signes** (`4653a63`)

- Nouvel outil pour les textes : `outils/script/script.py extraire` sort les scripts 01, 02 et 03 en japonais dans `scripts/scriptNN_jp.txt`, une entrée par bloc avec ses codes de contrôle. La réinsertion lit `scripts/scriptNN_fr.txt` à chaque construction de la ROM. Adresses des scripts fournies par Hiei-. (Hiei- ; Claude)
- Plus de limite de longueur : le texte français va dans la place libre de la ROM étendue, et le jeu y est redirigé par un saut. (Claude)
- Intro (entrée 02-75) en français provisoire, vérifiée dans l'émulateur par Claude du début à la fin. Elle sera remplacée par la traduction de Hiei-.

![Fin de l'intro avec le texte français relogé](captures/intro_fr_relogee.png)

- Saisie du nom remise dans l'ordre : minuscules, majuscules, accents, ponctuation, chiffres. Le curseur démarre sur « a ». Avec la police 8×8, les signes n'ont plus besoin d'être sur la première rangée. (demandé par Hiei- ; Claude)
- Signes ajoutés à la police et à la grille : ( ) « » ; + % /, repris de la police DBZ. (signalé par Hiei- ; Claude)

![Saisie du nom réordonnée avec les nouveaux signes](captures/nom_grille_8x8.png)

- *Technique* :
  - Codes de contrôle, d'après leurs routines (table `$03:80FB`) : 1 octet de paramètre pour D4 D5 EA F1 F2 F3 F6 FA, 2 pour F4 F5 FB ; FF = branchement conditionnel (type + adresses 16 bits) ; fin = F8 ou FE. Format du fichier : `[PAUSE:3C]`, `<NOM_SAISI_1>`, `{A3}` pour un octet brut. Aller-retour vérifié sur les 535 entrées sans branchement. Les 23 entrées avec FB/FF (scripts 02 et 03) sont marquées BRUT et pas encore réinsérables.
  - Saut long (`outils/script/textes.asm`) : crochets sur `$03:8DC3`, `$8DE0`, `$8DFD` (`STA $07 ; JMP $8E18` des scripts 01 à 03). Si l'entrée commence par `FD`, code jamais utilisé par le jeu, `$07`-`$09` prend l'adresse longue qui suit. Texte français en banques `$32` et suivantes, routine en `$30:F000`. Les banques `$03` et `$10`-`$12` n'ont pas de place libre sûre.
  - Police : `9B`=( `9C`=) `9D`=« `9E`=» `9F`=; `7C`=+ `7E`=% `6E`=/ (`6E` retiré des réserves de la VWF : 60/70 tuiles). Les codes `A0` et plus sont inutilisables : le jeu les traite comme des kana voisés et dessine un dakuten dans la rangée du dessus.

**Lettre parasite devant les noms sous bsnes, checksum de la ROM** (`96fec7d`)

- Sous bsnes, un « Y » apparaissait parfois devant les noms de l'intro (« YGENZO WAKABAYASHI »), pas sous Mesen. Cause probable : quand le jeu envoyait des espaces seules ou en fin de ligne, la VWF les affichait sans effacer leurs colonnes, qui montraient alors ce qui traînait en mémoire. Mesen démarre avec une mémoire à zéro, ce qui cachait le défaut. Plus revu en 5 lancements sous bsnes, à surveiller sur la vraie console. (signalé et testé par Hiei- ; Claude)
- Le checksum de l'en-tête de la ROM est maintenant recalculé à chaque construction. La console ne le vérifie pas, mais certains linkers, menus de cartouche et émulateurs le signalent. (demandé par Hiei- ; Claude)
- *Technique* :
  - `vwf8.asm` : `jsr vb_prep` sur `V_CMAX` avant d'écrire le sous-paquet, pour que toutes les colonnes envoyées soient effacées.
  - `build_vwf.py` : somme 16 bits de la ROM (avec `$FFFF`/`$0000` provisoires) écrite en `$7FDE`, complément en `$7FDC`. La taille dans l'en-tête (`$0B`, 2 Mo) était déjà correcte.

**VWF simple 8×8 pour les dialogues, menus en police fixe** (`5ebd3fa`)

- Nouvelle VWF, plus simple : à chaque ligne de dialogue que le jeu écrit, elle dessine les lettres au pixel près dans une police 8×8 et n'envoie à l'écran que les tuiles touchées. Plus de balayage sur les grands menus : la saisie du nom est de nouveau rapide, et son redessin à la 6ᵉ lettre est rétabli. (décision de Hiei- ; Claude)
- Les menus (écran-titre, saisie du nom…) utilisent maintenant une police à largeur fixe, accents compris. (Claude)
- Police provisoire, « juste pour bosser » : lettres et accents repris de la police de dialogues de DBZ de Hiei-, chiffres, « ? » et « ! » repris de la police japonaise de CT4. Hiei- la remplacera plus tard. (Hiei- ; Claude)
- Le portrait du commentateur « ON AIR » disparaissait en match : la VWF écrivait dans des tuiles qui lui appartiennent. Elle n'utilise plus que des tuiles de caractères japonais inutiles en français. (signalé par Hiei- ; Claude)
- Plantage aléatoire au lancement sous Mesen-S : corrigé. (signalé par Hiei- ; Claude)
- Vérifié dans l'émulateur par Claude : intro, écran-titre, saisie du nom, avant-match et match. Le texte du commentateur est encore du japonais non traduit, d'où les lettres au hasard.

![Intro, avant-match et match avec la VWF 8×8](captures/vwf8_intro_match.png)

![Intro et saisie du nom en police fixe](captures/vwf8_intro_nom.png)

- *Technique* :
  - `outils/vwf/vwf8.asm` : `$03:8B4F` → `JML vwf_batch` (dessine les `$15` caractères de `$1116` à partir de `V_PIX`, nouvelle ligne si `$14` = 0 ou si `$0D` change, écrit un seul sous-paquet pour la rangée du bas, puis `JML $038BA3`). `$00:8141` → `JML vwf_nmi` (lit le mode menu/dialogue sur la tuile `$FF`, DMA canal 5 des tuiles en attente, 32 au plus par image, puis code d'origine). Variables en `$7F:8000`, tuiles en RAM en `$7F:9000`.
  - Les tuiles `$100`-`$17F` ne sont pas libres : elles font partie du bloc police chargé au démarrage (portrait ON AIR, ATH du match). Réserves de tuiles = codes inutilisés en français : POOLA hors match (71 tuiles : `26`-`32`, `3F`-`77`, `80`), POOLB en match (`$7E102C` = 1, 61 tuiles : `26`-`32`, `3F`-`6E`).
  - Plantage : la RAM de départ est aléatoire, et avec un `MAGIC` sur 8 bits le NMI pouvait croire le moteur initialisé (1 chance sur 256) et envoyer n'importe quoi. `MAGIC` passe à `$A85E` (16 bits).
  - `build_vwf.py` : tables INK8 / WID8 / POOLA / POOLB en `$31:8000`, police fixe des menus écrite dans la police de base (ROM `0x1E400`). Le `NOP` de `$06:8F60` est retiré. L'ancien moteur (`vwf.asm`) n'est plus assemblé et reste pour référence.
  - `blocs/police8_fr.bin` / `.bmp` : 256 codes × 8 octets d'encre.

**Saisie du nom : retouches, puis changement de méthode pour la VWF** (`cf49a64`)

- Le curseur démarre maintenant sur une case visible. La rangée du haut, collée au cadre, contient des signes sans moitié haute (« - », « . », « , »), entièrement visibles, au lieu de cases vides. (signalé par Hiei- ; Claude)
- À la 6ᵉ lettre, le jeu redessinait toute la grille, ce qui faisait un balayage visible avec la VWF. Ce redessin est supprimé, mais du coup l'ancienne case reste surlignée en même temps que « Fin ». (signalé par Hiei- ; Claude)
- En suspens : le haut des lettres du titre « Ton nom ? » disparaît quelques images à chaque saisie, parce que le jeu vide la rangée du dessus avant de renvoyer le texte. La solution sera peut-être de passer cet écran en police 8×8 sans VWF. (décision de Hiei-)
- **Changement de méthode (décision de Hiei-).** Le moteur VWF actuel reconvertit après coup tous les textes envoyés à l'écran. Il marche, mais il est lent dès que le jeu redessine de grandes fenêtres de menu : balayage visible sur la saisie du nom et sur l'écran de sauvegarde, et il faut corriger les écrans un par un. Il est mis de côté au profit d'une **VWF simple**, sur le modèle de celle de DBZ : branchée sur l'écriture de chaque caractère des dialogues (`$03:8BC0`), elle dessine la lettre et n'envoie que les tuiles modifiées. Les menus passeront en police à largeur fixe. (décision de Hiei- ; Claude)
- *Technique* :
  - `build_vwf.py` : rangée 0 de la grille = « - . , » ; l'appel `JSL $04D000` en `$06:8F60` (redessin de la grille avant de placer le curseur sur « Fin ») est remplacé par 4 `NOP`.
  - L'essai de crochet du curseur (`$06:8E77`) a été retiré.
  - Le moteur actuel (`outils/vwf/vwf.asm`) reste dans le dépôt pour référence, ainsi que tout ce qui sera repris : police VWF, largeurs, outils, écran-titre.

**Écran de saisie du nom en français, et correction de la relecture des tuiles** (`d64594b`)

- L'écran de saisie du nom est traduit. Le titre devient « Ton nom ? », et la grille contient les minuscules, les majuscules, les lettres accentuées, les chiffres, la ponctuation et une case « Fin ». La première rangée reste vide, parce que, collée au cadre, elle coupait le haut des lettres ; on peut y sélectionner une case pour insérer une espace. Le nom reste limité à 6 caractères, comme en japonais. (signalé par Hiei- ; Claude)
- Correction d'un bug du moteur VWF qui touchait tout le jeu : quand le moteur relisait l'écran pour récupérer des tuiles libres, toute sa carte était décalée d'une case. Il en résultait des lettres abîmées, des tuiles données à deux lettres à la fois et une barre noire au passage du curseur. Les autres écrans chargés en texte peuvent en avoir profité. (signalé par Hiei- ; Claude)
- Tout est vérifié dans l'émulateur par Claude : saisie de « abB », déplacement du curseur, cases intactes. (Claude)

![Saisie du nom : japonais, français avant, français après](captures/saisie_nom_jp_avant_apres.png)

- *Technique* :
  - Saisie du nom : table des codes en `$06:94B9`, 2 pages de 90 cases rangées colonne par colonne (index = colonne × 10 + rangée), case « Fin » en index `$57`. Limite de 6 caractères en `$06:8F05`, nom en `$7E9200`. Textes en `$01:C3FD` et suivants ; fenêtres en `$01:A470` (titre, et nom en colonne 17) et `$01:A47F` / `$01:A4AE` (grille, entrées rangée / colonne / pointeur). `build_vwf.py` écrit la grille (les deux pages identiques), les textes et les pointeurs.
  - Relecture de la tilemap (GC) : le premier mot lu par le DMA est l'ancien contenu du tampon de lecture VRAM, ce qui décalait `GCBUF` d'un mot. Le DMA lit maintenant `$802` octets et `gc` commence à `GCBUF+2`.
  - Grille trop gourmande : avec 2 blancs ou plus suivis d'un saut de colonne, la suite de texte se termine (`.brk`) au lieu de préparer toutes les colonnes vides (la grille épuisait le réservoir de tuiles). La relecture se fait dès qu'il reste moins de 128 tuiles libres (au lieu de 48). Les tuiles `$33`-`$3E` sont retirées du réservoir, car le jeu y recharge les chiffres. `MAGIC` = `$5E`.

**Ménage : « latin » devient « français », fichiers intermédiaires retirés** (`3123a64`)

- Les fichiers et les textes disent maintenant « français » au lieu de « latin » : `blocs/titre_logo_edit_fr.bmp`, `blocs/titre_soustitre_edit_fr.bmp`, et les captures du CHANGELOG. (demandé par Hiei- ; Claude)
- Les fichiers intermédiaires de l'extraction de l'écran-titre (tuiles, tilemaps, palette, rendus) sont retirés de `blocs/`. Les BMP éditables et `titre.py` les remplacent, et ils restent dans l'historique du dépôt. `blocs/titre_infos.txt` est réécrit et garde les adresses. (demandé par Hiei- ; Claude)
- *Technique* : `build_vwf.py` et `outils/titre/titre.py` lisent les nouveaux noms ; la ROM produite ne change pas.

## 10 décembre 2026

**Écran-titre : logo et sous-titre français réinsérés** (`1db6b29`)

- Le logo provisoire « CAPTAIN TSUBASA IV » et le sous-titre provisoire « LES RIVAUX PROFESSIONNELS » sont dans la ROM. Le dégradé du jeu passe dans les lettres du logo. Ce sont des versions provisoires pour les tests, à remplacer par les versions définitives de Hiei-. (demandé et validé par Hiei- ; Claude)
- Le logo a dû être refait avant d'être réinséré : le jeu ne sait retourner les tuiles qu'horizontalement, et la première version dépassait alors les 128 tuiles. Chaque lettre est maintenant calée sur une case de 16 px de large (8 px pour I et l'espace), avec contour et ombre : 86 tuiles. (Claude)
- La réinsertion est refaite à chaque lancement de `build_vwf.py` à partir des deux BMP français de `blocs/`. (Claude)

![Avant / après : l'écran-titre en jeu](captures/titre_reinsere_avant_apres.png)

- *Technique* : nouveau script `outils/titre/titre.py`.
  - Logo : tuiles 4bpp en ROM `0x176400` (128 au maximum ; tuile 0 = transparente, tuile 1 = ciel). Métatuiles 2×2 en `$1C:8000` + n × 4 (octet = tuile sur 7 bits, bit 7 = miroir horizontal), écrites dans les numéros `$5A0`-`$5D8` du logo d'origine puis `$914` et suivants (inutilisés par le jeu). Super-blocs du logo en `$1C:DEE0` (24 × [haut gauche, haut droite, bas gauche, bas droite], entrée = `$C000` + n° de métatuile, palette 6) ; 41 métatuiles utilisées.
  - Sous-titre : tuiles des sprites OAM 0 à 14 réécrites en ROM `0x13D460` + tuile × 32 ; les petits sprites 8×8 du dessus sont vidés.

**Sous-titre français provisoire « LES RIVAUX PROFESSIONNELS »** (`c9ea0be`)

- BMP provisoire `blocs/titre_soustitre_edit_fr.bmp`, en attendant le sous-titre définitif de Hiei-. (demandé par Hiei- ; Claude)

![En haut le sous-titre japonais, en bas le provisoire](captures/titre_soustitre_fr_provisoire.png)

- *Technique* : police pixel en majuscules de 4×9 dessinée à la main (une police réduite devenait illisible à cette taille), 116 px de large. Le texte tient dans la rangée des 9 sprites 16×16 (palette 2 des sprites : 7 et 6 pour le remplissage, 1 pour le contour, 2 pour le halo bleu) ; les petits sprites 8×8 du dessus ne sont pas utilisés.

**Logo français provisoire « CAPTAIN TSUBASA IV »** (`c7ef932`)

- BMP provisoire `blocs/titre_logo_edit_fr.bmp`, en attendant le logo définitif que Hiei- redessinera. Il occupe la même place que le logo japonais. Il n'est pas encore réinséré dans la ROM. (demandé par Hiei- ; Claude)

![En haut le logo japonais, en bas le provisoire français](captures/titre_logo_fr_provisoire.png)

- *Technique* : 244×56 px, 126 tuiles 8×8 sur les 128 du logo. Les lettres sont droites et sans ombre : en italique ou avec l'ombre, on dépassait les 128 tuiles, car un trait vertical se répète d'une tuile à l'autre alors qu'un trait penché ne se répète pas. Lettres en couleur 0 (transparentes, le dégradé passe dedans), contour en couleur 1, fond en couleur 2. Pistes pour la réinsertion : carte des métatuiles du logo en `$1C:C000`, définitions 2×2 en `$1C:8000` + n × 4.

**Écran-titre extrait, BMP éditables pour le logo et le sous-titre** (`99f460b`)

- L'écran-titre n'est pas compressé : ses graphismes sont copiés tels quels de la ROM. Il est extrait dans `blocs/` (tuiles, tilemaps, palette, rendu de chaque plan) avec toutes les adresses dans `blocs/titre_infos.txt`. (demandé par Hiei- ; Claude)
- Deux BMP en couleurs indexées, prêts à être redessinés : `titre_logo_edit.bmp` pour « Captain Tsubasa IV » et `titre_soustitre_edit.bmp` pour « Pro no Rival-tachi ». Les règles de dessin (couleurs, nombre de tuiles, zones affichées) sont dans `titre_infos.txt`. (demandé par Hiei- ; Claude)

![L'écran-titre décomposé : écran complet, logo, décor, sprites](captures/titre_couches.png)

![Les deux BMP à éditer (agrandis) : en jaune, le transparent du logo où passe le dégradé ; en magenta, les zones sans sprite](captures/titre_bmp_editables.png)

- *Technique* :
  - Mode 1. BG1 = logo (tuiles ROM `0x176400`-`0x1773FF`, VRAM `$6000`, palette 6, décalé de 6 lignes par le scroll) ; les lettres sont transparentes et laissent voir le dégradé du plan de derrière. BG2 = décor (ROM `0x16C800`, `0x150000`, `0x177400`, `0x155000` → VRAM `$2000`). Sprites (sous-titre, Tsubasa, ballon) : tuiles à partir de ROM `0x13D460` ; sous-titre = OAM 0 à 14, palette 2.
  - Les tilemaps ne sont pas en clair dans la ROM : `$03:ADE0` les construit en `$7E:7000` à partir de métatuiles 16×16.
  - Logo : 128 tuiles 8×8 au maximum, toutes utilisées par l'original. La réinjection (découpe, dédoublonnage avec les miroirs, nouvelles métatuiles) reste à écrire.

**Écran-titre : couleurs et position des choix** (`38fe134`)

- Les lettres des menus avaient un contour aux couleurs bizarres (« ALL STAR »). Corrigé : l'ombre des lettres prend maintenant la couleur du fond, comme les lettres d'origine du jeu. (signalé par Hiei- ; Claude)
- « KICK OFF » était coupé en haut parce que collé au cadre de la fenêtre : il est descendu d'une rangée. (signalé par Hiei- ; Claude)
- Menu à trois choix (quand une sauvegarde existe) : « CONTINUE » était coupé de la même façon. La fenêtre est agrandie d'une rangée et les choix sont espacés. Vérifié avec une sauvegarde fournie par Hiei-, curseur compris. (sauvegarde : Hiei- ; Claude)

![Avant / après : couleurs et position de « KICK OFF »](captures/titre_couleurs_avant_apres.png)

![Avant / après : menu à trois choix](captures/titre_3choix_avant_apres.png)

- *Technique* :
  - Couleurs : en mode menu, la conversion des tuiles (`p0 ^ ~p1`) rendait transparente l'ombre du glyphe (couleur 1), et le décor derrière apparaissait. Nouvelle conversion : plan 0 plein (fond = couleur 1), plan 1 = corps de la lettre (couleur 3), dans `refresh` et dans la passe 3 de `convert`.
  - Fenêtres de menu : table de pointeurs en `$01:A000` (2 octets par fenêtre ; `$60`/`$61` → `$01:AD65`, menu à 2 choix ; `$62` → `$01:AD74`, menu à 3 choix). Chaque fenêtre : 6 octets d'en-tête (dont hauteur d'effacement en +1 et hauteur du cadre en +5), le nombre de choix, puis rangée / colonne / pointeur pour chaque choix.
  - `build_vwf.py` : « KICK OFF » en rangée 2 (`0xAD6C`) ; menu à 3 choix en hauteur 7 (`0xAD75`, `0xAD79`) avec les choix en rangées 2, 4 et 6 (`0xAD7B`, `0xAD7F`, `0xAD83`).

**Correctif : lettres abîmées et menu de l'écran-titre** (`6b7804e`)

- Après une espace, certaines lettres s'affichaient mélangées à un morceau d'un texte précédent (le M de « JUN MISUGI », le n et le r de « De nouveaux rivaux »). Corrigé. (signalé par Hiei- ; Claude)
- Un grand blanc apparaissait au milieu de « nouveaux » pendant l'écriture. Corrigé. (signalé par Hiei- ; Claude)
- Le choix « KICK OFF » de l'écran-titre était illisible. Il s'affiche maintenant en VWF ; restent le haut des lettres coupé (même problème que les titres collés au cadre) et la couleur du contour du choix surligné. (signalé par Hiei- ; Claude)
- Tout est vérifié dans l'émulateur par Claude. (Claude)

![Avant / après : JUN MISUGI](captures/lettres_misugi_avant_apres.png)

![Avant / après : « De nouveaux rivaux », capturé pendant l'écriture](captures/lettres_rivaux_avant_apres.png)

![Avant / après : menu de l'écran-titre](captures/titre_kickoff_avant_apres.png)

- *Technique* :
  - Lettres abîmées : en reprenant une suite après une espace, le moteur rechargeait la colonne suivante (`loadcol`) même si elle n'avait jamais été dessinée ; il récupérait alors la tuile d'un ancien texte encore associée à cette case (`POSMAP`). Nouvelle variable `LASTCP` (`$7F:80A4`) = dernière colonne préparée : la colonne n'est reprise que si elle est ≤ `LASTCP`, sinon elle est préparée neuve (effacée).
  - Blanc dans « nouveaux » : un paquet envoyé tel quel vers un autre plan (VRAM `$5800`) levait `BREAK` et cassait la continuité du texte. `BREAK` n'est plus levé que si un sous-paquet vise la tilemap BG3 (`$7C00` et plus).
  - « KICK OFF » : le jeu surligne le choix par un paquet qui n'écrit que les octets hauts (`$02A0` bit 6), ce qui effaçait le bit 8 du numéro des tuiles VWF ≥ `$100`. Nouvelle routine `fixhi`, appelée par `vwf_main`, qui remet ce bit dans le paquet pour les cases VWF avant l'envoi.
  - Captures dans le dossier `captures/`.

**Correctif : portraits qui clignotaient pendant les dialogues** (`4b5b67c`)

- Partout où le texte s'écrit lettre par lettre (intro, scènes), le portrait et l'image devenaient noirs une image sur deux. Corrigé et vérifié dans l'émulateur sur toute l'intro. (signalé par Hiei- ; Claude)
- La piste d'un moteur trop lent pendant le retour vertical était fausse : les deux essais faits dans ce sens ont été retirés. (Claude)
![Intro corrigée : portrait affiché pendant l'écriture du nom](captures/portraits_corriges.png)

- *Technique* : le moteur VWF faisait ses DMA sur le canal 0, alors que le jeu utilise les canaux 0 et 1 en HDMA (fenêtres, réglées une seule fois en `$00:81F2`, `$420C` = `$02A1` = `$03`). Chaque DMA du moteur écrasait les registres `$4300`-`$4307` et cassait le HDMA. Le moteur passe sur le canal 5 (`$4350`, `$420B` = `$20`) ; les canaux 6 et 7 servent au jeu au démarrage (`$00:A12F`, `$00:A192`).

## 9 décembre 2026

**Police japonaise d'origine ajoutée** (`55fdbd2`)

- La police d'origine du jeu, `blocs/police_1E400.bin` et son aperçu `.bmp`, est maintenant dans le dépôt. (demandé par Hiei- ; Claude)
- *Technique* : ROM `0x1E400` (`$03:E400`), `0x1800` octets = 384 tuiles 8×8 2bpp, non compressée ; retirée du `.gitignore`.

**Dossier `scripts/` pour les textes à traduire** (`103cb37`)

- Nouveau dossier `scripts/` qui regroupera tous les textes à traduire ; `dictionnaire_jp.txt` y est déplacé. (demandé par Hiei- ; Claude)
- *Technique* : `dictionnaire_jp.txt` → `scripts/dictionnaire_jp.txt`, chemin mis à jour dans le README ; aucun outil ne lit ce fichier.

**Police VWF ajoutée au dépôt** (`3cb03d8`)

- La police VWF française est maintenant un fichier du projet : `blocs/police_vwf_fr.bin` (avec son aperçu `.bmp`) et `blocs/largeurs_vwf_fr.bin`. La police 8×8 de base `blocs/police_fr_1E400.bin` est ajoutée aussi. (demandé par Hiei- ; Claude)
- `build_vwf.py` lit ces fichiers : seule la ROM japonaise est nécessaire pour construire la ROM de test, qui reste identique octet pour octet. (Claude)
- *Technique* : police extraite de `$31:8000` de la ROM VWF : `0x3000` octets (512 glyphes × 24 octets, index = code CT4, +256 = moitié droite), puis 256 largeurs et 256 drapeaux `WIDE`. `.gitignore` : `blocs/` suivi sauf la police japonaise `police_1E400.*`.

**Source complète de la VWF** (`65aafa3`)

- Ajout de `outils/vwf/vwf_full.asm`, la source complète générée par `build_vwf.py` (moteur, police et tables), pour consultation. (demandé par Hiei- ; Claude)
- *Technique* : `vwf_full.asm` = `vwf.asm` précédé de `FONT` (`$31:8000`, glyphes 8×12 décalés de 4 lignes), `WIDTHS`, `WIDE`, `SLOTTILE`/`TILE2SLOT` et des constantes (`NSLOTS1`…).

## 8 décembre 2026

**Police à largeur variable (VWF) dans tout le jeu** (`15f1476`)

- Nouvelle police française à largeur variable (8×12, avec accents) : chaque lettre prend sa vraie largeur au lieu d'une case de 8 pixels. Elle s'applique partout : dialogues, menus, vestiaire, formation, commentaire et panneaux en match. (demandé par Hiei- : « VWF partout » ; Claude)
- Table de caractères française `outils/vwf/ct4_fr.tbl` : a-z, è é ê à ù â î ç ï û ô, A-Z, chiffres et ponctuation ; codes de contrôle inchangés. (Claude)
- Script `outils/vwf/build_vwf.py` qui construit une ROM de test avec quelques textes français (intro, vestiaire, formation, commentaire, panneau d'action) ; testé dans l'émulateur par Claude (captures montrées à Hiei-). (Claude)
- Restent à régler : titres collés au cadre coupés en haut, noms limités à 7 lettres dans la formation, petite police 8×8 sans accents, écran de saisie du nom. (Claude)
- *Technique* : ROM étendue à 2 Mo, code en `$30:8000`, glyphes en `$31:8000`. Crochets en `$00:8141` (paquet NMI), `$00:8459` (boucle principale), `$00:88A2` (code → tuile) et `$00:81B8` (file DMA). Les paquets de tilemap BG3 sont convertis en suites de texte, dessinées dans un réservoir de tuiles (01-32, 3F-6E, puis 33-3E, 6F-9A, 100-17F hors match), avec ramasse-miettes par relecture de la tilemap, rafraîchissement quand le jeu recharge sa police (tuile témoin 9E) et envoi en NMI limité par la ligne de balayage avec reprise. Variables en `$7F:8000`-`$FFFF`. Assembleur maison `outils/asm65816.py`.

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
