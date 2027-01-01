<!-- =============================================================================
ELECTRO-HOBBY-3D-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/ELECTRO_HOBBY_3D_BANNER.svg" alt="ELECTRO-HOBBY-3D-UPDATER banner" width="100%">
</p>

# <img src="images/brand/png/icon-64.png" alt="" width="40" height="40" align="absmiddle"> ELECTRO-HOBBY-3D-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | 🇩🇪 <b>Deutsch</b> | <a href="README_zho.md">🇨🇳 中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### Eine Kommandozeile und ein Fenster für die Electro-Hobby-3D-Ökosysteme: ein System wählen, seine Pakete mit dem Updater herunterladen und aktualisieren, den dieses System schon hat

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Stack-Python%203.10%2B-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/Languages-8-00E5FF.svg" alt="Languages">
  <img src="https://img.shields.io/badge/Version-0.2.5-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-4CAF50.svg" alt="Maturity">
</p>

---

**Ehrlichkeitscheck - was heute tatsächlich läuft:** dies ist ein dünner Dispatcher, keine fünfte Implementierung der Ökosystem-Erkennung: Er enthält keine eigene Logik zum Lesen von Manifesten, zum Installieren oder Aktualisieren. Vier der Ökosysteme haben einen eigenen Updater, der seine Projekte über das Manifest `<Ökosystem>.project.json` jedes Repositorys findet; dieses Werkzeug installiert die vier als festgelegte Abhängigkeiten und führt den gewählten als eigenen Prozess aus (`status` für alle gleichzeitig). Das Weiterreichen und die Befehle, die es baut, sind getestet (291 Tests bestehen, mit einem simulierten Prozess-Runner). `status --ecosystem all` wurde echt gegen einen echten Checkout von drei der Ökosysteme ausgeführt und `install` einmal aus einer sauberen Umgebung (ein Projekt vom A.R.M.O.R.-Updater geklont, gebaut, getestet und übernommen); der Betreuer hat damit echte Programme aktualisiert, ohne Aufzeichnung welche; die Übergabe an den EH3D-Updater wurde anhand von dessen eigenen Tests ergänzt und über dieses Werkzeug noch nicht gegen einen echten Checkout ausgeführt. TOOLS ist die Ausnahme: Es hat kein Updater-Paket, deshalb installiert ein Modul dieses Werkzeugs die neueste Release seiner Repositorys, nachdem geprüft wurde, was jede Release veröffentlicht; das ist mit erfundenen Releases getestet, und noch kein TOOLS-Programm wurde damit wirklich installiert oder aktualisiert.

---

> **Stand von Sicherheit und IT-Sicherheit:** es ersetzt Dateien auf deinem Rechner über die Updater, die es ausführt, und tut daher nur, was jeder von ihnen tut, ein Projekt nach dem anderen und nach einer Bestätigung, die dieses Werkzeug verlangt (`--yes` für Skripte; ohne Terminal wird ohne diese Option nichts ausgeführt). Es führt nichts von selbst aus, aktualisiert nie „alles über die Ökosysteme hinweg“ und steuert keine Maschine. Jeder Updater ist auf einen geprüften Commit festgelegt, nie auf einen beweglichen Branch; was eine Revision tragen muss, um installiert zu werden, regelt jeder Updater selbst, und standardmäßig installieren die vier festgelegten nur signierte Revisionen oder signierte Releases. Bei TOOLS lädt dieses Werkzeug selbst aus GitHub-Releases in einen eigenen Ordner, nie über eine Quellcode-Kopie, und verwendet eine Datei nur, wenn ihre veröffentlichte SHA-256 (und beim Monitor die Ed25519-Signatur) passt.

## 📋 Auf einen Blick

| | |
|---|---|
| Version | `0.2.5` |
| Reifegrad | Funktionsfähig |
| Technik | Python 3.10+ / hydra-umc-updater / urtc-updater / eh3d-updater / armor-updater |
| Ziel | Der PC der Person, die es benutzt |
| Auf echter Hardware | Nicht zutreffend: nichts hiervon läuft auf Hardware |

**Springe zu:** [Überblick](#-überblick) · [Architektur](#-architektur) · [Sicherheit und Schutz](#-sicherheit-und-schutz) · [Schnittstellen](#-schnittstellen) · [Konfiguration](#-konfiguration) · [Schnellstart](#-schnellstart) · [Tests](#-tests) · [Fehlerbehebung](#-fehlerbehebung) · [Struktur des Repositorys](#-struktur-des-repositorys) · [Verwandte Projekte](#-verwandte-projekte)

## 🚦 Projektstatus

Jede Zeile ist ein Teil dieses Repositorys, und die Ampel sagt, wie weit er heute ist. Sie beruht auf dem, was das Repository zeigen kann (Tests, Builds, Läufe), nicht auf dem, was geplant ist.

🟢 Fertig und überprüft · 🟡 Funktioniert, mit bekannten Grenzen · 🟠 Teilweise fertig oder noch nicht überprüft · 🔴 Nicht gemacht oder funktioniert nicht

| Bereich | Stand | Was das hier bedeutet |
|---|---|---|
| Software | 🟡 | Ein dünner Dispatcher: Er hat keine eigene Erkennungs-, Installations- oder Aktualisierungslogik und reicht `--ecosystem hydra-umc\|urtc\|armor\|eh3d` an den Updater des jeweiligen Ökosystems weiter, den er als festgelegte Abhängigkeiten installiert. TOOLS ist die Ausnahme: Ein Modul dieses Werkzeugs installiert die Releases seiner Repositorys. |
| Tests | 🟢 | 291 Tests bestehen (`pytest`) gegen einen simulierten Prozess-Runner; sechs weitere werden übersprungen, wenn PySide6 nicht installiert ist, und zwei weitere außerhalb von Windows. |
| Echter Einsatz | 🟠 | `status` lief gegen einen echten Checkout von drei der Ökosysteme und `install` einmal aus einer sauberen Umgebung; der Betreuer hat damit echte Programme aktualisiert, ohne Aufzeichnung welche. Noch keine TOOLS-Release wurde mit diesem Werkzeug installiert. |
| Fenster | 🟡 | Das Fenster (eine Karte je Ökosystem, ein Protokoll, acht Sprachen) öffnet den eigenen Updater jedes Ökosystems; seine Texte und seine Thread-Regeln sind getestet, der Rest nur von Hand. TOOLS hat kein eigenes Fenster: Seine Karte installiert oder aktualisiert seine Programme nach einer Bestätigung. |
| Integration | 🟠 | Die Übergabe an den EH3D-Updater wurde anhand von dessen eigenen Tests ergänzt und über diesen Dispatcher noch nicht gegen einen echten Checkout ausgeführt. |
| Sicherheit | 🟡 | Jeder Unter-Updater ist auf einen geprüften Commit festgelegt, nie auf einen beweglichen Branch; jeder Lauf ist ein eigener Prozess mit Zeitlimit; standardmäßig installieren die vier festgelegten Updater nur Signiertes, und es gab keine unabhängige Prüfung. TOOLS-Releases werden nur mit passender SHA-256 verwendet, die des Monitors zusätzlich nur mit gültiger Signatur; die Signatur einer APK-Release wird standardmäßig verlangt (`require_apk_signature`). |
| Echte Hardware | 🟡 | Der Betreuer setzt es auf seinem eigenen Rechner mit seinen echten Repositories ein. |
| Dokumentation | 🟢 | README in acht Sprachen, bei jeder Änderung gegen Manifest und Änderungsprotokoll geprüft. |

## 🎯 Überblick

* **Ein Werkzeug, fünf Ökosysteme:** [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC-UPDATER), [URTC](https://github.com/JuanenRac/URTC-UPDATER), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-UPDATER) und [EH3D](https://github.com/JuanenRac/EH3D-UPDATER) haben jeweils ihren eigenen Updater, getestet in seinem eigenen Repository. Dieses Projekt implementiert nichts davon neu: Es installiert alle vier als Abhängigkeiten und reicht `--ecosystem hydra-umc|urtc|armor|eh3d` an den passenden weiter.
* **Die Erkennung bleibt bei jedem Updater:** Jedes Ökosystem findet seine Projekte über das Manifest jedes Repositorys (`hydra-umc.project.json`, `urtc.project.json`, `armor.project.json`, `eh3d.project.json`); ein neues Repository erscheint also in seinem Ökosystem dadurch, dass es ein Manifest hat, und nichts in diesem Werkzeug listet die Projekte auf. Das eigene Manifest dieses Werkzeugs, `electro-hobby-3d.project.json`, gehört absichtlich zu keinem der Ökosysteme.
* **Festgelegte, geprüfte Abhängigkeiten:** `pyproject.toml` legt jeden Updater auf einen geprüften Commit fest, nie auf ein bewegliches `main`. `versions` zeigt die installierte Version jedes einzelnen und markiert die, die hinter GitHub zurückliegen.
* **Jedes Mal ein eigener Prozess:** Jeder Aufruf führt `python -m <Modul dieses Ökosystems> --cli ...` als eigenen Interpreter aus; mehrere argparse-Programme, die jeweils `sys.exit()` aufrufen können, würden sich in einem Prozess gegenseitig stören. Jeder wird ohne den aktuellen Ordner im Modulpfad gestartet (`-P`; unter Python 3.10 von Hand nachgebildet) und von der Befehlszeile aus in deinem persönlichen Ordner, sodass ein in einem Arbeitsbereich abgelegtes Modul nicht anstelle eines Updaters läuft.
* **Installiert gefundene Updater:** Ein weiteres in diesem Python installiertes Paket `<Name>-updater` desselben Betreuers erhält zur Laufzeit eine eigene Karte und einen eigenen `--ecosystem`-Wert und wird wie die anderen ausgeführt. Das ist aus, solange man es nicht verlangt: `ELECTRO_HOBBY_3D_UPDATER_PLUGINS=1` oder `"plugins": true` in der Einstellungsdatei schaltet es ein. Nur mit erfundenen Paketen in den Tests erprobt.
* **Eigene zusätzliche Updater:** Es gibt keine, bis man sie in `~/.electro_hobby_3d_updater_extras.json` einträgt (`ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` nennt eine andere Datei): `{"extras": [{"name": "example-updater", "enabled": false, "source": "D:/repositories/EXAMPLE-UPDATER", "commit": "<40>", "version": "1.0.0"}]}`. Ein Eintrag ist aus, solange `enabled` nicht `true` ist. Mit `source` (ein Ordner mit seinem Repository oder eine `https://`-Adresse), `commit` (eine vollständige Commit-ID) und `version` installiert ihn `install-updaters`; ohne sie installiert man ihn selbst. `display_name`, `tags`, `accent` und `stripes` bestimmen das Aussehen seiner Karte. Die Liste installiert Code mit Ihren Rechten: nur Vertrauenswürdiges eintragen. Nur mit erfundenen Updatern in den Tests erprobt.
* **TOOLS wird aus Releases installiert:** `status`, `install` und `update` umfassen den GitHub-Actions-Monitor, seine Android-App und seine Wear-OS-App. Die Release des Monitors wird geprüft (Signatur von `SHA256SUMS`, dann SHA-256) und von seinem eigenen veröffentlichten Updater aktualisiert, der vor jeder Änderung fragt; die APK wird geprüft und abgelegt, um sie von Hand auf dem Telefon zu installieren; eine Release ohne Installierbares (heute die für Wear OS) wird so angezeigt. Die Programme liegen in `~/ElectroHobby3D/tools`.
* **Eine neue Version, die nicht startet, wird nicht behalten:** Der Monitor einer Release wird aus dem Zip gestartet, bevor etwas angefasst wird (Version und Hilfe, mit eigenen leeren Ordnern, ohne Server), und erneut, nachdem sein Updater gelaufen ist; startet er nicht oder wird das Update abgebrochen (Stromausfall, geschlossenes Fenster), wird der vorherige Stand sofort oder beim nächsten Lauf wiederhergestellt. Die Installation wird zuerst nach `.previous/` kopiert, die gescheiterte Version nach `.failed/` verschoben: nichts von dir wird gelöscht. `install-updaters` tut dasselbe für die vier Updater und installiert den vorherigen Commit erneut. Eine APK wird auf diesem Rechner nicht ausgeführt, es gibt also nichts zu starten: frühere APKs bleiben. **APK-Signaturen:** `SHA256SUMS.ed25519.sig` einer Release wird immer geprüft; eine Release ohne sie installiert nichts. `require_apk_signature` ist standardmäßig an; ausgeschaltet wird eine solche Release mit einer Warnung angenommen. Nur mit erfundenen Releases erprobt, nicht auf echten Geräten.
* **Aufbewahrtes lässt sich zurückholen:** `restore-backup --ecosystem tools <Projekt>` (`--list`, `--backup NAME`) setzt eine frühere Version eines TOOLS-Programms wieder ein und behält die vorhandene; `clean-backups --ecosystem tools` (`--keep N`, `--dry-run`) entfernt ältere Kopien. Vor dem Kopieren oder Entpacken des Monitors wird der freie Speicherplatz geprüft, was getan wurde steht in `actions.log` im Programmordner (ohne Pfade, begrenzte Größe), und die bei GitHub erfragte Release-Liste wird einige Minuten behalten und danach nur auf Änderungen abgefragt; ist das Stundenlimit aufgebraucht, wird gesagt, wann es weitergeht.
* **`status --ecosystem all`:** führt die Statusprüfungen der fünf Ökosysteme gleichzeitig aus, gibt jeden Bericht vollständig in fester Reihenfolge aus und nennt, welche fehlschlugen, ohne beim ersten aufzuhören.
* **`install` und `update` brauchen immer ein Ökosystem und einen Projektnamen:** Es gibt kein „alles über alle Ökosysteme aktualisieren“, dieselbe Haltung wie bei jedem Updater.
* **Ein Fenster:** Ohne Argumente zeigt ein Qt-Quick-Fenster eine Karte je Ökosystem und ein Protokoll, öffnet den eigenen Updater jedes Ökosystems und fragt ihn nach seinem Status, in acht Sprachen. TOOLS hat kein eigenes Fenster: Seine Karte installiert oder aktualisiert seine Programme nach einer Bestätigung.

### 📦 Ohne GitHub (Standard)

Das Werkzeug arbeitet mit den Repositories eines Ordners auf diesem Rechner oder auf einer Netzwerkfreigabe: `versions` und `pins` lesen sie, und nichts fragt GitHub.

* **`install-updaters`** installiert jeden der vier Updater aus seinem lokalen Repository genau auf dem Commit, den `pyproject.toml` festlegt (eine Commit-Kennung benennt ihren Inhalt, es ist also der geprüfte Code). Weitere Abhängigkeiten werden nicht geholt, und ein Updater, der neuer als sein Pin ist, bleibt, außer mit `--allow-downgrade`.
* **EH3D**-Projekte installiert EH3D-UPDATER (ab 0.1.3) aus ihren signierten Releases in seinen eigenen Ordner; `--workspace` wird ihm daher nur übergeben, wenn du es angibst.
* Die Updater der anderen drei Ökosysteme haben eigene Quellen; dieses Werkzeug führt sie nur aus. Nichts davon wurde bisher im Ernstfall ausgeführt: Es ist durch Tests abgedeckt.
* Auch die Releases von **TOOLS** folgen `update_source`: mit `local` werden sie aus `<local_root>/<repository>/dist/release-X.Y.Z/` (oder `<local_root>/<repository>/release-X.Y.Z/`) gelesen, mit `github` von GitHub, und auf dieselbe Weise geprüft; ein lokaler Ordner sagt nicht, ob ein Release vorläufig ist. `status --offline` fragt nichts. Ein lokaler Ordner, der fehlt oder keinen Release-Ordner enthält, ist ein Fehler, der nennt, wo gesucht wurde (nicht „keine veröffentlichten Releases“); ein Ordner `release-X.Y.Z-github` wird auch gelesen, wenn es keinen ohne Zusatz gibt.

Einstellungen in `~/.electro_hobby_3d_updater_settings.json`: `update_source` (`local`, Standard, oder `github`) und `local_root` (Standard: der Ordner, der diesen enthält); `ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE` und `ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT` haben Vorrang. Ein mit `source_base_url` gesetzter Spiegel wird weiter benutzt.

```bash
pip install -e . --no-deps
electro-hobby-3d-updater install-updaters --dry-run
electro-hobby-3d-updater install-updaters
electro-hobby-3d-updater versions
electro-hobby-3d-updater status --ecosystem eh3d
```

## 🧩 Rolle in Electro Hobby 3D

ELECTRO-HOBBY-3D-UPDATER ist das fünfte Stück der Updater-Familie von Electro Hobby 3D und steht über den Ökosystemen: Es umhüllt die anderen vier, statt eines zu ersetzen. Es ist der eine Ort, an dem eine Person, die mit mehr als einem Ökosystem arbeitet, alle sehen und das zu aktualisierende wählen kann.

## 🏛️ Architektur

<p align="center">
  <img src="images/architecture.svg" alt="Architektur von ELECTRO-HOBBY-3D-UPDATER: wer es nutzt, was es enthält und wovon es abhängt" width="100%">
</p>

Wie die Teile dieses Repositorys zusammenpassen: wer es nutzt, was es enthält und wovon es abhängt. Das Bild wird aus `docs/architecture.json` gezeichnet und gegen den Code geprüft.

## 🔒 Sicherheit und Schutz

| Bedrohung | Abwehr |
|---|---|
| Ein bewegliches oder kompromittiertes `main` eines Updaters erreicht dieses Werkzeug | Jeder Updater ist in `pyproject.toml` auf einen geprüften Commit festgelegt, nie auf einen Branch; für einen neueren wird er erst geprüft und die Festlegung hier geändert |
| Ein Updater stört einen anderen | Jeder Aufruf führt den Updater als eigenen Interpreter-Prozess aus (`python -m <Modul> --cli ...`), nie in diesen importiert, sodass keiner Argumente, Zustand oder Beenden eines anderen ändern kann |
| Ein Updater, der hängt (eine Git-Abfrage nach Zugangsdaten, ein totes Netz) | ein Zeitlimit bei jedem Lauf: 900 s für `status` und 7200 s für `install` und `update`, änderbar mit `--timeout-seconds` (0 heißt kein Limit) |
| Eine unerwünschte Massenänderung | `install` und `update` nehmen genau ein Ökosystem und einen Projektnamen und lehnen `--ecosystem all` ab; dieses Werkzeug fragt, bevor es den Updater startet (`--yes` überspringt das), und ohne Terminal führt es ohne `--yes` nichts aus |
| Den falschen Ordner ansehen | Der Arbeitsbereich wird immer ausdrücklich weitergegeben (standardmäßig der übergeordnete Ordner dieses Werkzeugs), weil ein installierter Updater sonst unter der virtuellen Umgebung dieses Werkzeugs suchen und stillschweigend nichts finden würde |
| Ein Commit unbekannter Herkunft | Sache jedes Updaters: Standardmäßig installieren die vier festgelegten nur signierte Revisionen oder signierte Releases |
| Der Ausfall eines Ökosystems verdeckt die anderen | `status --ecosystem all` führt alle aus, gibt jeden Bericht aus und nennt die fehlgeschlagenen |
| Eine veränderte oder nicht passende TOOLS-Release | der Monitor braucht eine gültige Ed25519-Signatur von `SHA256SUMS` gegen den hier festgelegten Schlüssel und passende SHA-256-Summen; die APK braucht eine passende SHA-256, eine richtige Signatur, die nur fehlen darf, wenn `require_apk_signature` ausgeschaltet ist; sonst wird nichts installiert |

**Was nicht abgewehrt wird:** Dieses Werkzeug führt aus, was jeder Updater tut, mit deinen Rechten, einschließlich des Build-Skripts des Projekts, das du installierst; der Updater von A.R.M.O.R. zerstört noch seine eigene Installation, wenn er sich selbst aktualisiert, aktualisiere ARMOR-UPDATER also von Hand; und das Werkzeug wurde nicht unabhängig geprüft. Melde eine Schwachstelle privat (siehe [SECURITY.md](SECURITY.md)). Die APK ist nur so vertrauenswürdig wie die Release, die sie mit ihrer Prüfsumme veröffentlicht.

## 🔌 Schnittstellen

| Schnittstelle | Was es ist | Wo |
|---|---|---|
| Kommandozeile | `electro-hobby-3d-updater` mit `status`, `install`, `update` und `versions`; für EH3D auch `check`, `restore-backup`, `clean-backups`, `signature` und `source` (mit `--ecosystem eh3d`; `check` endet mit 10, wenn etwas aktualisiert werden kann); `--version`; `install` und `update` fragen zuerst (`--yes` überspringt die Frage); Exit-Codes 0, 1 (ein Lauf schlug fehl oder lief ins Zeitlimit, die Antwort war Nein, oder `versions`/`pins` konnte etwas nicht prüfen), 2 (`versions`/`pins`: etwas liegt zurück), 64 (falsche Verwendung, oder eine Bestätigung war nötig und es gibt kein Terminal) und 130 (Strg+C) | `main.py` Bei `tools` erwarten `install` und `update` den Repository-Namen; `--preview` ändert nichts. |
| Fenster | Ohne Argumente öffnet sich ein Qt-Quick-Fenster (eine Karte je Ökosystem und ein Protokoll); es braucht das optionale Extra `PySide6` | `qt_gui.py`, `qml/Main.qml` TOOLS hat kein eigenes Fenster: Seine Karte installiert oder aktualisiert seine Programme nach einer Bestätigung. |
| Zu jedem Updater | ein eigener Prozess: `python -m <hydra_umc_updater.main, urtc_updater.main, armor_updater.main oder eh3d_updater.main> --cli <Aktion> [Projekt] --workspace <Ordner>` | `ecosystems.py` Für TOOLS: `python -m electro_hobby_3d_updater.tools_ecosystem`. |
| GitHub | `versions` liest die `pyproject.toml` des Repositorys jedes Updaters auf `main`, um Versionen zu vergleichen; sonst nichts | `main.py` Für TOOLS liest es mit `github` die Releases jedes Repositorys und lädt deren Dateien. |

## ⚙️ Konfiguration

Nichts muss konfiguriert werden; die Optionen der Kommandozeile sind die gesamte Konfiguration, alles andere gehört zu den einzelnen Updatern.

| Option | Standard | Bereich | Was sie bewirkt |
|---|---|---|---|
| `--ecosystem` | keine | `hydra-umc`, `urtc`, `armor`, `eh3d` oder `tools`, oder der eines installiert gefundenen Updaters; `all` nur für `status` | welcher Updater die Arbeit macht |
| `--workspace` | der übergeordnete Ordner dieses Werkzeugs | ein Ordner | der Arbeitsbereich, den jeder Updater durchsucht (immer weitergegeben) |
| `tools_folder` in der Einstellungsdatei / `ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER` / `--workspace` | `~/ElectroHobby3D/tools` | ein Ordner | wohin die TOOLS-Programme installiert werden |
| `require_apk_signature` in der Einstellungsdatei / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE` | an | an oder aus; nur ein klares Nein (0, false, no, off) schaltet es aus | eine APK-Release ohne Signatur von `SHA256SUMS` installiert nichts |
| `require_apk_certificate` in der Einstellungsdatei / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE` | an | an oder aus; nur ein klares Nein (0, false, no, off) schaltet es aus | eine APK, die nicht das Zertifikat der Releases angibt, installiert nichts (die Signatur selbst prüft das Telefon) |
| `apk_certificate_sha256` in der Einstellungsdatei / `ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256` | das Zertifikat der Releases | ein SHA-256-Fingerabdruck | ein anderes Zertifikat, das verlangt wird, für den Tag, an dem sich der Schlüssel ändert |
| `start_timeout_seconds` in der Einstellungsdatei | 60 | Sekunden, über 0 und unter 3600 | wie lange ein neuer Monitor für die Startprüfung brauchen darf |
| `--offline` (`status`, `versions`) | aus | an oder aus | die GitHub-Prüfung überspringen |
| `plugins` in der Einstellungsdatei / `ELECTRO_HOBBY_3D_UPDATER_PLUGINS` | aus | an oder aus; nur ein klares Ja (1, true, yes, on) in der Variable oder `true` in der Datei | ob andere installiert gefundene Updater hinzugefügt werden |
| `~/.electro_hobby_3d_updater_extras.json` / `ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` | keine Datei: nichts Zusätzliches | eine JSON-Datei mit einer `extras`-Liste; jeder Eintrag aus, wenn `enabled` nicht `true` ist | eigene zusätzliche Updater |
| `source_base_url` in `~/.electro_hobby_3d_updater_settings.json` / `ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE` | die lokalen Repositorys | eine `https://`-Adresse oder ein Ordner dieses Rechners | woher `versions` die `pyproject.toml` jedes Updaters liest (`<Basis>/<Repository>/main/pyproject.toml` oder `<Ordner>/<Repository>/pyproject.toml`), für einen Spiegel; jeder andere Wert wird nicht verwendet. Die festgelegten Abhängigkeiten holt git, daher leitet `git config url.<Spiegel>.insteadOf https://github.com/` auch sie auf einen Spiegel um, und der festgelegte Commit muss weiterhin passen |
| `--timeout-seconds` | 900 für `status`, 7200 für `install` und `update` | eine Zahl von Sekunden; 0 oder weniger heißt kein Limit | einen Updater stoppen, der nicht fertig geworden ist |
| die Festlegungen | vier Commits in `pyproject.toml` | ein geprüfter Commit jedes Updaters | welcher Updater-Code installiert wird; nur nach Prüfung eines neueren geändert |

Die Festlegungen dieser Version sind HYDRA-UMC-UPDATER 0.6.4, URTC-UPDATER 0.4.1, ARMOR-UPDATER 0.3.1 und EH3D-UPDATER 0.1.8.

## 🚀 Schnellstart

Du brauchst Python 3.10 oder neuer; das Fenster braucht zusätzlich PySide6.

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

`run.bat` / `run.sh` ohne Argumente öffnen das Fenster. `install` und `update` brauchen ein Ökosystem und einen Projektnamen, so geschrieben, wie das Manifest dieses Ökosystems ihn angibt.

## 🧪 Tests

Die Suite hat 291 Tests, die bestehen (`pytest tests`), und sechs weitere, die übersprungen werden, wenn PySide6 nicht installiert ist, und zwei weitere außerhalb von Windows. Sie laufen gegen einen simulierten Prozess-Runner, ohne Netz und ohne echten Unterprozess, und decken ab: Die Registry hat die fünf Ökosysteme in Reihenfolge, ein installiert gefundener Updater wird hinzugefügt, ohne importiert zu werden (nur auf Wunsch), ebenso ein Zusatz aus der eigenen Liste, sobald er eingeschaltet ist, und einer, der sagt, keine veröffentlichte Release zu haben, wird vor dem Aufruf angekündigt; `status` führt das richtige Modul aus und reicht `--offline` weiter; `status --ecosystem all` führt jedes Ökosystem einmal aus, gibt sie der Reihe nach aus, führt sie gleichzeitig aus und hört nie beim ersten Fehler auf; `install` und `update` brauchen ein Ökosystem und ein Projekt und lehnen `all` ab; ein fehlschlagender Updater reicht seinen eigenen Exit-Code weiter; der Arbeitsbereich ist standardmäßig der übergeordnete Ordner; `versions` meldet die installierten Versionen, markiert einen Updater, der zurückliegt, und kontaktiert mit `--offline` nie GitHub; ein hängender Updater wird mit einer klaren Meldung gestoppt, und ein Zeitlimit von null heißt kein Limit; und die Texte des Fensters gibt es in allen acht Sprachen. Die CI führt `python tools/ci_validate.py` (Manifest, Version, Änderungsprotokoll und README-Parität) und danach `python tools/build_test.py` aus, das jede Quelle kompiliert und die Suite ausführt. Die CI führt die Suite außerdem unter Python 3.10 und 3.13 aus, der ältesten und der neuesten Version, die das Paket verspricht, und ein Test in `tools/` prüft, dass der Code weiterhin mit der Grammatik der ältesten gelesen wird. Die TOOLS-Tests verwenden erfundene Releases und prüfen Signatur- und Summenprüfung, gefährliche Zips, Installation, Aktualisierung, Vorschau und die Weigerung, über eine Quellcode-Kopie zu installieren.

## 🏗️ Build und Veröffentlichung

Die Version steht in `pyproject.toml`, in `electro-hobby-3d.project.json` und im Paket, und jede Version hat ihren Eintrag in [CHANGELOG.md](CHANGELOG.md). `build.sh` / `build.bat` legen eine virtuelle Umgebung an, installieren dieses Werkzeug mit seinen vier festgelegten Updatern und prüfen es per Kompilierung; `build-test.sh` / `build-test.bat` tun dasselbe und führen danach die Suite aus; `test.sh` / `test.bat` führen nur die Tests aus, jeweils in einem Live-Panel, und keines ändert die Version. Releases werden auf GitHub veröffentlicht; das Werkzeug wird aus diesem Repository installiert und liegt nicht auf PyPI.

## 🩺 Fehlerbehebung

| Symptom | Was tun |
|---|---|
| Ein Ökosystem meldet keine Projekte | Der Updater durchsucht den Arbeitsbereich nach Nachbarordnern mit seinem Manifest; gib mit `--workspace` den Ordner an, der die Repositories enthält. |
| `versions` meldet einen Updater als ZURÜCKLIEGEND (Exit-Code 2) | Die Festlegungen sind Absicht: Prüfe den neueren Commit dieses Updaters, trage ihn in `pyproject.toml` ein, erhöhe die Version dieses Werkzeugs und installiere neu. |
| Das Fenster öffnet sich nicht | Es braucht PySide6: `pip install -e ".[gui]"`; die Kommandozeile funktioniert ohne. |
| Ein Updater lief zu lange | Er wurde nach dem Limit gestoppt (900 s für `status`, 7200 s für `install` und `update`); ein `install` oder `update` kann halb fertig sein, also zuerst `status` ausführen; erhöhe es mit `--timeout-seconds`, oder 0 für kein Limit. |
| ARMOR-UPDATER geht nach der Selbstaktualisierung kaputt | Seine editierbare Installation zeigt auf seinen Staging-Ordner: Aktualisiere ARMOR-UPDATER von Hand und führe `build.bat` / `build.sh` erneut aus. |

## 📂 Struktur des Repositorys

<p align="center">
  <img src="images/repository-structure.svg" alt="Struktur des Repositorys ELECTRO-HOBBY-3D-UPDATER" width="100%">
</p>

<details>
<summary>Textversion des Baums</summary>

```text
ELECTRO-HOBBY-3D-UPDATER/
├── src/electro_hobby_3d_updater/
│   ├── ecosystems.py                            der eine Ort, der die Ökosysteme benennt
│   ├── plugins.py                               die anderen installiert gefundenen Updater
│   ├── extras.py                                die selbst eingetragenen zusätzlichen Updater
│   ├── main.py                                  die Kommandozeile, das Weiterreichen und die Versionen
│   ├── children.py                              wie der Text der Updater geschrieben und gelesen wird
│   ├── local.py                                 ohne GitHub: lokale Quelle und install-updaters
│   ├── tools_ecosystem.py                       TOOLS: prüft, installiert und aktualisiert seine Releases
│   ├── rollback.py                              Startprüfung einer neuen Version und der Weg zurück
│   ├── qt_gui.py qml/                           das Qt-Quick-Fenster und sein QML
│   ├── i18n.py                                  die Wörter des Fensters in acht Sprachen
│   └── assets/                                  das Icon des Programms
├── tests/                                       das Weiterreichen gegen einen simulierten Prozess-Runner
├── docs/                                        die Daten der Bilder Architektur und Struktur
├── tools/                                       CI-, Build-, README-Prüfung, Bilder
├── images/                                      Banner und die Bilder von Architektur und Repository-Struktur
├── .github/                                     CI- und Release-Workflows, Vorlagen für Issues und Pull Requests
├── build.sh build.bat                           venv, editierbare Installation und Prüfung in einem Live-Panel
├── build-test.sh build-test.bat                 dasselbe, danach die echte Suite
├── run.sh run.bat                               startet das Fenster, mit Argumenten die Kommandozeile
├── bump*.py                                     die Skripte, die die Version erhöhen
├── electro-hobby-3d.project.json                das Manifest: Version, Rolle und Reifegrad
├── pyproject.toml                               das Paket und die vier festgelegten Updater
├── CHANGELOG.md                                 was sich in jeder Version geändert hat
├── AGENTS.md                                    die Regeln für alle, die das Repository ändern
├── SECURITY.md SUPPORT.md                       Schwachstellen melden und Fragen stellen
└── CONTRIBUTING.md CODE_OF_CONDUCT.md LICENSE   Mitwirken, Verhaltenskodex und Lizenz
```

</details>

## 🗺️ Roadmap und bekannte Grenzen

**Bekannte Grenzen heute**

* der Betreuer hat damit echte Programme aktualisiert, ohne Aufzeichnung welche; `install` ist einmal festgehalten; `status` lief gegen einen echten Checkout von drei Ökosystemen.
* Noch kein TOOLS-Programm wurde mit diesem Werkzeug wirklich installiert oder aktualisiert, und das Fenster dieser Änderung wurde nur ohne Bildschirm geladen.
* Die Übergabe an EH3D-UPDATER wurde über dieses Werkzeug nicht gegen einen echten Checkout ausgeführt.
* Es gibt absichtlich kein „alles über die Ökosysteme hinweg aktualisieren“.
* Ob ein Commit signiert sein muss, entscheidet jeder Updater, und der Updater von A.R.M.O.R. zerstört seine eigene Installation, wenn er sich selbst aktualisiert.
* Das Werkzeug wurde nicht unabhängig geprüft und liegt nicht auf PyPI.

**Als Nächstes**

* `status`, `install` und `update` der EH3D-Projekte über dieses Werkzeug an einem echten Checkout ausführen.
* Die Festlegungen auf neuere geprüfte Commits der vier Updater verschieben, sobald diese veröffentlichen.
* `update` an einem Ökosystem echt ausführen und festhalten, was sich zeigt.

## 🌍 Sprachen

README und Texte gibt es auf Englisch, Spanisch, Französisch, Italienisch, Deutsch, Chinesisch, Japanisch und europäischem Portugiesisch.

## 🔗 Verwandte Projekte

Dieses Werkzeug ist das fünfte Stück der Updater-Familie von JuanenRac (Electro Hobby 3D); es umhüllt die anderen vier, statt eines zu ersetzen:

* [HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER): erkennt, installiert und aktualisiert die HYDRA-UMC-Repositories
* [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER): erkennt, installiert und aktualisiert die URTC-Repositories
* [ARMOR-UPDATER](https://github.com/JuanenRac/ARMOR-UPDATER): erkennt, installiert und aktualisiert die A.R.M.O.R.-Repositories
* [EH3D-UPDATER](https://github.com/JuanenRac/EH3D-UPDATER): erkennt, installiert und aktualisiert die EH3D-Repositories
* [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC), [URTC](https://github.com/JuanenRac/URTC), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-COMMON), [EH3D](https://github.com/JuanenRac/EH3D-DOCS): die vier Ökosysteme mit eigenem Updater

## 📚 Dokumentation

* [Änderungsprotokoll](CHANGELOG.md): jede Version, was sich änderte und was gefunden wurde.
* [Umfang](docs/SCOPE.md): wofür das Programm da ist, was es nicht tut und was es nie entscheidet.
* [Anforderungen](docs/REQUIREMENTS.md): das Register der Fähigkeiten, der Stand jeder einzelnen und der Test, der sie zeigt.
* [Stand](docs/STATUS.md): was es gibt, was fehlt und was noch offen ist.
* [Bedrohungsmodell](docs/THREAT_MODEL.md): was das Programm schützt, wem es nicht traut und was offen bleibt.
* [Noch nicht](docs/NOT_YET.md): gute Ideen, die in dieser Version fehlen.
* [Regeln für Änderungen am Repository](AGENTS.md): die Regeln für alle, die das Repository ändern.
* [Mitwirken](CONTRIBUTING.md), [Sicherheitsrichtlinie](SECURITY.md) und [Support](SUPPORT.md).
* Die Dokumentation des eigenen Updaters jedes Ökosystems liegt in dessen Repository (siehe Verwandte Projekte).

## 🤝 Mitwirken und Community

* Führe vor einem Pull Request `python -m pytest tests -q` und `python tools/ci_validate.py` aus: Beide müssen bestehen. Siehe [CONTRIBUTING.md](CONTRIBUTING.md) und den [Verhaltenskodex](CODE_OF_CONDUCT.md).
* Das README gibt es in acht Sprachen: Eine Textänderung wird in allen acht Dateien gemacht, und die beiden Bilder werden aus `docs/architecture.json` und `docs/structure.json` mit `tools/make_architecture.py` und `tools/make_structure.py` gezeichnet.
* Dieses Werkzeug muss ein Dispatcher bleiben: Logik, die erkennt, installiert oder aktualisiert, gehört in den Updater des Ökosystems, nicht hierher, und ein neues Ökosystem ist eine Ein-Zeilen-Änderung in `ecosystems.py`.
* Melde eine Schwachstelle privat: [SECURITY.md](SECURITY.md). Fragen, Ideen und Meldungen: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LIZENZ

Software: GPL-3.0-or-later. Siehe [LICENSE](LICENSE). Die Hardware-Entwürfe der Suite verwenden die CERN OHL-S.
