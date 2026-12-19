# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - Interface texts in the eight languages: i18n.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The words of the window, in English, Spanish, German, French, Italian, Japanese, Chinese and European Portuguese.

Every key has all eight; the tests fail when one is missing, so a new text can never ship in only some of the languages.
"""
from __future__ import annotations

LANGUAGES: tuple[tuple[str, str], ...] = (
    ("en", "English"), ("es", "Español"), ("de", "Deutsch"), ("fr", "Français"), ("it", "Italiano"), ("ja", "日本語"), ("zh", "中文"), ("pt", "Português"),
)

_ROWS: dict[str, tuple[str, str, str, str, str, str, str, str]] = {
    "title": ("Electro Hobby 3D Updater", "Actualizador de Electro Hobby 3D", "Electro Hobby 3D Updater", "Mise à jour Electro Hobby 3D", "Aggiornatore Electro Hobby 3D", "Electro Hobby 3D アップデーター", "Electro Hobby 3D 更新器", "Atualizador Electro Hobby 3D"),
    "subtitle": ("One window for the seven ecosystems. Each one is checked, installed and updated by its own updater; TOOLS from the releases of its repositories.", "Una ventana para los siete ecosistemas. Cada uno se comprueba, instala y actualiza con su propio actualizador; TOOLS, desde las releases de sus repositorios.", "Ein Fenster für die sieben Ökosysteme. Jedes wird von seinem eigenen Updater geprüft, installiert und aktualisiert; TOOLS aus den Releases seiner Repositorys.", "Une seule fenêtre pour les sept écosystèmes. Chacun est vérifié, installé et mis à jour par son propre outil ; TOOLS depuis les versions publiées de ses dépôts.", "Una finestra per i sette ecosistemi. Ciascuno viene controllato, installato e aggiornato dal proprio aggiornatore; TOOLS dalle release dei suoi repository.", "7つのエコシステムを1つの画面で。各エコシステムは専用のアップデーターが確認・インストール・更新し、TOOLS はリポジトリの公開リリースから行います。", "一个窗口管理七个生态系统。各自由其专用更新器检查、安装和更新；TOOLS 则来自其仓库的发布版本。", "Uma janela para os sete ecossistemas. Cada um é verificado, instalado e atualizado pelo seu próprio atualizador; o TOOLS a partir das releases dos seus repositórios."),
    "open": ("Open its updater", "Abrir su actualizador", "Updater öffnen", "Ouvrir son outil", "Apri il suo aggiornatore", "アップデーターを開く", "打开其更新器", "Abrir o seu atualizador"),
    "check": ("Check status", "Comprobar estado", "Status prüfen", "Vérifier l'état", "Controlla lo stato", "状態を確認", "检查状态", "Verificar estado"),
    "check_all": ("Check all seven", "Comprobar los siete", "Alle sieben prüfen", "Vérifier les sept", "Controlla tutti e sette", "7つすべて確認", "检查全部七个", "Verificar os sete"),
    "offline": ("Without looking for new versions", "Sin buscar versiones nuevas", "Ohne Suche nach neuen Versionen", "Sans chercher de nouvelles versions", "Senza cercare nuove versioni", "新しいバージョンを確認しない", "不查找新版本", "Sem procurar versões novas"),
    "workspace": ("Workspace folder", "Carpeta de trabajo", "Arbeitsordner", "Dossier de travail", "Cartella di lavoro", "作業フォルダー", "工作文件夹", "Pasta de trabalho"),
    "browse": ("Choose…", "Elegir…", "Wählen…", "Choisir…", "Scegli…", "選択…", "选择…", "Escolher…"),
    "log": ("What the updaters answered", "Lo que han respondido los actualizadores", "Antworten der Updater", "Réponses des outils", "Risposte degli aggiornatori", "アップデーターの応答", "更新器的回复", "O que os atualizadores responderam"),
    "clear": ("Clear", "Limpiar", "Leeren", "Effacer", "Pulisci", "消去", "清除", "Limpar"),
    "running": ("Working…", "Trabajando…", "Arbeitet…", "En cours…", "In corso…", "処理中…", "处理中…", "A trabalhar…"),
    "done": ("Finished", "Terminado", "Fertig", "Terminé", "Terminato", "完了", "已完成", "Concluído"),
    "failed": ("Failed", "Ha fallado", "Fehlgeschlagen", "Échec", "Non riuscito", "失敗", "失败", "Falhou"),
    "missing": ("This updater is not installed in this Python. Run build once, then try again.", "Este actualizador no está instalado en este Python. Ejecuta build una vez y vuelve a probar.", "Dieser Updater ist in diesem Python nicht installiert. Führen Sie einmal build aus und versuchen Sie es erneut.", "Cet outil n'est pas installé dans ce Python. Lancez build une fois, puis réessayez.", "Questo aggiornatore non è installato in questo Python. Esegui build una volta e riprova.", "このアップデーターはこの Python にインストールされていません。一度 build を実行してから再試行してください。", "此更新器未安装在当前 Python 中。请先运行一次 build 再试。", "Este atualizador não está instalado neste Python. Execute build uma vez e tente novamente."),
    "language": ("Language", "Idioma", "Sprache", "Langue", "Lingua", "言語", "语言", "Idioma"),
    "about": ("A thin dispatcher: it holds no discovery or installation logic of its own.", "Un simple despachador: no tiene lógica propia de detección ni de instalación.", "Ein dünner Verteiler: keine eigene Erkennungs- oder Installationslogik.", "Un simple répartiteur : aucune logique propre de détection ou d'installation.", "Un semplice smistatore: nessuna logica propria di rilevamento o installazione.", "薄いディスパッチャーです。検出やインストールの独自ロジックは持ちません。", "仅作分发：自身不含检测或安装逻辑。", "Um despachante fino: não tem lógica própria de deteção nem de instalação."),
    "tag_hydra-umc": ("Robots, machines and their control", "Robots, máquinas y su control", "Roboter, Maschinen und ihre Steuerung", "Robots, machines et leur commande", "Robot, macchine e il loro controllo", "ロボット・機械とその制御", "机器人、机器及其控制", "Robôs, máquinas e o seu controlo"),
    "tag_urtc": ("Tools, firmware and the Smart Rack", "Herramientas, firmware y Smart Rack", "Werkzeuge, Firmware und Smart Rack", "Outils, firmware et Smart Rack", "Strumenti, firmware e Smart Rack", "ツール、ファームウェア、スマートラック", "工具、固件与智能机架", "Ferramentas, firmware e Smart Rack"),
    "tag_armor": ("Perimeter security, solar and electrical", "Seguridad perimetral, solar y eléctrica", "Perimeterschutz, Solar und Elektrik", "Sécurité périmétrique, solaire et électrique", "Sicurezza perimetrale, solare ed elettrica", "境界警備・太陽光・電気", "周界安防、太阳能与电气", "Segurança perimetral, solar e elétrica"),
    "tag_eh3d": ("Fabrication: CAM, CNC and machine control", "Fabricación: CAM, CNC y control de máquinas", "Fertigung: CAM, CNC und Maschinensteuerung", "Fabrication : FAO, CNC et commande de machines", "Fabbricazione: CAM, CNC e controllo delle macchine", "ファブリケーション：CAM、CNC、機械制御", "制造：CAM、CNC 与机器控制", "Fabrico: CAM, CNC e controlo de máquinas"),
    "tag_synwave": ("FM and DAB broadcasting", "Radiodifusión FM y DAB", "FM- und DAB-Rundfunk", "Radiodiffusion FM et DAB", "Radiodiffusione FM e DAB", "FM・DAB 放送", "FM 与 DAB 广播", "Radiodifusão FM e DAB"),
    "tag_nexuswave": ("FM broadcasting", "Radiodifusión FM", "UKW-Rundfunk", "Radiodiffusion FM", "Radiodiffusione FM", "FM 放送", "FM 广播", "Radiodifusão FM"),
    "tag_tools": ("Tools for the work itself: the GitHub Actions monitor", "Herramientas del propio trabajo: el monitor de GitHub Actions", "Werkzeuge für die Arbeit selbst: der GitHub-Actions-Monitor", "Outils du travail lui-même : le moniteur GitHub Actions", "Strumenti per il lavoro stesso: il monitor di GitHub Actions", "作業のためのツール：GitHub Actions モニター", "工作本身的工具：GitHub Actions 监视器", "Ferramentas do próprio trabalho: o monitor do GitHub Actions"),
    "get_latest": ("Get latest", "Poner al día", "Aktualisieren", "Mettre à jour", "Aggiorna", "最新にする", "获取最新版", "Obter versões"),
    "confirm_tools": ("Get the latest release of each tool (from the local releases or from GitHub, as set), check it, and install or update it in this folder?", "¿Obtener la última release de cada herramienta (de las releases locales o de GitHub, según el ajuste), comprobarla e instalarla o actualizarla en esta carpeta?", "Die neueste Release jedes Werkzeugs holen (aus den lokalen Releases oder von GitHub, je nach Einstellung), prüfen und in diesem Ordner installieren oder aktualisieren?", "Obtenir la dernière version de chaque outil (des versions locales ou de GitHub, selon le réglage), la vérifier et l'installer ou la mettre à jour dans ce dossier ?", "Ottenere l'ultima release di ogni strumento (dalle release locali o da GitHub, secondo l'impostazione), verificarla e installarla o aggiornarla in questa cartella?", "各ツールの最新リリースを（設定に応じてローカルのリリースまたは GitHub から）取得して検証し、このフォルダーにインストールまたは更新しますか？", "按设置从本地发布版本或 GitHub 获取每个工具的最新版本，校验后在此文件夹中安装或更新吗？", "Obter a release mais recente de cada ferramenta (das releases locais ou do GitHub, conforme a definição), verificá-la e instalá-la ou atualizá-la nesta pasta?"),
    "unpublished": ("No published releases yet: installs nothing by default", "Sin releases publicadas: por defecto no instala nada", "Noch keine Releases: installiert standardmäßig nichts", "Aucune version publiée : n'installe rien par défaut", "Nessuna release pubblicata: di norma non installa nulla", "公開リリースなし：既定では何もインストールしません", "尚无正式发布版本：默认不安装任何内容", "Sem releases publicadas: por omissão não instala nada"),
    "menu_about": ("About", "Acerca de", "Info", "À propos", "Informazioni", "バージョン情報", "关于", "Acerca de"),
    "about_tagline": ("One window for the seven ecosystems", "Una ventana para los siete ecosistemas", "Ein Fenster für die sieben Ökosysteme", "Une fenêtre pour les sept écosystèmes", "Una finestra per i sette ecosistemi", "7つのエコシステムをひとつの画面で", "一个窗口管理七个生态系统", "Uma janela para os sete ecossistemas"),
    "about_description": ("Opens the updater of HYDRA-UMC, URTC, A.R.M.O.R., EH3D, SYNWAVE or NEXUSWAVE and asks each one for its status. SYNWAVE and NEXUSWAVE have no published releases yet: by default their updaters install nothing. TOOLS has no updater of its own: this window installs the releases of its repositories after checking them.", "Abre el actualizador de HYDRA-UMC, URTC, A.R.M.O.R., EH3D, SYNWAVE o NEXUSWAVE y le pide su estado. SYNWAVE y NEXUSWAVE todavía no tienen releases publicadas: por defecto sus actualizadores no instalan nada. TOOLS no tiene actualizador propio: esta ventana instala las releases de sus repositorios tras comprobarlas.", "Öffnet den Updater von HYDRA-UMC, URTC, A.R.M.O.R., EH3D, SYNWAVE oder NEXUSWAVE und fragt dessen Status ab. SYNWAVE und NEXUSWAVE haben noch keine veröffentlichten Releases: Standardmäßig installieren ihre Updater nichts. TOOLS hat keinen eigenen Updater: Dieses Fenster installiert die Releases seiner Repositorys, nachdem sie geprüft wurden.", "Ouvre l'outil de mise à jour de HYDRA-UMC, URTC, A.R.M.O.R., EH3D, SYNWAVE ou NEXUSWAVE et lui demande son état. SYNWAVE et NEXUSWAVE n'ont pas encore de version publiée : par défaut, leurs outils n'installent rien. TOOLS n'a pas d'outil propre : cette fenêtre installe les versions publiées de ses dépôts après les avoir vérifiées.", "Apre l'aggiornatore di HYDRA-UMC, URTC, A.R.M.O.R., EH3D, SYNWAVE o NEXUSWAVE e ne chiede lo stato. SYNWAVE e NEXUSWAVE non hanno ancora release pubblicate: per impostazione predefinita i loro aggiornatori non installano nulla. TOOLS non ha un aggiornatore proprio: questa finestra installa le release dei suoi repository dopo averle verificate.", "HYDRA-UMC、URTC、A.R.M.O.R.、EH3D、SYNWAVE、NEXUSWAVE のアップデーターを開き、それぞれの状態を問い合わせます。SYNWAVE と NEXUSWAVE にはまだ公開リリースがなく、既定ではそれぞれのアップデーターは何もインストールしません。TOOLS には専用のアップデーターがなく、この画面がリポジトリのリリースを検証してからインストールします。", "打开 HYDRA-UMC、URTC、A.R.M.O.R.、EH3D、SYNWAVE 或 NEXUSWAVE 的更新器并查询各自的状态。SYNWAVE 和 NEXUSWAVE 尚无正式发布版本：默认情况下它们的更新器不安装任何内容。TOOLS 没有自己的更新器：本窗口在校验后安装其仓库的发布版本。", "Abre o atualizador do HYDRA-UMC, do URTC, do A.R.M.O.R., do EH3D, do SYNWAVE ou do NEXUSWAVE e pede-lhe o estado. O SYNWAVE e o NEXUSWAVE ainda não têm releases publicadas: por omissão os seus atualizadores não instalam nada. O TOOLS não tem atualizador próprio: esta janela instala as releases dos seus repositórios depois de as verificar."),
    "about_version_label": ("Version", "Versión", "Version", "Version", "Versione", "バージョン", "版本", "Versão"),
    "about_author_label": ("Author", "Autor", "Autor", "Auteur", "Autore", "作者", "作者", "Autor"),
    "about_email_label": ("Email", "Correo", "E-Mail", "E-mail", "Email", "メール", "邮箱", "E-mail"),
    "about_license_label": ("License", "Licencia", "Lizenz", "Licence", "Licenza", "ライセンス", "许可证", "Licença"),
    "about_license": ("GNU General Public License v3.0 (GPL-3.0)", "Licencia Pública General de GNU v3.0 (GPL-3.0)", "GNU General Public License v3.0 (GPL-3.0)", "Licence publique générale GNU v3.0 (GPL-3.0)", "GNU General Public License v3.0 (GPL-3.0)", "GNU General Public License v3.0 (GPL-3.0)", "GNU 通用公共许可证 v3.0 (GPL-3.0)", "Licença Pública Geral GNU v3.0 (GPL-3.0)"),
    "open_github": ("Open on GitHub", "Abrir en GitHub", "Auf GitHub öffnen", "Ouvrir sur GitHub", "Apri su GitHub", "GitHub で開く", "在 GitHub 上打开", "Abrir no GitHub"),
    "close": ("Close", "Cerrar", "Schließen", "Fermer", "Chiudi", "閉じる", "关闭", "Fechar"),
}
MISSING_LANGUAGE = "en"


def keys() -> tuple[str, ...]:
    return tuple(_ROWS)


def text(language: str, key: str) -> str:
    """The text for a key in a language; English when the language is unknown, and the key itself when nothing matches."""
    row = _ROWS.get(key)
    if row is None:
        return key
    index = {code: position for position, (code, _name) in enumerate(LANGUAGES)}.get(language, 0)
    return row[index]
