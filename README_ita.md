<!-- =============================================================================
ELECTRO-HOBBY-3D-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/ELECTRO_HOBBY_3D_BANNER.svg" alt="ELECTRO-HOBBY-3D-UPDATER banner" width="100%">
</p>

# <img src="images/brand/png/icon-64.png" alt="" width="40" height="40" align="absmiddle"> ELECTRO-HOBBY-3D-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | 🇮🇹 <b>Italiano</b> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### Una riga di comando e una finestra per gli ecosistemi di Electro Hobby 3D: scegli un sistema, scarica e aggiorna i suoi pacchetti con l'aggiornatore che quel sistema ha già

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Stack-Python%203.10%2B-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/Languages-8-00E5FF.svg" alt="Languages">
  <img src="https://img.shields.io/badge/Version-0.2.5-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-4CAF50.svg" alt="Maturity">
</p>

---

**Verifica di onestà - cosa funziona oggi:** questo è un dispatcher sottile, non una quinta implementazione del rilevamento degli ecosistemi: non ha logica propria di analisi dei manifesti, installazione o aggiornamento. Quattro degli ecosistemi hanno il proprio aggiornatore, che trova i suoi progetti tramite il manifesto `<ecosistema>.project.json` di ogni repository; questo strumento installa i quattro come dipendenze fissate ed esegue quello che scegli come processo separato (`status` per tutti insieme). Il dispatching e i comandi che costruisce sono provati (passano 291 test, con un esecutore di processi finto). `status --ecosystem all` è stato eseguito davvero su una copia reale di tre degli ecosistemi e `install` una volta da un ambiente pulito (un progetto clonato, costruito, provato e promosso dall'aggiornatore di A.R.M.O.R.); il responsabile ha aggiornato programmi reali con questo strumento, senza registrare quali; il passaggio all'aggiornatore di EH3D è stato aggiunto dai test di quell'aggiornatore e non è stato eseguito tramite questo strumento su una copia reale. TOOLS è l'eccezione: non ha un pacchetto di aggiornamento, quindi un modulo di questo strumento installa l'ultima release dei suoi repository dopo aver controllato che cosa pubblica ciascuna release; è provato con release inventate e nessun programma di TOOLS è ancora stato installato o aggiornato davvero con esso.

---

> **Stato di sicurezza funzionale e informatica:** sostituisce file sulla tua macchina tramite gli aggiornatori che esegue, quindi fa solo ciò che fa ciascuno di essi, un progetto alla volta e dopo una conferma chiesta da questo strumento (`--yes` per gli script; senza un terminale non si esegue nulla senza di essa). Non esegue nulla da solo, non aggiorna mai «tutto attraverso gli ecosistemi» e non controlla alcuna macchina. Ogni aggiornatore è fissato a un commit rivisto, mai a un ramo che si muove; che cosa debba avere una revisione per essere installata è regola di ogni aggiornatore, e per impostazione predefinita i quattro fissati installano solo revisioni o release firmate. Per TOOLS è questo strumento a scaricare dalle release di GitHub in una cartella propria, mai sopra una copia del codice sorgente, e usa un file solo se corrisponde il suo SHA-256 pubblicato (e, per il monitor, la firma Ed25519).

## 📋 In breve

| | |
|---|---|
| Versione | `0.2.5` |
| Maturità | Funzionale |
| Tecnologia | Python 3.10+ / hydra-umc-updater / urtc-updater / eh3d-updater / armor-updater |
| Destinazione | Il PC di chi lo usa |
| Su hardware reale | Non applicabile: nulla qui gira su hardware |

**Vai a:** [Panoramica](#-panoramica) · [Architettura](#-architettura) · [Sicurezza e protezione](#-sicurezza-e-protezione) · [Interfacce](#-interfacce) · [Configurazione](#-configurazione) · [Avvio rapido](#-avvio-rapido) · [Test](#-test) · [Risoluzione dei problemi](#-risoluzione-dei-problemi) · [Struttura del repository](#-struttura-del-repository) · [Progetti correlati](#-progetti-correlati)

## 🚦 Stato del progetto

Ogni riga è una parte di questo repository e il semaforo dice a che punto è oggi. È scritta in base a ciò che il repository può mostrare (test, compilazioni, esecuzioni), non a ciò che è previsto.

🟢 Fatto e verificato · 🟡 Funziona, con limiti noti · 🟠 Fatto a metà o non ancora verificato · 🔴 Non fatto o non funzionante

| Area | Stato | Cosa significa qui |
|---|---|---|
| Software | 🟡 | Un dispatcher sottile: non ha logica propria di rilevamento, installazione o aggiornamento e passa `--ecosystem hydra-umc\|urtc\|armor\|eh3d` all'aggiornatore di ciascun ecosistema, che installa come dipendenze fissate. TOOLS è l'eccezione: un modulo di questo strumento installa le release dei suoi repository. |
| Test | 🟢 | Passano 291 test (`pytest`) contro un esecutore di processi finto; altri sei vengono saltati quando PySide6 non è installato, e altri due fuori da Windows. |
| Uso reale | 🟠 | `status` è stato eseguito su una copia reale di tre degli ecosistemi e `install` una volta da un ambiente pulito; il responsabile ha aggiornato programmi reali con esso, senza registrare quali. Nessuna release di TOOLS è ancora stata installata con questo strumento. |
| Finestra | 🟡 | La finestra (una scheda per ecosistema, un registro, otto lingue) apre l'aggiornatore proprio di ogni ecosistema; i suoi testi e le sue regole sui thread sono provati, il resto solo a mano. TOOLS non ha una finestra propria: la sua scheda installa o aggiorna i suoi programmi dopo una conferma. |
| Integrazione | 🟠 | Il passaggio all'aggiornatore di EH3D è stato aggiunto dai test di quell'aggiornatore e non è stato eseguito tramite questo dispatcher su una copia reale. |
| Sicurezza | 🟡 | Ogni sotto-aggiornatore è fissato a un commit rivisto, mai a un ramo che si muove; ogni esecuzione è un processo a sé con un limite di tempo; per impostazione predefinita i quattro aggiornatori fissati installano solo ciò che è firmato, e non c'è stata una revisione indipendente. Le release di TOOLS si usano solo se corrisponde lo SHA-256, e quella del monitor anche con una firma valida; la firma di una release di APK è richiesta per impostazione predefinita (`require_apk_signature`). |
| Hardware reale | 🟡 | Il manutentore lo usa sul proprio computer con i suoi repository reali. |
| Documentazione | 🟢 | README in otto lingue, verificato a ogni modifica contro il manifesto e il registro delle modifiche. |

## 🎯 Panoramica

* **Uno strumento, cinque ecosistemi:** [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC-UPDATER), [URTC](https://github.com/JuanenRac/URTC-UPDATER), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-UPDATER) e [EH3D](https://github.com/JuanenRac/EH3D-UPDATER) hanno ciascuno il proprio aggiornatore, provato nel proprio repository. Questo progetto non reimplementa nulla di ciò: installa tutti e quattro come dipendenze e passa `--ecosystem hydra-umc|urtc|armor|eh3d` a quello corrispondente.
* **Il rilevamento resta in ogni aggiornatore:** ogni ecosistema trova i suoi progetti tramite il manifesto di ogni repository (`hydra-umc.project.json`, `urtc.project.json`, `armor.project.json`, `eh3d.project.json`), quindi un nuovo repository compare nel suo ecosistema avendo un manifesto e nulla in questo strumento elenca i progetti. Il manifesto di questo strumento, `electro-hobby-3d.project.json`, non appartiene a nessuno degli ecosistemi per progetto.
* **Dipendenze fissate e riviste:** `pyproject.toml` fissa ogni aggiornatore a un commit rivisto, mai a un `main` che si muove. `versions` mostra la versione installata di ciascuno e segnala quelli indietro rispetto a GitHub.
* **Un processo separato ogni volta:** ogni chiamata esegue `python -m <modulo di quell'ecosistema> --cli ...` come interprete a sé; più programmi argparse che possono chiamare `sys.exit()` si disturberebbero a vicenda in un solo processo. Ognuno viene avviato senza la cartella corrente nel percorso dei moduli (`-P`; la stessa cosa a mano su Python 3.10) e, dalla riga di comando, nella tua cartella personale, quindi un modulo messo in un'area di lavoro non viene eseguito al posto di un aggiornatore.
* **Aggiornatori trovati installati:** un altro pacchetto `<nome>-updater` dello stesso responsabile installato in questo Python riceve in esecuzione la propria scheda e il proprio valore di `--ecosystem`, ed è eseguito come gli altri. È disattivato finché non lo chiedi: `ELECTRO_HOBBY_3D_UPDATER_PLUGINS=1` o `"plugins": true` nel file delle impostazioni lo attiva. Provato solo con pacchetti inventati nei test.
* **Aggiornatori extra tuoi:** non ce n'è nessuno finché non li elenchi in `~/.electro_hobby_3d_updater_extras.json` (`ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` indica un altro file): `{"extras": [{"name": "example-updater", "enabled": false, "source": "D:/repositories/EXAMPLE-UPDATER", "commit": "<40>", "version": "1.0.0"}]}`. Una voce è disattivata finché `enabled` non è `true`. Con `source` (una cartella che contiene il suo repository, o un indirizzo `https://`), `commit` (un identificativo di commit completo) e `version`, `install-updaters` lo installa; senza di essi lo installi tu. `display_name`, `tags`, `accent` e `stripes` descrivono la sua scheda. L'elenco installa codice con i tuoi permessi: inserisci solo ciò di cui ti fidi. Provato solo con aggiornatori inventati nei test.
* **TOOLS si installa dalle release:** `status`, `install` e `update` coprono il monitor di GitHub Actions, la sua app Android e la sua app Wear OS. La release del monitor viene controllata (firma di `SHA256SUMS`, poi SHA-256) e aggiornata dal suo aggiornatore pubblicato, che chiede prima di cambiare qualcosa; l'APK viene controllato e conservato, da installare a mano sul telefono; una release che non pubblica nulla di installabile (oggi quella di Wear OS) è mostrata come tale. I programmi vanno in `~/ElectroHobby3D/tools`.
* **Una versione nuova che non si avvia non viene tenuta:** il monitor di una release viene avviato dallo zip prima di toccare qualcosa (versione e aiuto, con cartelle proprie vuote, senza server) e di nuovo dopo il suo aggiornatore; se non si avvia, o l'aggiornamento viene interrotto (blackout, finestra chiusa), si ripristina ciò che c'era, subito o all'esecuzione successiva. L'installazione viene prima copiata in `.previous/` e la versione fallita spostata in `.failed/`: nulla di tuo viene cancellato. `install-updaters` fa lo stesso per i quattro aggiornatori, reinstallando il commit di prima. Un APK non viene eseguito su questo computer, quindi non c'è nulla da avviare: gli APK precedenti restano. **Firme degli APK:** `SHA256SUMS.ed25519.sig` di una release si controlla sempre; una release che non ce l'ha non installa nulla. `require_apk_signature` è acceso per impostazione predefinita; spento, quella release si accetta con un avviso. Provato solo con release inventate, non su apparecchi reali.
* **Ciò che è conservato si può rimettere:** `restore-backup --ecosystem tools <progetto>` (`--list`, `--backup NOME`) rimette una versione precedente di un programma TOOLS e conserva quella presente; `clean-backups --ecosystem tools` (`--keep N`, `--dry-run`) elimina le copie più vecchie. Lo spazio libero è controllato prima di copiare o estrarre il monitor, ciò che viene fatto è annotato in `actions.log` nella cartella dei programmi (senza percorsi, dimensione limitata), e l'elenco delle release chiesto a GitHub è conservato per qualche minuto e poi si chiede solo se è cambiato; se il limite orario è esaurito, si dice quando riprovare.
* **`status --ecosystem all`:** esegue insieme i controlli di stato dei cinque ecosistemi, stampa ogni rapporto per intero in un ordine fisso e dice quali sono falliti senza fermarsi al primo.
* **`install` e `update` richiedono sempre un ecosistema e un nome di progetto:** non esiste «aggiorna tutto in tutti gli ecosistemi», la stessa posizione di ogni aggiornatore.
* **Una finestra:** senza argomenti, una finestra Qt Quick mostra una scheda per ecosistema e un registro, apre l'aggiornatore proprio di ogni ecosistema e gli chiede il suo stato, in otto lingue. TOOLS non ha una finestra propria: la sua scheda installa o aggiorna i suoi programmi dopo una conferma.

### 📦 Senza GitHub (predefinito)

Lo strumento lavora con i repository di una cartella di questo computer o di una cartella di rete: `versions` e `pins` li leggono, e nulla interroga GitHub.

* **`install-updaters`** installa ciascuno dei quattro aggiornatori dal suo repository locale esattamente al commit fissato da `pyproject.toml` (l'identificativo di un commit ne indica il contenuto, quindi è il codice revisionato). Non scarica altre dipendenze, e un aggiornatore più nuovo del suo pin resta com'è salvo con `--allow-downgrade`.
* I progetti **EH3D** li installa EH3D-UPDATER (0.1.3 o successivo) dalle loro release firmate nella propria cartella, perciò `--workspace` gli viene passato solo se lo indichi tu.
* Gli aggiornatori degli altri tre ecosistemi hanno le proprie origini; questo strumento li esegue soltanto. Nulla di questo è stato ancora eseguito sul serio: è coperto dai test.
* Anche le release di **TOOLS** seguono `update_source`: con `local` si leggono da `<local_root>/<repository>/dist/release-X.Y.Z/` (o `<local_root>/<repository>/release-X.Y.Z/`), con `github` da GitHub, e vengono verificate allo stesso modo; una cartella locale non dice se una release è preliminare. `status --offline` non chiede nulla. Una cartella locale che non c'è, o che non contiene nessuna cartella di release, è un errore che dice dove si è cercato (non «nessuna release pubblicata»); si legge anche una cartella `release-X.Y.Z-github` quando manca quella senza suffisso.

Impostazioni in `~/.electro_hobby_3d_updater_settings.json`: `update_source` (`local`, predefinito, o `github`) e `local_root` (per impostazione la cartella che contiene questa); `ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE` e `ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT` hanno la precedenza. Un mirror impostato con `source_base_url` continua a essere usato.

```bash
pip install -e . --no-deps
electro-hobby-3d-updater install-updaters --dry-run
electro-hobby-3d-updater install-updaters
electro-hobby-3d-updater versions
electro-hobby-3d-updater status --ecosystem eh3d
```

## 🧩 Ruolo in Electro Hobby 3D

ELECTRO-HOBBY-3D-UPDATER è il quinto pezzo della famiglia di aggiornatori di Electro Hobby 3D e sta sopra gli ecosistemi: avvolge gli altri quattro invece di sostituirne uno. È l'unico posto in cui chi lavora con più di un ecosistema può vederli tutti e scegliere quale aggiornare.

## 🏛️ Architettura

<p align="center">
  <img src="images/architecture.svg" alt="Architettura di ELECTRO-HOBBY-3D-UPDATER: chi lo usa, che cosa contiene e da che cosa dipende" width="100%">
</p>

Come si incastrano le parti di questo repository: chi lo usa, che cosa contiene e da che cosa dipende. L'immagine è disegnata da `docs/architecture.json` e verificata rispetto al codice.

## 🔒 Sicurezza e protezione

| Minaccia | Difesa |
|---|---|
| Un `main` mobile o compromesso di un aggiornatore che raggiunge questo strumento | ogni aggiornatore è fissato in `pyproject.toml` a un commit rivisto, mai a un ramo; per passare a uno più nuovo lo si rivede prima e si cambia qui il blocco |
| Un aggiornatore che disturba un altro | ogni chiamata esegue l'aggiornatore come processo di interprete a sé (`python -m <modulo> --cli ...`), mai importato in questo, così nessuno può cambiare argomenti, stato o uscita di un altro |
| Un aggiornatore che si blocca (una richiesta di credenziali di git, una rete morta) | un limite di tempo a ogni esecuzione: 900 s per `status` e 7200 s per `install` e `update`, modificabile con `--timeout-seconds` (0 significa nessun limite) |
| Una modifica di massa indesiderata | `install` e `update` prendono esattamente un ecosistema e un nome di progetto e rifiutano `--ecosystem all`; questo strumento chiede prima di avviare l'aggiornatore (`--yes` per saltare), e senza terminale non esegue nulla senza `--yes` |
| Guardare la cartella sbagliata | l'area di lavoro viene sempre inoltrata esplicitamente (per impostazione predefinita la cartella madre di questo strumento), perché altrimenti un aggiornatore installato cercherebbe sotto l'ambiente virtuale di questo e non troverebbe nulla in silenzio |
| Un commit di origine ignota | lasciato a ogni aggiornatore: per impostazione predefinita i quattro fissati installano solo revisioni o release firmate |
| Il fallimento di un ecosistema che nasconde gli altri | `status --ecosystem all` li esegue tutti, stampa ogni rapporto e nomina quelli falliti |
| Una release di TOOLS alterata o che non corrisponde | il monitor richiede una firma Ed25519 valida di `SHA256SUMS` rispetto alla chiave fissata qui e somme SHA-256 corrispondenti; l'APK richiede lo SHA-256 corrispondente, una firma corretta, che può mancare solo se `require_apk_signature` è spento; altrimenti non si installa nulla |

**Ciò che non è difeso:** questo strumento esegue ciò che fa ogni aggiornatore, con i tuoi diritti, compreso lo script di build del progetto che installi; l'aggiornatore di A.R.M.O.R. rompe ancora la propria installazione quando aggiorna se stesso, quindi aggiorna ARMOR-UPDATER a mano; e lo strumento non ha avuto una revisione indipendente. Segnala una vulnerabilità in privato (vedi [SECURITY.md](SECURITY.md)). L'APK è affidabile solo quanto la release che lo pubblica con la sua somma.

## 🔌 Interfacce

| Interfaccia | Che cos'è | Dove |
|---|---|---|
| Riga di comando | `electro-hobby-3d-updater` con `status`, `install`, `update` e `versions`; per EH3D anche `check`, `restore-backup`, `clean-backups`, `signature` e `source` (con `--ecosystem eh3d`; `check` esce con 10 quando c'è qualcosa da aggiornare); `--version`; `install` e `update` chiedono prima (`--yes` salta la domanda); codici di uscita 0, 1 (un'esecuzione è fallita o ha superato il tempo, la risposta è stata no, o `versions`/`pins` non ha potuto controllare qualcosa), 2 (`versions`/`pins`: qualcosa è indietro), 64 (uso errato, o serviva una conferma e non c'è un terminale) e 130 (Ctrl+C) | `main.py` Per `tools`, `install` e `update` prendono il nome del repository; `--preview` non cambia nulla. |
| Finestra | senza argomenti apre una finestra Qt Quick (una scheda per ecosistema e un registro); richiede l'extra facoltativo `PySide6` | `qt_gui.py`, `qml/Main.qml` TOOLS non ha una finestra propria: la sua scheda installa o aggiorna i suoi programmi dopo una conferma. |
| Verso ogni aggiornatore | un processo separato: `python -m <hydra_umc_updater.main, urtc_updater.main, armor_updater.main o eh3d_updater.main> --cli <azione> [progetto] --workspace <cartella>` | `ecosystems.py` Per TOOLS: `python -m electro_hobby_3d_updater.tools_ecosystem`. |
| GitHub | `versions` legge il `pyproject.toml` del repository di ogni aggiornatore su `main` per confrontare le versioni; nient'altro | `main.py` Per TOOLS, con `github`, legge le release di ogni repository e ne scarica i file. |

## ⚙️ Configurazione

Non c'è nulla da configurare; le opzioni della riga di comando sono l'intera configurazione, e tutto il resto appartiene a ciascun aggiornatore.

| Opzione | Predefinito | Intervallo | Cosa fa |
|---|---|---|---|
| `--ecosystem` | nessuno | `hydra-umc`, `urtc`, `armor`, `eh3d` o `tools`, o quello di un aggiornatore trovato installato; `all` solo per `status` | quale aggiornatore fa il lavoro |
| `--workspace` | la cartella madre di questo strumento | una cartella | l'area di lavoro che ogni aggiornatore scansiona (sempre inoltrata) |
| `tools_folder` nel file delle impostazioni / `ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER` / `--workspace` | `~/ElectroHobby3D/tools` | una cartella | dove si installano i programmi di TOOLS |
| `require_apk_signature` nel file delle impostazioni / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE` | acceso | acceso o spento; solo un no chiaro (0, false, no, off) lo spegne | una release di APK senza firma di `SHA256SUMS` non installa nulla |
| `require_apk_certificate` nel file delle impostazioni / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE` | acceso | acceso o spento; solo un no chiaro (0, false, no, off) lo spegne | un APK che non dichiara il certificato delle release non installa nulla (la firma in sé la verifica il telefono) |
| `apk_certificate_sha256` nel file delle impostazioni / `ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256` | il certificato delle release | un'impronta SHA-256 | un altro certificato da richiedere, per quando cambierà la chiave |
| `start_timeout_seconds` nel file delle impostazioni | 60 | secondi, più di 0 e meno di 3600 | quanto può impiegare un monitor nuovo a rispondere al controllo di avvio |
| `--offline` (`status`, `versions`) | disattivato | attivato o disattivato | saltare il controllo di GitHub |
| `plugins` nel file delle impostazioni / `ELECTRO_HOBBY_3D_UPDATER_PLUGINS` | disattivo | attivo o disattivo; solo un sì chiaro (1, true, yes, on) nella variabile, o `true` nel file | se si aggiungono altri aggiornatori trovati installati |
| `~/.electro_hobby_3d_updater_extras.json` / `ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` | nessun file: nulla di extra | un file JSON con un elenco `extras`; ogni voce disattivata se `enabled` non è `true` | i tuoi aggiornatori extra |
| `source_base_url` in `~/.electro_hobby_3d_updater_settings.json` / `ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE` | i repository locali | un indirizzo `https://` o una cartella di questo computer | da dove `versions` legge il `pyproject.toml` di ogni aggiornatore (`<base>/<repository>/main/pyproject.toml`, o `<cartella>/<repository>/pyproject.toml`), per un mirror; qualsiasi altro valore non è usato. Le dipendenze fissate le scarica git, quindi `git config url.<mirror>.insteadOf https://github.com/` manda anche loro a un mirror, e il commit fissato deve continuare a corrispondere |
| `--timeout-seconds` | 900 per `status`, 7200 per `install` e `update` | un numero di secondi; 0 o meno significa nessun limite | fermare un aggiornatore che non ha finito |
| i blocchi | quattro commit in `pyproject.toml` | un commit rivisto di ciascun aggiornatore | quale codice di aggiornatore viene installato; cambia solo dopo aver rivisto uno più nuovo |

I blocchi di questa versione sono HYDRA-UMC-UPDATER 0.6.4, URTC-UPDATER 0.4.1, ARMOR-UPDATER 0.3.1 e EH3D-UPDATER 0.1.8.

## 🚀 Avvio rapido

Serve Python 3.10 o successivo; la finestra richiede anche PySide6.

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

`run.bat` / `run.sh` senza argomenti aprono la finestra. `install` e `update` richiedono un ecosistema e un nome di progetto, scritto come lo dichiara il manifesto di quell'ecosistema.

## 🧪 Test

La suite ha 291 test che passano (`pytest tests`), e sei che vengono saltati quando PySide6 non è installato, e altri due fuori da Windows. Girano contro un esecutore di processi finto, senza rete né sottoprocessi reali, e coprono: il registro ha i cinque ecosistemi in ordine, un aggiornatore trovato installato viene aggiunto senza essere importato (solo se richiesto), come un extra del tuo elenco quando è attivato, e di uno che dice di non avere release pubblicate si avvisa prima di eseguirlo; `status` esegue il modulo giusto e inoltra `--offline`; `status --ecosystem all` esegue ogni ecosistema una volta, li stampa in ordine, li esegue insieme e non si ferma mai al primo fallimento; `install` e `update` richiedono un ecosistema e un progetto e rifiutano `all`; un aggiornatore che fallisce passa il proprio codice di uscita; l'area di lavoro è per impostazione predefinita la cartella madre; `versions` riporta le versioni installate, segnala un aggiornatore indietro e non contatta mai GitHub con `--offline`; un aggiornatore che si blocca viene fermato con un messaggio chiaro e un limite di tempo pari a zero significa nessun limite; e i testi della finestra esistono in tutte e otto le lingue. La CI esegue `python tools/ci_validate.py` (manifesto, versione, registro delle modifiche e parità dei README) e poi `python tools/build_test.py`, che compila ogni sorgente ed esegue la suite. La CI esegue anche la suite su Python 3.10 e 3.13, la più vecchia e la più nuova che il pacchetto promette, e un test in `tools/` verifica che il codice sia ancora letto dalla grammatica della più vecchia. I test di TOOLS usano release inventate e coprono i controlli di firma e somme, gli zip pericolosi, installazione, aggiornamento, anteprima e il rifiuto di installare sopra una copia del codice sorgente.

## 🏗️ Compilazione e rilascio

La versione sta in `pyproject.toml`, in `electro-hobby-3d.project.json` e nel pacchetto, e ogni versione ha la sua voce in [CHANGELOG.md](CHANGELOG.md). `build.sh` / `build.bat` creano un ambiente virtuale, installano questo strumento con i suoi quattro aggiornatori fissati e lo verificano per compilazione; `build-test.sh` / `build-test.bat` fanno lo stesso e poi eseguono la suite; `test.sh` / `test.bat` eseguono solo i test, ciascuno in un pannello dal vivo, e nessuno cambia la versione. Le versioni vengono pubblicate su GitHub; lo strumento si installa da questo repository e non è su PyPI.

## 🩺 Risoluzione dei problemi

| Sintomo | Cosa fare |
|---|---|
| Un ecosistema non riporta progetti | L'aggiornatore cerca nell'area di lavoro cartelle vicine con il suo manifesto; passa `--workspace` con la cartella che contiene i repository. |
| `versions` dice che un aggiornatore è INDIETRO (codice di uscita 2) | I blocchi sono voluti: rivedi il commit più nuovo di quell'aggiornatore, mettilo in `pyproject.toml`, alza la versione di questo strumento e reinstalla. |
| La finestra non si apre | Richiede PySide6: `pip install -e ".[gui]"`; la riga di comando funziona senza. |
| Un aggiornatore è durato troppo | È stato fermato al limite (900 s per `status`, 7200 s per `install` e `update`); un `install` o `update` può essere rimasto a metà, quindi esegui prima `status`; alzalo con `--timeout-seconds`, o 0 per nessun limite. |
| ARMOR-UPDATER si rompe dopo essersi aggiornato da solo | La sua installazione modificabile punta alla sua cartella di staging: aggiorna ARMOR-UPDATER a mano ed esegui di nuovo `build.bat` / `build.sh`. |

## 📂 Struttura del repository

<p align="center">
  <img src="images/repository-structure.svg" alt="Struttura del repository ELECTRO-HOBBY-3D-UPDATER" width="100%">
</p>

<details>
<summary>Versione testuale dell'albero</summary>

```text
ELECTRO-HOBBY-3D-UPDATER/
├── src/electro_hobby_3d_updater/
│   ├── ecosystems.py                            l'unico posto che nomina gli ecosistemi
│   ├── plugins.py                               gli altri aggiornatori trovati installati
│   ├── extras.py                                gli aggiornatori extra elencati dall'utente
│   ├── main.py                                  la riga di comando, il dispatching e le versioni
│   ├── children.py                              come si scrive e si legge il testo degli aggiornatori
│   ├── local.py                                 senza GitHub: l'origine locale e install-updaters
│   ├── tools_ecosystem.py                       TOOLS: verifica, installa e aggiorna le sue release
│   ├── rollback.py                              controllo di avvio di una versione nuova e ritorno indietro
│   ├── qt_gui.py qml/                           la finestra Qt Quick e il suo QML
│   ├── i18n.py                                  le parole della finestra in otto lingue
│   └── assets/                                  l'icona del programma
├── tests/                                       il dispatching contro un esecutore di processi finto
├── docs/                                        i dati delle immagini di Architettura e Struttura
├── tools/                                       CI, build, README e immagini
├── images/                                      banner e le immagini di Architettura e Struttura del repository
├── .github/                                     workflow di CI e di rilascio, modelli di issue e pull request
├── build.sh build.bat                           venv, installazione modificabile e controllo in un pannello dal vivo
├── build-test.sh build-test.bat                 lo stesso, poi la suite di test reale
├── run.sh run.bat                               apre la finestra, o la riga di comando con argomenti
├── bump*.py                                     gli script che alzano la versione
├── electro-hobby-3d.project.json                il manifesto: versione, ruolo e maturità
├── pyproject.toml                               il pacchetto e i quattro aggiornatori fissati
├── CHANGELOG.md                                 cosa è cambiato in ogni versione
├── AGENTS.md                                    le regole per chi modifica il repository
├── SECURITY.md SUPPORT.md                       come segnalare una vulnerabilità e dove chiedere
└── CONTRIBUTING.md CODE_OF_CONDUCT.md LICENSE   come contribuire, codice di condotta e licenza
```

</details>

## 🗺️ Roadmap e limiti noti

**Limiti noti oggi**

* il responsabile ha aggiornato programmi reali con questo strumento, senza registrare quali; risulta un solo `install`; `status` è stato eseguito su una copia reale di tre ecosistemi.
* Nessun programma di TOOLS è ancora stato installato o aggiornato davvero con questo strumento, e la finestra di questa modifica è stata solo caricata senza schermo.
* Il passaggio a EH3D-UPDATER non è stato eseguito tramite questo strumento su una copia reale.
* Non esiste «aggiorna tutto in tutti gli ecosistemi», per scelta di progetto.
* Se un commit debba essere firmato spetta a ciascun aggiornatore, e l'aggiornatore di A.R.M.O.R. rompe la propria installazione quando aggiorna se stesso.
* Lo strumento non ha avuto una revisione indipendente e non è su PyPI.

**Prossimi passi**

* Eseguire `status`, `install` e `update` dei progetti EH3D tramite questo strumento su una copia reale.
* Spostare i blocchi su commit rivisti più nuovi dei quattro aggiornatori man mano che pubblicano.
* Eseguire `update` davvero su un ecosistema e annotare ciò che emerge.

## 🌍 Lingue

Il README e i testi esistono in inglese, spagnolo, francese, italiano, tedesco, cinese, giapponese e portoghese europeo.

## 🔗 Progetti correlati

Questo strumento è il quinto pezzo della famiglia di aggiornatori di JuanenRac (Electro Hobby 3D); avvolge gli altri quattro invece di sostituirne uno:

* [HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER): rileva, installa e aggiorna i repository di HYDRA-UMC
* [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER): rileva, installa e aggiorna i repository di URTC
* [ARMOR-UPDATER](https://github.com/JuanenRac/ARMOR-UPDATER): rileva, installa e aggiorna i repository di A.R.M.O.R.
* [EH3D-UPDATER](https://github.com/JuanenRac/EH3D-UPDATER): rileva, installa e aggiorna i repository di EH3D
* [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC), [URTC](https://github.com/JuanenRac/URTC), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-COMMON), [EH3D](https://github.com/JuanenRac/EH3D-DOCS): i quattro ecosistemi con un aggiornatore proprio

## 📚 Documentazione

* [Registro delle modifiche](CHANGELOG.md): ogni versione, cosa è cambiato e cosa è stato trovato.
* [Ambito](docs/SCOPE.md): a cosa serve il programma, cosa non farà e cosa non decide mai.
* [Requisiti](docs/REQUIREMENTS.md): il registro delle capacità, lo stato di ciascuna e il test che la mostra.
* [Stato](docs/STATUS.md): cosa esiste, cosa manca e cosa è ancora aperto.
* [Modello delle minacce](docs/THREAT_MODEL.md): cosa protegge il programma, di cosa non si fida e cosa resta aperto.
* [Non ancora](docs/NOT_YET.md): buone idee lasciate fuori da questa versione.
* [Regole per modificare il repository](AGENTS.md): le regole per chi modifica il repository.
* [Contribuire](CONTRIBUTING.md), [Politica di sicurezza](SECURITY.md) e [Supporto](SUPPORT.md).
* La documentazione dell'aggiornatore proprio di ogni ecosistema vive nel suo repository (vedi Progetti correlati).

## 🤝 Contribuire e comunità

* Prima di una pull request esegui `python -m pytest tests -q` e `python tools/ci_validate.py`: entrambi devono passare. Vedi [CONTRIBUTING.md](CONTRIBUTING.md) e il [codice di condotta](CODE_OF_CONDUCT.md).
* Il README esiste in otto lingue: una modifica al testo si fa in tutti e otto i file, e le due immagini sono disegnate da `docs/architecture.json` e `docs/structure.json` con `tools/make_architecture.py` e `tools/make_structure.py`.
* Questo strumento deve restare un dispatcher: la logica che rileva, installa o aggiorna appartiene all'aggiornatore dell'ecosistema, non a questo, e un nuovo ecosistema è una modifica di una riga in `ecosystems.py`.
* Segnala una vulnerabilità in privato: [SECURITY.md](SECURITY.md). Domande, idee e segnalazioni: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTORE

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENZA

Software: GPL-3.0-or-later. Vedi [LICENSE](LICENSE). I progetti hardware della suite usano la CERN OHL-S.
