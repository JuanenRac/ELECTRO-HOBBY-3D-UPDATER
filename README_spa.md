<!-- =============================================================================
ELECTRO-HOBBY-3D-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/ELECTRO_HOBBY_3D_BANNER.svg" alt="ELECTRO-HOBBY-3D-UPDATER banner" width="100%">
</p>

# <img src="images/brand/png/icon-64.png" alt="" width="40" height="40" align="absmiddle"> ELECTRO-HOBBY-3D-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | 🇪🇸 <b>Español</b> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### Una línea de comandos y una ventana para los ecosistemas de Electro Hobby 3D: elige un sistema, descarga y actualiza sus paquetes con el actualizador que ese sistema ya tiene

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Stack-Python%203.10%2B-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/Languages-8-00E5FF.svg" alt="Languages">
  <img src="https://img.shields.io/badge/Version-0.2.5-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-4CAF50.svg" alt="Maturity">
</p>

---

**Comprobación de honestidad - lo que se ejecuta hoy:** esto es un despachador delgado, no una quinta implementación del descubrimiento de ecosistemas: no tiene lógica propia de análisis de manifiestos, instalación ni actualización. Cuatro de los ecosistemas tienen su propio actualizador, que encuentra sus proyectos por el manifiesto `<ecosistema>.project.json` de cada repositorio; esta herramienta instala los cuatro como dependencias fijadas y ejecuta el que eliges como un proceso aparte (`status` para todos a la vez). El despacho y los comandos que construye están probados (pasan 291 pruebas, con un ejecutor de procesos simulado). `status --ecosystem all` se ha ejecutado de verdad contra una copia real de tres de los ecosistemas e `install` una vez desde un entorno limpio (un proyecto clonado, construido, probado y promovido por el actualizador de A.R.M.O.R.); su responsable ha actualizado programas reales con esta herramienta, sin registro de cuáles; el traspaso al actualizador de EH3D se añadió a partir de las pruebas de ese actualizador y no se ha ejecutado a través de esta herramienta contra una copia real. TOOLS es la excepción: no tiene paquete actualizador, así que un módulo de esta herramienta instala la última release de sus repositorios tras comprobar lo que publica cada release; está probado con releases inventadas y todavía no se ha instalado ni actualizado de verdad ningún programa de TOOLS con él.

---

> **Estado de seguridad (safety) y de seguridad informática:** reemplaza archivos en tu máquina a través de los actualizadores que ejecuta, así que solo hace lo que hace cada uno de ellos, un proyecto cada vez y tras una confirmación que pide esta herramienta (`--yes` para guiones; sin terminal no se ejecuta nada sin él). No ejecuta nada por sí solo, nunca actualiza "todo a través de los ecosistemas" y no controla ninguna máquina. Cada actualizador está fijado a un commit revisado, nunca a una rama que se mueve; lo que debe llevar una revisión para instalarse es regla de cada actualizador, y por defecto los cuatro fijados solo instalan revisiones o releases firmadas. En TOOLS es esta herramienta la que descarga de las releases de GitHub a su propia carpeta, nunca sobre una copia del código fuente, y usa un archivo solo si coincide su SHA-256 publicado (y, en el monitor, la firma Ed25519).

## 📋 De un vistazo

| | |
|---|---|
| Versión | `0.2.5` |
| Madurez | Funcional |
| Tecnología | Python 3.10+ / hydra-umc-updater / urtc-updater / eh3d-updater / armor-updater |
| Destino | El PC de quien lo usa |
| En hardware real | No aplica: nada de esto se ejecuta en hardware |

**Ir a:** [Resumen](#-resumen) · [Arquitectura](#-arquitectura) · [Seguridad y protección](#-seguridad-y-protección) · [Interfaces](#-interfaces) · [Configuración](#-configuración) · [Inicio rápido](#-inicio-rápido) · [Pruebas](#-pruebas) · [Resolución de problemas](#-resolución-de-problemas) · [Estructura del repositorio](#-estructura-del-repositorio) · [Proyectos relacionados](#-proyectos-relacionados)

## 🚦 Estado del proyecto

Cada línea es una parte de este repositorio y la luz dice hasta dónde llega hoy. Se escribe con lo que el repositorio puede demostrar (pruebas, compilaciones, ejecuciones), no con lo previsto.

🟢 Hecho y verificado · 🟡 Funciona, con límites conocidos · 🟠 Hecho a medias o sin verificar · 🔴 Sin hacer o sin funcionar

| Área | Estado | Qué significa aquí |
|---|---|---|
| Software | 🟡 | Un despachador delgado: no tiene lógica propia de descubrimiento, instalación ni actualización y pasa `--ecosystem hydra-umc\|urtc\|armor\|eh3d` al actualizador de cada ecosistema, que instala como dependencias fijadas. TOOLS es la excepción: un módulo de esta herramienta instala las releases de sus repositorios. |
| Pruebas | 🟢 | Pasan 291 pruebas (`pytest`) con un ejecutor de procesos simulado; otras seis se omiten cuando PySide6 no está instalado, y dos más fuera de Windows. |
| Uso real | 🟠 | `status` se ha ejecutado contra una copia real de tres de los ecosistemas e `install` una vez desde un entorno limpio; su responsable ha actualizado programas reales con ella, sin registro de cuáles. Todavía no se ha instalado con esta herramienta ninguna release de TOOLS. |
| Ventana | 🟡 | La ventana (una tarjeta por ecosistema, un registro, ocho idiomas) abre el actualizador propio de cada ecosistema; sus textos y sus reglas de hilos están probados, el resto solo a mano. TOOLS no tiene ventana propia: su tarjeta instala o actualiza sus programas tras una confirmación. |
| Integración | 🟠 | El traspaso al actualizador de EH3D se añadió a partir de las pruebas de ese actualizador y no se ha ejecutado a través de este despachador contra una copia real. |
| Seguridad | 🟡 | Cada sub-actualizador está fijado a un commit revisado, nunca a una rama que se mueve; cada ejecución es su propio proceso con límite de tiempo; por defecto los cuatro actualizadores fijados solo instalan lo firmado, y no ha habido revisión independiente. Las releases de TOOLS solo se usan si coincide el SHA-256, y la del monitor además con una firma válida; la firma de una release de APK se exige por defecto (`require_apk_signature`). |
| Hardware real | 🟡 | El mantenedor lo usa en su propio ordenador con sus repositorios reales. |
| Documentación | 🟢 | README en ocho idiomas, comprobado contra el manifiesto y el registro de cambios en cada cambio. |

## 🎯 Resumen

* **Una herramienta, cinco ecosistemas:** [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC-UPDATER), [URTC](https://github.com/JuanenRac/URTC-UPDATER), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-UPDATER) y [EH3D](https://github.com/JuanenRac/EH3D-UPDATER) tienen cada uno su propio actualizador, probado en su propio repositorio. Este proyecto no reimplementa nada de eso: instala los cuatro como dependencias y pasa `--ecosystem hydra-umc|urtc|armor|eh3d` al que corresponde.
* **El descubrimiento sigue en cada actualizador:** cada ecosistema encuentra sus proyectos por el manifiesto de cada repositorio (`hydra-umc.project.json`, `urtc.project.json`, `armor.project.json`, `eh3d.project.json`), así que un repositorio nuevo aparece en su ecosistema por tener un manifiesto y nada en esta herramienta enumera los proyectos. El manifiesto de esta herramienta, `electro-hobby-3d.project.json`, no pertenece a ninguno de los ecosistemas por diseño.
* **Dependencias fijadas y revisadas:** `pyproject.toml` fija cada actualizador a un commit revisado, nunca a un `main` que se mueve. `versions` muestra la versión instalada de cada uno y marca los que van por detrás de GitHub.
* **Un proceso aparte cada vez:** cada llamada ejecuta `python -m <módulo de ese ecosistema> --cli ...` como su propio intérprete; varios programas argparse que pueden llamar a `sys.exit()` se estropearían entre sí si se compusieran en un solo proceso. Cada uno se arranca sin la carpeta actual en la ruta de módulos (`-P`; lo mismo a mano en Python 3.10) y, desde la línea de órdenes, en tu carpeta personal, así que un módulo puesto en un espacio de trabajo no se ejecuta en lugar de un actualizador.
* **Actualizadores que se encuentran instalados:** otro paquete `<nombre>-updater` del mismo responsable instalado en este Python obtiene en ejecución su propia tarjeta y su valor de `--ecosystem`, y se ejecuta como los demás. Está desactivado mientras no lo pidas: `ELECTRO_HOBBY_3D_UPDATER_PLUGINS=1` o `"plugins": true` en el fichero de ajustes lo activa. Probado solo con paquetes inventados en las pruebas.
* **Actualizadores extra propios:** no hay ninguno hasta que los apuntes en `~/.electro_hobby_3d_updater_extras.json` (`ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` indica otro fichero): `{"extras": [{"name": "example-updater", "enabled": false, "source": "D:/repositories/EXAMPLE-UPDATER", "commit": "<40>", "version": "1.0.0"}]}`. Una entrada está desactivada mientras `enabled` no sea `true`. Con `source` (una carpeta que contiene su repositorio, o una dirección `https://`), `commit` (un identificador de commit completo) y `version`, `install-updaters` lo instala; sin ellos lo instalas tú. `display_name`, `tags`, `accent` y `stripes` dicen cómo se ve su tarjeta. La lista instala código con tus permisos: pon en ella solo aquello en lo que confíes. Probado solo con actualizadores inventados en las pruebas.
* **TOOLS se instala desde las releases:** `status`, `install` y `update` cubren el monitor de GitHub Actions, su app Android y su app de Wear OS. La release del monitor se comprueba (firma de `SHA256SUMS` y luego SHA-256) y la actualiza su propio actualizador publicado, que pregunta antes de cambiar nada; el APK se comprueba y se guarda, para instalarlo a mano en el teléfono; una release que no publica nada instalable (hoy la de Wear OS) se muestra como tal. Los programas van a `~/ElectroHobby3D/tools`.
* **Una versión nueva que no arranca no se conserva:** el monitor de una release se arranca desde el zip antes de tocar nada (su versión y su ayuda, con carpetas propias vacías, sin servidor) y otra vez después de ejecutar su actualizador; si no arranca, o la actualización se corta (apagón, ventana cerrada), se restaura lo que había, en el momento o en la siguiente ejecución. Antes se copia la instalación a `.previous/` y la versión que falló se mueve a `.failed/`: no se borra nada tuyo. `install-updaters` hace lo mismo con los cuatro actualizadores, reinstalando el commit que había. Un APK no se ejecuta en este equipo, así que no hay nada que arrancar: los APK anteriores se quedan. **Firmas de APK:** `SHA256SUMS.ed25519.sig` de una release se comprueba siempre; una release sin ella no instala nada. `require_apk_signature` está activado por defecto; apagado, esa release se acepta con un aviso. Probado solo con releases inventadas, no en equipos reales.
* **Lo que se guarda se puede recuperar:** `restore-backup --ecosystem tools <proyecto>` (`--list`, `--backup NOMBRE`) repone una versión anterior de un programa de TOOLS y conserva la que había; `clean-backups --ecosystem tools` (`--keep N`, `--dry-run`) elimina las copias antiguas. Se comprueba el espacio libre antes de copiar o descomprimir el monitor, lo que se hace queda anotado en `actions.log` en la carpeta de programas (sin rutas y con tamaño limitado), y la lista de releases pedida a GitHub se guarda unos minutos y después solo se pregunta si ha cambiado; si se agota el límite por hora, se dice cuándo volver a intentarlo.
* **`status --ecosystem all`:** ejecuta las comprobaciones de estado de los cinco ecosistemas a la vez, imprime cada informe entero en un orden fijo y dice cuáles fallaron sin detenerse en la primera.
* **`install` y `update` siempre necesitan un ecosistema y un nombre de proyecto:** no hay «actualizar todo en todos los ecosistemas», la misma postura de cada actualizador.
* **Una ventana:** sin argumentos, una ventana Qt Quick muestra una tarjeta por ecosistema y un registro, abre el actualizador propio de cada ecosistema y le pide su estado, en ocho idiomas. TOOLS no tiene ventana propia: su tarjeta instala o actualiza sus programas tras una confirmación.

### 📦 Sin GitHub (por defecto)

La herramienta trabaja con los repositorios de una carpeta de este ordenador, o de una carpeta de red: `versions` y `pins` los leen y nada consulta GitHub.

* **`install-updaters`** instala cada uno de los cuatro actualizadores desde su repositorio local en exactamente el commit que fija `pyproject.toml` (el identificador de un commit nombra su contenido, así que es el código revisado). No descarga ninguna otra dependencia, y un actualizador más nuevo que su pin se deja como está salvo con `--allow-downgrade`.
* Los proyectos de **EH3D** los instala EH3D-UPDATER (0.1.3 o posterior) desde sus releases firmadas en su propia carpeta, así que `--workspace` solo se le pasa si tú lo das.
* Los actualizadores de los otros tres ecosistemas tienen sus propios orígenes; esta herramienta solo los ejecuta. Nada de esto se ha ejecutado todavía de verdad: está cubierto por pruebas.
* Las releases de **TOOLS** siguen también `update_source`: con `local` se leen de `<local_root>/<repository>/dist/release-X.Y.Z/` (o `<local_root>/<repository>/release-X.Y.Z/`), con `github` de GitHub, y se comprueban igual; una carpeta local no dice si una release es preliminar. `status --offline` no pregunta nada. Una carpeta local que no está, o que no contiene ninguna carpeta de release, es un fallo que dice dónde se ha mirado (no «sin releases publicadas»); también se lee una carpeta `release-X.Y.Z-github` cuando no hay la normal.

Ajustes en `~/.electro_hobby_3d_updater_settings.json`: `update_source` (`local`, por defecto, o `github`) y `local_root` (por defecto la carpeta que contiene esta); `ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE` y `ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT` mandan sobre ellos. Un espejo puesto con `source_base_url` se sigue usando.

```bash
pip install -e . --no-deps
electro-hobby-3d-updater install-updaters --dry-run
electro-hobby-3d-updater install-updaters
electro-hobby-3d-updater versions
electro-hobby-3d-updater status --ecosystem eh3d
```

## 🧩 Papel en Electro Hobby 3D

ELECTRO-HOBBY-3D-UPDATER es la quinta pieza de la familia de actualizadores de Electro Hobby 3D y está por encima de los ecosistemas: envuelve a los otros cuatro en lugar de sustituir a ninguno. Es el único sitio donde quien trabaja con más de un ecosistema puede verlos todos y elegir el que actualizar.

## 🏛️ Arquitectura

<p align="center">
  <img src="images/architecture.svg" alt="Arquitectura de ELECTRO-HOBBY-3D-UPDATER: quién lo usa, qué contiene y de qué depende" width="100%">
</p>

Cómo encajan las partes de este repositorio: quién lo usa, qué contiene y de qué depende. La imagen se dibuja desde `docs/architecture.json` y se comprueba contra el código.

## 🔒 Seguridad y protección

| Amenaza | Defensa |
|---|---|
| Un `main` de un actualizador que se mueve o está comprometido y llega a esta herramienta | cada actualizador está fijado en `pyproject.toml` a un commit revisado, nunca a una rama; para pasar a uno más nuevo se revisa antes y se cambia aquí la fijación |
| Un actualizador que estropea a otro | cada llamada ejecuta el actualizador como su propio proceso de intérprete (`python -m <módulo> --cli ...`), nunca importado en este, así que ninguno puede cambiar los argumentos, el estado ni la salida de otro |
| Un actualizador que se cuelga (una petición de credenciales de git, una red caída) | un límite de tiempo en cada ejecución: 900 s para `status` y 7200 s para `install` y `update`, cambiable con `--timeout-seconds` (0 significa sin límite) |
| Un cambio masivo no deseado | `install` y `update` reciben exactamente un ecosistema y un nombre de proyecto y rechazan `--ecosystem all`; esta herramienta pregunta antes de lanzar el actualizador (`--yes` para omitirlo), y sin terminal no ejecuta nada sin `--yes` |
| Mirar la carpeta equivocada | el espacio de trabajo se reenvía siempre de forma explícita (por defecto la carpeta superior de esta herramienta), porque un actualizador instalado buscaría si no bajo el entorno virtual de esta herramienta y no encontraría nada en silencio |
| Un commit de origen desconocido | queda en manos de cada actualizador: por defecto los cuatro fijados solo instalan revisiones o releases firmadas |
| El fallo de un ecosistema que oculta a los otros | `status --ecosystem all` los ejecuta todos, imprime cada informe y nombra los que fallaron |
| Una release de TOOLS alterada o que no coincide | el monitor necesita una firma Ed25519 válida de `SHA256SUMS` contra la clave fijada aquí y sumas SHA-256 que coincidan; el APK necesita que coincida su SHA-256, una firma correcta, que solo puede faltar si `require_apk_signature` está apagado; si no, no se instala nada |

**Lo que no se defiende:** esta herramienta ejecuta lo que haga cada actualizador, con tus derechos, incluido el script de compilación del proyecto que instalas; el actualizador de A.R.M.O.R. todavía estropea su propia instalación cuando se actualiza a sí mismo, así que actualiza ARMOR-UPDATER a mano; y la herramienta no ha tenido revisión independiente. Informa de una vulnerabilidad en privado (véase [SECURITY.md](SECURITY.md)). El APK solo es tan fiable como la release que lo publica junto con su suma.

## 🔌 Interfaces

| Interfaz | Qué es | Dónde |
|---|---|---|
| Línea de comandos | `electro-hobby-3d-updater` con `status`, `install`, `update` y `versions`; para EH3D también `check`, `restore-backup`, `clean-backups`, `signature` y `source` (con `--ecosystem eh3d`; `check` sale con 10 cuando hay algo que actualizar); `--version`; `install` y `update` preguntan antes (`--yes` omite la pregunta); códigos de salida 0, 1 (una ejecución falló o agotó el tiempo, la respuesta fue no, o `versions`/`pins` no pudo comprobar algo), 2 (`versions`/`pins`: algo va por detrás), 64 (uso incorrecto, o hacía falta confirmar y no hay terminal) y 130 (Ctrl+C) | `main.py` Para `tools`, `install` y `update` reciben el nombre del repositorio; `--preview` no cambia nada. |
| Ventana | sin argumentos abre una ventana Qt Quick (una tarjeta por ecosistema y un registro); necesita el extra opcional `PySide6` | `qt_gui.py`, `qml/Main.qml` TOOLS no tiene ventana propia: su tarjeta instala o actualiza sus programas tras una confirmación. |
| Hacia cada actualizador | un proceso aparte: `python -m <hydra_umc_updater.main, urtc_updater.main, armor_updater.main o eh3d_updater.main> --cli <acción> [proyecto] --workspace <carpeta>` | `ecosystems.py` Para TOOLS: `python -m electro_hobby_3d_updater.tools_ecosystem`. |
| GitHub | `versions` lee el `pyproject.toml` del repositorio de cada actualizador en `main` para comparar versiones; nada más | `main.py` Para TOOLS, con `github`, lee las releases de cada repositorio y descarga sus archivos. |

## ⚙️ Configuración

No hay que configurar nada; las opciones de la línea de comandos son toda la configuración, y todo lo demás pertenece a cada actualizador.

| Opción | Por defecto | Rango | Qué hace |
|---|---|---|---|
| `--ecosystem` | ninguno | `hydra-umc`, `urtc`, `armor`, `eh3d` o `tools`, o el de un actualizador que se encuentre instalado; `all` solo para `status` | qué actualizador hace el trabajo |
| `--workspace` | la carpeta superior de esta herramienta | una carpeta | el espacio de trabajo que escanea cada actualizador (siempre se reenvía) |
| `tools_folder` en el archivo de ajustes / `ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER` / `--workspace` | `~/ElectroHobby3D/tools` | una carpeta | dónde se instalan los programas de TOOLS |
| `require_apk_signature` en el archivo de ajustes / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE` | activado | activado o apagado; solo un no claro (0, false, no, off) lo apaga | una release de APK sin firma de `SHA256SUMS` no instala nada |
| `require_apk_certificate` en el archivo de ajustes / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE` | activado | activado o desactivado; solo un no claro (0, false, no, off) lo desactiva | una APK que no declare el certificado de las releases no instala nada (la firma en sí la comprueba el teléfono) |
| `apk_certificate_sha256` en el archivo de ajustes / `ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256` | el certificado de las releases | una huella SHA-256 | otro certificado que exigir, para el día en que cambie la clave |
| `start_timeout_seconds` en el archivo de ajustes | 60 | segundos, más de 0 y menos de 3600 | cuánto puede tardar un monitor nuevo en responder a la comprobación de arranque |
| `--offline` (`status`, `versions`) | desactivado | activado o desactivado | omitir la comprobación de GitHub |
| `plugins` en el fichero de ajustes / `ELECTRO_HOBBY_3D_UPDATER_PLUGINS` | desactivado | activado o desactivado; solo un sí claro (1, true, yes, on) en la variable, o `true` en el fichero | si se añaden otros actualizadores que se encuentren instalados |
| `~/.electro_hobby_3d_updater_extras.json` / `ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` | sin fichero: nada extra | un fichero JSON con una lista `extras`; cada entrada desactivada salvo que `enabled` sea `true` | tus propios actualizadores extra |
| `source_base_url` en `~/.electro_hobby_3d_updater_settings.json` / `ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE` | los repositorios locales | una dirección `https://` o una carpeta de este ordenador | de dónde lee `versions` el `pyproject.toml` de cada actualizador (`<base>/<repositorio>/main/pyproject.toml`, o `<carpeta>/<repositorio>/pyproject.toml`), para un espejo; cualquier otro valor no se usa. Las dependencias fijadas las descarga git, así que `git config url.<espejo>.insteadOf https://github.com/` las envía también al espejo, y el commit fijado tiene que seguir coincidiendo |
| `--timeout-seconds` | 900 para `status`, 7200 para `install` y `update` | un número de segundos; 0 o menos significa sin límite | detener un actualizador que no ha terminado |
| las fijaciones | cuatro commits en `pyproject.toml` | un commit revisado de cada actualizador | qué código de actualizador se instala; solo cambia tras revisar uno más nuevo |

Las fijaciones de esta versión son HYDRA-UMC-UPDATER 0.6.4, URTC-UPDATER 0.4.1, ARMOR-UPDATER 0.3.1 y EH3D-UPDATER 0.1.8.

## 🚀 Inicio rápido

Necesitas Python 3.10 o posterior; la ventana necesita además PySide6.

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

`run.bat` / `run.sh` sin argumentos abren la ventana. `install` y `update` necesitan un ecosistema y un nombre de proyecto, escrito como lo declara el manifiesto de ese ecosistema.

## 🧪 Pruebas

La suite tiene 291 pruebas que pasan (`pytest tests`), y otras seis que se omiten cuando PySide6 no está instalado, y dos más fuera de Windows. Se ejecutan contra un ejecutor de procesos simulado, sin red ni subprocesos reales, y cubren: que el registro tiene los cinco ecosistemas en orden, que un actualizador que se encuentre instalado se añade sin importarlo (solo si se pide), igual que un extra de tu lista cuando se activa, y que de uno que dice no tener release publicada se avisa antes de ejecutarlo; que `status` ejecuta el módulo correcto y reenvía `--offline`; que `status --ecosystem all` ejecuta cada ecosistema una vez, los imprime en orden, los ejecuta a la vez y nunca se detiene en el primer fallo; que `install` y `update` necesitan un ecosistema y un proyecto y rechazan `all`; que un actualizador que falla pasa su propio código de salida; que el espacio de trabajo es por defecto la carpeta superior; que `versions` informa de las versiones instaladas, señala un actualizador que va por detrás y nunca contacta con GitHub con `--offline`; que un actualizador que se cuelga se detiene con un mensaje claro y un tiempo límite de cero significa sin límite; y que los textos de la ventana existen en los ocho idiomas. El CI ejecuta `python tools/ci_validate.py` (manifiesto, versión, registro de cambios y paridad de los README) y luego `python tools/build_test.py`, que compila cada fuente y ejecuta la suite. El CI también ejecuta la suite en Python 3.10 y 3.13, la más antigua y la más nueva que promete el paquete, y una prueba de `tools/` comprueba que el código se sigue leyendo con la gramática de la más antigua. Las pruebas de TOOLS usan releases inventadas y cubren las comprobaciones de firma y sumas, los zip peligrosos, instalar, actualizar, la vista previa y la negativa a instalar sobre una copia del código fuente.

## 🏗️ Compilación y publicación

La versión vive en `pyproject.toml`, en `electro-hobby-3d.project.json` y en el paquete, y cada versión tiene su entrada en [CHANGELOG.md](CHANGELOG.md). `build.sh` / `build.bat` crean un entorno virtual, instalan esta herramienta con sus cuatro actualizadores fijados y la comprueban; `build-test.sh` / `build-test.bat` hacen lo mismo y luego ejecutan la suite; `test.sh` / `test.bat` ejecutan solo las pruebas, cada uno con un panel en vivo, y ninguno cambia la versión. Las versiones se publican en GitHub; la herramienta se instala desde este repositorio y no está en PyPI.

## 🩺 Resolución de problemas

| Síntoma | Qué hacer |
|---|---|
| Un ecosistema informa de que no hay proyectos | El actualizador busca en el espacio de trabajo carpetas hermanas con su manifiesto; pasa `--workspace` con la carpeta que contiene los repositorios. |
| `versions` dice que un actualizador va POR DETRÁS (código de salida 2) | Las fijaciones son deliberadas: revisa el commit más nuevo de ese actualizador, ponlo en `pyproject.toml`, sube la versión de esta herramienta y reinstala. |
| La ventana no se abre | Necesita PySide6: `pip install -e ".[gui]"`; la línea de comandos funciona sin él. |
| Un actualizador tardó demasiado | Se detuvo al llegar al límite (900 s para `status`, 7200 s para `install` y `update`); un `install` o `update` puede haber quedado a medias, así que ejecuta antes `status`; súbelo con `--timeout-seconds`, o 0 para no tener límite. |
| ARMOR-UPDATER se estropea tras actualizarse a sí mismo | Su instalación editable apunta a su carpeta de preparación: actualiza ARMOR-UPDATER a mano y ejecuta de nuevo `build.bat` / `build.sh`. |

## 📂 Estructura del repositorio

<p align="center">
  <img src="images/repository-structure.svg" alt="Estructura del repositorio ELECTRO-HOBBY-3D-UPDATER" width="100%">
</p>

<details>
<summary>Versión en texto del árbol</summary>

```text
ELECTRO-HOBBY-3D-UPDATER/
├── src/electro_hobby_3d_updater/
│   ├── ecosystems.py                            el único sitio que nombra los ecosistemas
│   ├── plugins.py                               los otros actualizadores que se encuentran instalados
│   ├── extras.py                                los actualizadores extra que apunta cada uno
│   ├── main.py                                  la línea de comandos, el despacho y las versiones
│   ├── children.py                              cómo se escribe y se lee el texto de los actualizadores
│   ├── local.py                                 sin GitHub: el origen local e install-updaters
│   ├── tools_ecosystem.py                       TOOLS: verifica, instala y actualiza sus releases
│   ├── rollback.py                              comprobación de arranque de una versión nueva y vuelta atrás
│   ├── qt_gui.py qml/                           la ventana Qt Quick y su QML
│   ├── i18n.py                                  las palabras de la ventana en ocho idiomas
│   └── assets/                                  el icono del programa
├── tests/                                       el despacho contra un ejecutor de procesos simulado
├── docs/                                        los datos de las imágenes de Arquitectura y Estructura
├── tools/                                       CI, construcción, README e imágenes
├── images/                                      banner y las imágenes de Arquitectura y Estructura del repositorio
├── .github/                                     flujos de CI y de publicación, plantillas de issues y pull requests
├── build.sh build.bat                           venv, instalación editable y comprobación con un panel en vivo
├── build-test.sh build-test.bat                 lo mismo, y luego la suite real
├── run.sh run.bat                               abre la ventana, o la línea de comandos con argumentos
├── bump*.py                                     los scripts que suben la versión
├── electro-hobby-3d.project.json                el manifiesto: versión, papel y madurez
├── pyproject.toml                               el paquete y los cuatro actualizadores fijados
├── CHANGELOG.md                                 qué cambió en cada versión
├── AGENTS.md                                    las reglas para quien cambie el repositorio
├── SECURITY.md SUPPORT.md                       cómo informar de una vulnerabilidad y dónde preguntar
└── CONTRIBUTING.md CODE_OF_CONDUCT.md LICENSE   cómo contribuir, el código de conducta y la licencia
```

</details>

## 🗺️ Hoja de ruta y límites conocidos

**Límites conocidos hoy**

* su responsable ha actualizado programas reales con esta herramienta, sin registro de cuáles; consta un solo `install`; `status` se ha ejecutado contra una copia real de tres ecosistemas.
* Todavía no se ha instalado ni actualizado de verdad ningún programa de TOOLS con esta herramienta, y la ventana de este cambio solo se ha cargado sin pantalla.
* El traspaso a EH3D-UPDATER no se ha ejecutado a través de esta herramienta contra una copia real.
* No hay «actualizar todo en todos los ecosistemas», por diseño.
* Que un commit deba estar firmado queda a cargo de cada actualizador, y el actualizador de A.R.M.O.R. estropea su propia instalación cuando se actualiza a sí mismo.
* La herramienta no ha tenido revisión independiente y no está en PyPI.

**Siguiente**

* Ejecutar `status`, `install` y `update` de los proyectos EH3D a través de esta herramienta en una copia real.
* Mover las fijaciones a commits revisados más nuevos de los cuatro actualizadores según vayan publicando.
* Ejecutar `update` de verdad en un ecosistema y anotar lo que salga.

## 🌍 Idiomas

El README y los textos existen en inglés, español, francés, italiano, alemán, chino, japonés y portugués de Portugal.

## 🔗 Proyectos relacionados

Esta herramienta es la quinta pieza de la familia de actualizadores de JuanenRac (Electro Hobby 3D); envuelve a los otros cuatro en lugar de sustituir a ninguno:

* [HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER): detecta, instala y actualiza los repositorios de HYDRA-UMC
* [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER): detecta, instala y actualiza los repositorios de URTC
* [ARMOR-UPDATER](https://github.com/JuanenRac/ARMOR-UPDATER): detecta, instala y actualiza los repositorios de A.R.M.O.R.
* [EH3D-UPDATER](https://github.com/JuanenRac/EH3D-UPDATER): detecta, instala y actualiza los repositorios de EH3D
* [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC), [URTC](https://github.com/JuanenRac/URTC), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-COMMON), [EH3D](https://github.com/JuanenRac/EH3D-DOCS): los cuatro ecosistemas con actualizador propio

## 📚 Documentación

* [Registro de cambios](CHANGELOG.md): cada versión, qué cambió y qué se encontró.
* [Alcance](docs/SCOPE.md): para qué sirve el programa, qué no hará y qué no decide nunca.
* [Requisitos](docs/REQUIREMENTS.md): el registro de capacidades, el estado de cada una y la prueba que la muestra.
* [Estado](docs/STATUS.md): qué existe, qué falta y qué sigue abierto.
* [Modelo de amenazas](docs/THREAT_MODEL.md): qué protege el programa, de qué no se fía y qué queda abierto.
* [Todavía no](docs/NOT_YET.md): buenas ideas que quedan fuera de esta versión.
* [Reglas para cambiar el repositorio](AGENTS.md): las reglas para quien cambie el repositorio.
* [Contribuir](CONTRIBUTING.md), [Política de seguridad](SECURITY.md) y [Soporte](SUPPORT.md).
* La documentación del actualizador de cada ecosistema vive en su repositorio (véase Proyectos relacionados).

## 🤝 Contribuir y comunidad

* Antes de una pull request ejecuta `python -m pytest tests -q` y `python tools/ci_validate.py`: ambos deben pasar. Consulta [CONTRIBUTING.md](CONTRIBUTING.md) y el [código de conducta](CODE_OF_CONDUCT.md).
* El README existe en ocho idiomas: un cambio en el texto se hace en los ocho archivos, y las dos imágenes se dibujan a partir de `docs/architecture.json` y `docs/structure.json` con `tools/make_architecture.py` y `tools/make_structure.py`.
* Esta herramienta debe seguir siendo un despachador: la lógica que descubre, instala o actualiza pertenece al actualizador del ecosistema, no a esta, y un ecosistema nuevo es un cambio de una línea en `ecosystems.py`.
* Informa de una vulnerabilidad en privado: [SECURITY.md](SECURITY.md). Preguntas, ideas e informes: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENCIA

Software: GPL-3.0-or-later. Véase [LICENSE](LICENSE). Los diseños de hardware de la suite usan CERN OHL-S.
