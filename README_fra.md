<!-- =============================================================================
ELECTRO-HOBBY-3D-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/ELECTRO_HOBBY_3D_BANNER.svg" alt="ELECTRO-HOBBY-3D-UPDATER banner" width="100%">
</p>

# <img src="images/brand/png/icon-64.png" alt="" width="40" height="40" align="absmiddle"> ELECTRO-HOBBY-3D-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | 🇫🇷 <b>Français</b> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### Une ligne de commande et une fenêtre pour les écosystèmes d'Electro Hobby 3D : choisir un système, télécharger et mettre à jour ses paquets avec l'outil de mise à jour que ce système possède déjà

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Stack-Python%203.10%2B-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/Languages-8-00E5FF.svg" alt="Languages">
  <img src="https://img.shields.io/badge/Version-0.2.5-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-4CAF50.svg" alt="Maturity">
</p>

---

**Vérification d'honnêteté - ce qui tourne aujourd'hui :** ceci est un répartiteur mince, pas une cinquième implémentation de la découverte des écosystèmes : il n'a aucune logique propre d'analyse de manifestes, d'installation ou de mise à jour. Quatre des écosystèmes ont leur propre outil de mise à jour, qui trouve ses projets par le manifeste `<écosystème>.project.json` de chaque dépôt ; cet outil installe les quatre comme dépendances épinglées et lance celui que tu choisis comme un processus séparé (`status` pour tous à la fois). Le routage et les commandes qu'il construit sont testés (291 tests réussissent, avec un exécuteur de processus simulé). `status --ecosystem all` a été exécuté pour de vrai sur une vraie copie de trois des écosystèmes et `install` une fois depuis un environnement propre (un projet cloné, construit, testé et promu par l'outil de mise à jour d'A.R.M.O.R.) ; le mainteneur a mis à jour de vrais programmes avec cet outil, sans trace de lesquels ; le passage à l'outil de mise à jour d'EH3D a été ajouté à partir des tests de celui-ci et n'a pas été exécuté par cet outil sur une vraie copie. TOOLS est l'exception : il n'a pas de paquet de mise à jour, un module de cet outil installe donc la dernière version publiée de ses dépôts après avoir vérifié ce que chaque version publie ; c'est testé avec des versions inventées, et aucun programme TOOLS n'a encore été installé ou mis à jour réellement avec lui.

---

> **État de la sûreté et de la sécurité :** il remplace des fichiers sur ta machine par les outils de mise à jour qu'il lance, donc il ne fait que ce que fait chacun d'eux, un projet à la fois et après une confirmation demandée par cet outil (`--yes` pour les scripts ; sans terminal, rien n'est lancé sans cette option). Il ne lance rien tout seul, ne met jamais à jour « tout à travers les écosystèmes » et ne pilote aucune machine. Chaque outil de mise à jour est épinglé sur un commit relu, jamais sur une branche mobile ; ce qu'une révision doit porter pour être installée relève de chaque outil, et par défaut les quatre outils épinglés n'installent que des révisions ou des versions publiées signées. Pour TOOLS, c'est cet outil qui télécharge depuis les versions publiées sur GitHub dans son propre dossier, jamais par-dessus une copie du code source, et il n'utilise un fichier que si son SHA-256 publié (et, pour le moniteur, la signature Ed25519) correspond.

## 📋 En un coup d'œil

| | |
|---|---|
| Version | `0.2.5` |
| Maturité | Fonctionnel |
| Technologie | Python 3.10+ / hydra-umc-updater / urtc-updater / eh3d-updater / armor-updater |
| Cible | Le PC de la personne qui l'utilise |
| Sur matériel réel | Sans objet : rien ici ne s'exécute sur du matériel |

**Aller à :** [Présentation](#-présentation) · [Architecture](#-architecture) · [Sécurité et protection](#-sécurité-et-protection) · [Interfaces](#-interfaces) · [Configuration](#-configuration) · [Démarrage rapide](#-démarrage-rapide) · [Tests](#-tests) · [Dépannage](#-dépannage) · [Structure du dépôt](#-structure-du-dépôt) · [Projets liés](#-projets-liés)

## 🚦 État du projet

Chaque ligne est une partie de ce dépôt et le feu dit où elle en est aujourd'hui. Elle est écrite d'après ce que le dépôt peut montrer (tests, compilations, exécutions), pas d'après ce qui est prévu.

🟢 Fait et vérifié · 🟡 Fonctionne, avec des limites connues · 🟠 À moitié fait ou pas encore vérifié · 🔴 Pas fait ou ne fonctionne pas

| Domaine | État | Ce que cela veut dire ici |
|---|---|---|
| Logiciel | 🟡 | Un répartiteur mince : il n'a aucune logique propre de découverte, d'installation ou de mise à jour et passe `--ecosystem hydra-umc\|urtc\|armor\|eh3d` à l'outil de mise à jour de chaque écosystème, qu'il installe comme dépendances épinglées. TOOLS est l'exception : un module de cet outil installe les versions publiées de ses dépôts. |
| Tests | 🟢 | 291 tests réussissent (`pytest`) contre un exécuteur de processus simulé ; six autres sont ignorés quand PySide6 n'est pas installé, et deux de plus hors de Windows. |
| Usage réel | 🟠 | `status` a tourné sur une vraie copie de trois des écosystèmes et `install` une fois depuis un environnement propre ; le mainteneur a mis à jour de vrais programmes avec lui, sans trace de lesquels. Aucune version de TOOLS n'a encore été installée avec cet outil. |
| Fenêtre | 🟡 | La fenêtre (une carte par écosystème, un journal, huit langues) ouvre l'outil de mise à jour propre à chaque écosystème ; ses textes et ses règles de threads sont testés, le reste seulement à la main. TOOLS n'a pas de fenêtre propre : sa carte installe ou met à jour ses programmes après confirmation. |
| Intégration | 🟠 | Le passage à l'outil de mise à jour d'EH3D a été ajouté à partir des tests de celui-ci et n'a pas été exécuté par ce répartiteur sur une vraie copie. |
| Sécurité | 🟡 | Chaque sous-outil est épinglé sur un commit relu, jamais sur une branche mobile ; chaque exécution est son propre processus avec une limite de temps ; par défaut les quatre outils épinglés n'installent que ce qui est signé, et il n'y a pas eu de revue indépendante. Les versions de TOOLS ne sont utilisées que si le SHA-256 correspond, et celle du moniteur aussi avec une signature valide ; la signature d'une version d'APK est exigée par défaut (`require_apk_signature`). |
| Matériel réel | 🟡 | Le mainteneur l'utilise sur son propre ordinateur avec ses vrais dépôts. |
| Documentation | 🟢 | README en huit langues, vérifié à chaque changement contre le manifeste et le journal des modifications. |

## 🎯 Présentation

* **Un outil, cinq écosystèmes :** [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC-UPDATER), [URTC](https://github.com/JuanenRac/URTC-UPDATER), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-UPDATER) et [EH3D](https://github.com/JuanenRac/EH3D-UPDATER) ont chacun leur propre outil de mise à jour, testé dans son propre dépôt. Ce projet n'en réimplémente rien : il installe les quatre comme dépendances et passe `--ecosystem hydra-umc|urtc|armor|eh3d` à celui qui convient.
* **La découverte reste dans chaque outil :** chaque écosystème trouve ses projets par le manifeste de chaque dépôt (`hydra-umc.project.json`, `urtc.project.json`, `armor.project.json`, `eh3d.project.json`), donc un nouveau dépôt apparaît dans son écosystème en ayant un manifeste et rien dans cet outil ne liste les projets. Le manifeste de cet outil, `electro-hobby-3d.project.json`, n'appartient à aucun des écosystèmes par conception.
* **Dépendances épinglées et relues :** `pyproject.toml` épingle chaque outil sur un commit relu, jamais sur un `main` mobile. `versions` montre la version installée de chacun et signale ceux qui sont en retard sur GitHub.
* **Un processus séparé à chaque fois :** chaque appel lance `python -m <module de cet écosystème> --cli ...` comme son propre interpréteur ; plusieurs programmes argparse pouvant chacun appeler `sys.exit()` se gêneraient dans un même processus. Chacun est lancé sans le dossier courant dans le chemin des modules (`-P` ; la même chose à la main avec Python 3.10) et, depuis la ligne de commande, dans ton dossier personnel : un module placé dans un espace de travail n'est donc pas exécuté à la place d'un programme de mise à jour.
* **Outils trouvés installés :** un autre paquet `<nom>-updater` du même mainteneur installé dans ce Python reçoit à l'exécution sa propre carte et sa valeur de `--ecosystem`, et se lance comme les autres . C'est désactivé tant qu'on ne le demande pas : `ELECTRO_HOBBY_3D_UPDATER_PLUGINS=1` ou `"plugins": true` dans le fichier de réglages l'active. Essayé uniquement avec des paquets inventés dans les tests.
* **Outils supplémentaires à toi :** il n'y en a aucun tant que tu ne les inscris pas dans `~/.electro_hobby_3d_updater_extras.json` (`ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` désigne un autre fichier) : `{"extras": [{"name": "example-updater", "enabled": false, "source": "D:/repositories/EXAMPLE-UPDATER", "commit": "<40>", "version": "1.0.0"}]}`. Une entrée reste désactivée tant que `enabled` n'est pas `true`. Avec `source` (un dossier qui contient son dépôt, ou une adresse `https://`), `commit` (un identifiant de commit complet) et `version`, `install-updaters` l'installe ; sans eux tu l'installes toi-même. `display_name`, `tags`, `accent` et `stripes` décrivent sa carte. La liste installe du code avec tes droits : n'y mets que ce en quoi tu as confiance. Essayé uniquement avec des outils inventés dans les tests.
* **TOOLS s'installe depuis les versions publiées :** `status`, `install` et `update` couvrent le moniteur GitHub Actions, son application Android et son application Wear OS. La version du moniteur est vérifiée (signature de `SHA256SUMS`, puis SHA-256) et mise à jour par son propre outil publié, qui demande avant de changer quoi que ce soit ; l'APK est vérifié et conservé, à installer à la main sur le téléphone ; une version qui ne publie rien d'installable (aujourd'hui celle de Wear OS) est montrée comme telle. Les programmes vont dans `~/ElectroHobby3D/tools`.
* **Une nouvelle version qui ne démarre pas n'est pas conservée :** le moniteur d'une version est démarré depuis le zip avant de toucher à quoi que ce soit (sa version et son aide, avec ses propres dossiers vides, sans serveur), puis de nouveau après le passage de son outil de mise à jour ; s'il ne démarre pas, ou si la mise à jour est coupée (panne de courant, fenêtre fermée), ce qui était installé est rétabli, aussitôt ou à l'exécution suivante. L'installation est d'abord copiée dans `.previous/` et la version en échec est déplacée dans `.failed/` : rien à toi n'est supprimé. `install-updaters` fait de même pour les quatre outils, en réinstallant le commit précédent. Un APK n'est pas exécuté sur cet ordinateur, il n'y a donc rien à démarrer : les anciens APK restent. **Signatures d'APK :** `SHA256SUMS.ed25519.sig` d'une version est toujours vérifié ; une version qui n'en a pas n'installe rien. `require_apk_signature` est activé par défaut ; désactivé, une telle version est acceptée avec un avertissement. Essayé seulement avec des versions fictives, pas sur du matériel réel.
* **Ce qui est gardé peut être remis en place :** `restore-backup --ecosystem tools <projet>` (`--list`, `--backup NOM`) remet une version antérieure d'un programme TOOLS et garde celle qui était là ; `clean-backups --ecosystem tools` (`--keep N`, `--dry-run`) supprime les copies plus anciennes. L'espace libre est vérifié avant de copier ou de décompresser le moniteur, ce qui est fait est noté dans `actions.log` dans le dossier des programmes (sans chemins, taille limitée), et la liste des releases demandée à GitHub est gardée quelques minutes, puis on demande seulement si elle a changé ; quand la limite horaire est atteinte, l'heure du prochain essai est indiquée.
* **`status --ecosystem all` :** lance les contrôles d'état des cinq écosystèmes en même temps, imprime chaque rapport en entier dans un ordre fixe et dit lesquels ont échoué sans s'arrêter au premier.
* **`install` et `update` exigent toujours un écosystème et un nom de projet :** il n'y a pas de « tout mettre à jour dans tous les écosystèmes », la même position que chaque outil.
* **Une fenêtre :** sans argument, une fenêtre Qt Quick montre une carte par écosystème et un journal, ouvre l'outil de mise à jour propre à chaque écosystème et lui demande son état, en huit langues. TOOLS n'a pas de fenêtre propre : sa carte installe ou met à jour ses programmes après confirmation.

### 📦 Sans GitHub (par défaut)

L'outil travaille avec les dépôts d'un dossier de cet ordinateur ou d'un partage réseau : `versions` et `pins` les lisent, et rien n'interroge GitHub.

* **`install-updaters`** installe chacun des quatre outils de mise à jour depuis son dépôt local, exactement au commit fixé par `pyproject.toml` (l'identifiant d'un commit désigne son contenu, c'est donc le code relu). Aucune autre dépendance n'est téléchargée, et un outil plus récent que son épingle est laissé tel quel sauf avec `--allow-downgrade`.
* Les projets **EH3D** sont installés par EH3D-UPDATER (0.1.3 ou plus) à partir de leurs releases signées dans son propre dossier ; `--workspace` ne lui est donc transmis que si tu le donnes.
* Les outils des trois autres écosystèmes ont leurs propres sources ; celui-ci ne fait que les lancer. Rien de ceci n'a encore été exécuté en vrai : c'est couvert par des tests.
* Les versions de **TOOLS** suivent aussi `update_source` : avec `local` elles sont lues dans `<local_root>/<repository>/dist/release-X.Y.Z/` (ou `<local_root>/<repository>/release-X.Y.Z/`), avec `github` sur GitHub, et sont vérifiées de la même façon ; un dossier local ne dit pas si une version est préliminaire. `status --offline` ne demande rien. Un dossier local absent, ou sans aucun dossier de release, est un échec qui dit où l'on a cherché (et non « aucune version publiée ») ; un dossier `release-X.Y.Z-github` est lu aussi lorsqu'il n'y a pas le dossier sans suffixe.

Réglages dans `~/.electro_hobby_3d_updater_settings.json` : `update_source` (`local`, par défaut, ou `github`) et `local_root` (par défaut le dossier qui contient celui-ci) ; `ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE` et `ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT` l'emportent. Un miroir défini par `source_base_url` reste utilisé.

```bash
pip install -e . --no-deps
electro-hobby-3d-updater install-updaters --dry-run
electro-hobby-3d-updater install-updaters
electro-hobby-3d-updater versions
electro-hobby-3d-updater status --ecosystem eh3d
```

## 🧩 Rôle dans Electro Hobby 3D

ELECTRO-HOBBY-3D-UPDATER est la cinquième pièce de la famille des outils de mise à jour d'Electro Hobby 3D et se place au-dessus des écosystèmes : il enveloppe les quatre autres au lieu d'en remplacer un. C'est le seul endroit où une personne qui travaille avec plus d'un écosystème peut les voir tous et choisir celui à mettre à jour.

## 🏛️ Architecture

<p align="center">
  <img src="images/architecture.svg" alt="Architecture de ELECTRO-HOBBY-3D-UPDATER : qui l'utilise, ce qu'il contient et de quoi il dépend" width="100%">
</p>

Comment les parties de ce dépôt s'articulent : qui l'utilise, ce qu'il contient et de quoi il dépend. L'image est dessinée à partir de `docs/architecture.json` et vérifiée par rapport au code.

## 🔒 Sécurité et protection

| Menace | Défense |
|---|---|
| Un `main` mobile ou compromis d'un outil de mise à jour qui atteint celui-ci | chaque outil est épinglé dans `pyproject.toml` sur un commit relu, jamais sur une branche ; pour passer à un plus récent, on le relit d'abord et on change l'épinglage ici |
| Un outil qui perturbe un autre | chaque appel lance l'outil comme son propre processus d'interpréteur (`python -m <module> --cli ...`), jamais importé dans celui-ci, donc aucun ne peut changer les arguments, l'état ou la sortie d'un autre |
| Un outil qui se bloque (une invite git qui attend un identifiant, un réseau mort) | une limite de temps à chaque exécution : 900 s pour `status` et 7200 s pour `install` et `update`, modifiable avec `--timeout-seconds` (0 veut dire sans limite) |
| Un changement de masse non désiré | `install` et `update` prennent exactement un écosystème et un nom de projet et refusent `--ecosystem all` ; cet outil demande confirmation avant de lancer l'outil de mise à jour (`--yes` pour s'en passer), et sans terminal il ne lance rien sans `--yes` |
| Regarder le mauvais dossier | l'espace de travail est toujours transmis explicitement (par défaut le dossier parent de cet outil), car sinon un outil installé chercherait sous l'environnement virtuel de celui-ci et ne trouverait rien en silence |
| Un commit d'origine inconnue | laissé à chaque outil : par défaut les quatre outils épinglés n'installent que des révisions ou des versions publiées signées |
| L'échec d'un écosystème qui cache les autres | `status --ecosystem all` les lance tous, imprime chaque rapport et nomme ceux qui ont échoué |
| Une version de TOOLS altérée ou qui ne correspond pas | le moniteur exige une signature Ed25519 valide de `SHA256SUMS` contre la clé fixée ici et des sommes SHA-256 qui correspondent ; l'APK exige un SHA-256 qui correspond, une signature juste, qui ne peut manquer que si `require_apk_signature` est désactivé ; sinon rien n'est installé |

**Ce qui n'est pas défendu :** cet outil exécute ce que fait chaque outil de mise à jour, avec tes droits, y compris le script de construction du projet que tu installes ; l'outil d'A.R.M.O.R. casse encore sa propre installation quand il se met à jour lui-même, mets donc ARMOR-UPDATER à jour à la main ; et l'outil n'a pas eu de revue indépendante. Signale une vulnérabilité en privé (voir [SECURITY.md](SECURITY.md)). L'APK n'est fiable qu'autant que la version qui le publie avec sa somme de contrôle.

## 🔌 Interfaces

| Interface | Ce que c'est | Où |
|---|---|---|
| Ligne de commande | `electro-hobby-3d-updater` avec `status`, `install`, `update` et `versions` ; pour EH3D aussi `check`, `restore-backup`, `clean-backups`, `signature` et `source` (avec `--ecosystem eh3d` ; `check` sort avec 10 quand quelque chose peut être mis à jour) ; `--version` ; `install` et `update` demandent d'abord (`--yes` supprime la question) ; codes de sortie 0, 1 (une exécution a échoué ou dépassé le temps, la réponse a été non, ou `versions`/`pins` n'a pas pu vérifier quelque chose), 2 (`versions`/`pins` : quelque chose est en retard), 64 (mauvais usage, ou une confirmation était nécessaire et il n'y a pas de terminal) et 130 (Ctrl+C) | `main.py` Pour `tools`, `install` et `update` prennent le nom du dépôt ; `--preview` ne change rien. |
| Fenêtre | sans argument, ouvre une fenêtre Qt Quick (une carte par écosystème et un journal) ; demande l'extra facultatif `PySide6` | `qt_gui.py`, `qml/Main.qml` TOOLS n'a pas de fenêtre propre : sa carte installe ou met à jour ses programmes après confirmation. |
| Vers chaque outil | un processus séparé : `python -m <hydra_umc_updater.main, urtc_updater.main, armor_updater.main ou eh3d_updater.main> --cli <action> [projet] --workspace <dossier>` | `ecosystems.py` Pour TOOLS : `python -m electro_hobby_3d_updater.tools_ecosystem`. |
| GitHub | `versions` lit le `pyproject.toml` du dépôt de chaque outil sur `main` pour comparer les versions ; rien d'autre | `main.py` Pour TOOLS, avec `github`, il lit les versions publiées de chaque dépôt et télécharge leurs fichiers. |

## ⚙️ Configuration

Rien n'est à configurer ; les options de la ligne de commande sont toute la configuration, et tout le reste appartient à chaque outil de mise à jour.

| Option | Défaut | Plage | Ce qu'elle fait |
|---|---|---|---|
| `--ecosystem` | aucun | `hydra-umc`, `urtc`, `armor`, `eh3d` ou `tools`, ou celui d'un outil trouvé installé ; `all` seulement pour `status` | quel outil fait le travail |
| `--workspace` | le dossier parent de cet outil | un dossier | l'espace de travail que chaque outil parcourt (toujours transmis) |
| `tools_folder` dans le fichier de réglages / `ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER` / `--workspace` | `~/ElectroHobby3D/tools` | un dossier | où les programmes TOOLS sont installés |
| `require_apk_signature` dans le fichier de réglages / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE` | activé | activé ou désactivé ; seul un non clair (0, false, no, off) le désactive | une version d'APK sans signature de `SHA256SUMS` n'installe rien |
| `require_apk_certificate` dans le fichier de réglages / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE` | activé | activé ou désactivé ; seul un non clair (0, false, no, off) le désactive | un APK qui ne déclare pas le certificat des versions n'installe rien (la signature elle-même est vérifiée par le téléphone) |
| `apk_certificate_sha256` dans le fichier de réglages / `ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256` | le certificat des versions | une empreinte SHA-256 | un autre certificat à exiger, pour le jour où la clé change |
| `start_timeout_seconds` dans le fichier de réglages | 60 | secondes, plus de 0 et moins de 3600 | le temps qu'un nouveau moniteur peut mettre à répondre à la vérification de démarrage |
| `--offline` (`status`, `versions`) | désactivé | activé ou désactivé | sauter le contrôle de GitHub |
| `plugins` dans le fichier de réglages / `ELECTRO_HOBBY_3D_UPDATER_PLUGINS` | désactivé | activé ou désactivé ; seulement un oui clair (1, true, yes, on) dans la variable, ou `true` dans le fichier | si les autres outils trouvés installés sont ajoutés |
| `~/.electro_hobby_3d_updater_extras.json` / `ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` | pas de fichier : rien de plus | un fichier JSON avec une liste `extras` ; chaque entrée désactivée sauf si `enabled` vaut `true` | tes propres outils supplémentaires |
| `source_base_url` dans `~/.electro_hobby_3d_updater_settings.json` / `ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE` | les dépôts locaux | une adresse `https://` ou un dossier de cet ordinateur | d'où `versions` lit le `pyproject.toml` de chaque outil de mise à jour (`<base>/<dépôt>/main/pyproject.toml`, ou `<dossier>/<dépôt>/pyproject.toml`), pour un miroir ; toute autre valeur n'est pas utilisée. Les dépendances épinglées sont récupérées par git, donc `git config url.<miroir>.insteadOf https://github.com/` les envoie aussi vers un miroir, et le commit épinglé doit toujours correspondre |
| `--timeout-seconds` | 900 pour `status`, 7200 pour `install` et `update` | un nombre de secondes ; 0 ou moins veut dire sans limite | arrêter un outil qui n'a pas fini |
| les épinglages | quatre commits dans `pyproject.toml` | un commit relu de chaque outil | quel code d'outil est installé ; changé seulement après relecture d'un plus récent |

Les épinglages de cette version sont HYDRA-UMC-UPDATER 0.6.4, URTC-UPDATER 0.4.1, ARMOR-UPDATER 0.3.1 et EH3D-UPDATER 0.1.8.

## 🚀 Démarrage rapide

Il faut Python 3.10 ou plus récent ; la fenêtre demande aussi PySide6.

```bash
build.bat                                   # ./build.sh on Linux: a venv and an editable install (pulls the four pinned updaters)
pip install -e ".[dev]"                     # the same by hand; add ".[gui]" for the window
python -m pytest tests -q
electro-hobby-3d-updater status --ecosystem all
electro-hobby-3d-updater versions
electro-hobby-3d-updater install --ecosystem urtc URTC-TESTER
electro-hobby-3d-updater update  --ecosystem hydra-umc HYDRA-UMC-SERVER
electro-hobby-3d-updater status  --ecosystem tools
electro-hobby-3d-updater install --ecosystem tools TOOLS-GITHUB-ACTIONS-MONITOR
```

`run.bat` / `run.sh` sans argument ouvrent la fenêtre. `install` et `update` demandent un écosystème et un nom de projet, écrit comme le déclare le manifeste de cet écosystème.

## 🧪 Tests

La suite compte 291 tests qui réussissent (`pytest tests`), et six autres qui sont ignorés quand PySide6 n'est pas installé, et deux de plus hors de Windows. Ils tournent contre un exécuteur de processus simulé, sans réseau ni vrai sous-processus, et couvrent : le registre a les cinq écosystèmes dans l'ordre, un outil trouvé installé est ajouté sans être importé (seulement sur demande), de même qu'un extra de ta liste une fois activé, et celui qui dit ne pas avoir de version publiée est annoncé avant d'être lancé ; `status` lance le bon module et transmet `--offline` ; `status --ecosystem all` lance chaque écosystème une fois, les imprime dans l'ordre, les lance en même temps et ne s'arrête jamais au premier échec ; `install` et `update` exigent un écosystème et un projet et rejettent `all` ; un outil qui échoue transmet son propre code de sortie ; l'espace de travail est par défaut le dossier parent ; `versions` indique les versions installées, signale un outil en retard et ne contacte jamais GitHub avec `--offline` ; un outil qui se bloque est arrêté avec un message clair et un délai de zéro veut dire sans limite ; et les textes de la fenêtre existent dans les huit langues. La CI exécute `python tools/ci_validate.py` (manifeste, version, journal des modifications et parité des README) puis `python tools/build_test.py`, qui compile chaque source et exécute la suite. La CI exécute aussi la suite sous Python 3.10 et 3.13, la plus ancienne et la plus récente que le paquet promet, et un test de `tools/` vérifie que le code se lit toujours avec la grammaire de la plus ancienne. Les tests de TOOLS utilisent des versions inventées et couvrent les vérifications de signature et de sommes, les zip dangereux, l'installation, la mise à jour, l'aperçu et le refus d'installer sur une copie du code source.

## 🏗️ Compilation et publication

La version se trouve dans `pyproject.toml`, dans `electro-hobby-3d.project.json` et dans le paquet, et chaque version a son entrée dans [CHANGELOG.md](CHANGELOG.md). `build.sh` / `build.bat` créent un environnement virtuel, installent cet outil avec ses quatre outils de mise à jour épinglés et le vérifient par compilation ; `build-test.sh` / `build-test.bat` font de même puis exécutent la suite ; `test.sh` / `test.bat` n'exécutent que les tests, chacun dans un panneau en direct, et aucun ne change la version. Les versions sont publiées sur GitHub ; l'outil s'installe depuis ce dépôt et n'est pas sur PyPI.

## 🩺 Dépannage

| Symptôme | Que faire |
|---|---|
| Un écosystème ne signale aucun projet | L'outil de mise à jour parcourt l'espace de travail à la recherche de dossiers voisins avec son manifeste ; passe `--workspace` avec le dossier qui contient les dépôts. |
| `versions` dit qu'un outil est EN RETARD (code de sortie 2) | Les épinglages sont voulus : relis le commit plus récent de cet outil, mets-le dans `pyproject.toml`, monte la version de cet outil et réinstalle. |
| La fenêtre ne s'ouvre pas | Elle demande PySide6 : `pip install -e ".[gui]"` ; la ligne de commande marche sans. |
| Un outil a tourné trop longtemps | Il a été arrêté à la limite (900 s pour `status`, 7200 s pour `install` et `update`) ; un `install` ou `update` peut être resté à moitié, lance d'abord `status` ; relève-la avec `--timeout-seconds`, ou 0 pour aucune limite. |
| ARMOR-UPDATER casse après s'être mis à jour lui-même | Son installation éditable pointe vers son dossier de préparation : mets ARMOR-UPDATER à jour à la main et relance `build.bat` / `build.sh`. |

## 📂 Structure du dépôt

<p align="center">
  <img src="images/repository-structure.svg" alt="Structure du dépôt ELECTRO-HOBBY-3D-UPDATER" width="100%">
</p>

<details>
<summary>Version texte de l'arborescence</summary>

```text
ELECTRO-HOBBY-3D-UPDATER/
├── src/electro_hobby_3d_updater/
│   ├── ecosystems.py                            le seul endroit qui nomme les écosystèmes
│   ├── plugins.py                               les autres outils trouvés installés
│   ├── extras.py                                les outils supplémentaires inscrits par chacun
│   ├── main.py                                  la ligne de commande, le routage et les versions
│   ├── children.py                              comment le texte des programmes de mise à jour est écrit et lu
│   ├── local.py                                 sans GitHub : la source locale et install-updaters
│   ├── tools_ecosystem.py                       TOOLS : vérifie, installe et met à jour ses versions
│   ├── rollback.py                              vérification de démarrage d'une nouvelle version et retour en arrière
│   ├── qt_gui.py qml/                           la fenêtre Qt Quick et son QML
│   ├── i18n.py                                  les mots de la fenêtre en huit langues
│   └── assets/                                  l'icône du programme
├── tests/                                       le routage contre un exécuteur de processus simulé
├── docs/                                        les données des images d'Architecture et de Structure
├── tools/                                       CI, construction, README et images
├── images/                                      bannière et images d'Architecture et de Structure du dépôt
├── .github/                                     workflows de CI et de publication, modèles d'issues et de pull requests
├── build.sh build.bat                           venv, installation éditable et contrôle dans un panneau en direct
├── build-test.sh build-test.bat                 pareil, puis la vraie suite de tests
├── run.sh run.bat                               ouvre la fenêtre, ou la ligne de commande avec arguments
├── bump*.py                                     les scripts qui montent la version
├── electro-hobby-3d.project.json                le manifeste : version, rôle et maturité
├── pyproject.toml                               le paquet et les quatre outils épinglés
├── CHANGELOG.md                                 ce qui a changé dans chaque version
├── AGENTS.md                                    les règles pour qui modifie le dépôt
├── SECURITY.md SUPPORT.md                       signaler une vulnérabilité et poser des questions
└── CONTRIBUTING.md CODE_OF_CONDUCT.md LICENSE   contribuer, code de conduite et licence
```

</details>

## 🗺️ Feuille de route et limites connues

**Limites connues aujourd'hui**

* le mainteneur a mis à jour de vrais programmes avec cet outil, sans trace de lesquels ; un seul `install` est consigné ; `status` a tourné sur une vraie copie de trois écosystèmes.
* Aucun programme TOOLS n'a encore été installé ou mis à jour réellement avec cet outil, et la fenêtre de ce changement n'a été chargée que sans écran.
* Le passage à EH3D-UPDATER n'a pas été exécuté par cet outil sur une vraie copie.
* Il n'y a pas de « tout mettre à jour dans tous les écosystèmes », par conception.
* Savoir si un commit doit être signé relève de chaque outil, et l'outil d'A.R.M.O.R. casse sa propre installation quand il se met à jour lui-même.
* L'outil n'a pas eu de revue indépendante et n'est pas sur PyPI.

**Ensuite**

* Exécuter `status`, `install` et `update` des projets EH3D par cet outil sur une vraie copie.
* Déplacer les épinglages vers des commits relus plus récents des quatre outils au fil de leurs versions.
* Exécuter `update` pour de vrai sur un écosystème et noter ce qui apparaît.

## 🌍 Langues

Le README et les textes existent en anglais, espagnol, français, italien, allemand, chinois, japonais et portugais européen.

## 🔗 Projets liés

Cet outil est la cinquième pièce de la famille des outils de mise à jour de JuanenRac (Electro Hobby 3D) ; il enveloppe les quatre autres au lieu d'en remplacer un :

* [HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER) : détecte, installe et met à jour les dépôts de HYDRA-UMC
* [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER) : détecte, installe et met à jour les dépôts d'URTC
* [ARMOR-UPDATER](https://github.com/JuanenRac/ARMOR-UPDATER) : détecte, installe et met à jour les dépôts d'A.R.M.O.R.
* [EH3D-UPDATER](https://github.com/JuanenRac/EH3D-UPDATER) : détecte, installe et met à jour les dépôts d'EH3D
* [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC), [URTC](https://github.com/JuanenRac/URTC), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-COMMON), [EH3D](https://github.com/JuanenRac/EH3D-DOCS) : les quatre écosystèmes dotés de leur propre outil

## 📚 Documentation

* [Journal des modifications](CHANGELOG.md) : chaque version, ce qui a changé et ce qui a été trouvé.
* [Périmètre](docs/SCOPE.md): à quoi sert le programme, ce qu'il ne fera pas et ce qu'il ne décide jamais.
* [Exigences](docs/REQUIREMENTS.md): le registre des capacités, l'état de chacune et le test qui la montre.
* [État](docs/STATUS.md): ce qui existe, ce qui manque et ce qui reste ouvert.
* [Modèle de menaces](docs/THREAT_MODEL.md) : ce que le programme protège, ce dont il se méfie et ce qui reste ouvert.
* [Pas encore](docs/NOT_YET.md): de bonnes idées laissées de côté dans cette version.
* [Règles pour modifier le dépôt](AGENTS.md): les règles pour qui modifie le dépôt.
* [Contribuer](CONTRIBUTING.md), [Politique de sécurité](SECURITY.md) et [Assistance](SUPPORT.md).
* La documentation de l'outil de mise à jour propre à chaque écosystème vit dans son dépôt (voir Projets liés).

## 🤝 Contribuer et communauté

* Avant une pull request, exécute `python -m pytest tests -q` et `python tools/ci_validate.py` : les deux doivent réussir. Voir [CONTRIBUTING.md](CONTRIBUTING.md) et le [code de conduite](CODE_OF_CONDUCT.md).
* Le README existe en huit langues : une modification du texte se fait dans les huit fichiers, et les deux images sont dessinées à partir de `docs/architecture.json` et `docs/structure.json` par `tools/make_architecture.py` et `tools/make_structure.py`.
* Cet outil doit rester un répartiteur : la logique qui découvre, installe ou met à jour appartient à l'outil de l'écosystème, pas à celui-ci, et un nouvel écosystème est un changement d'une ligne dans `ecosystems.py`.
* Signalez une vulnérabilité en privé : [SECURITY.md](SECURITY.md). Questions, idées et rapports : electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTEUR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENCE

Logiciel : GPL-3.0-or-later. Voir [LICENSE](LICENSE). Les conceptions matérielles de la suite utilisent la CERN OHL-S.
