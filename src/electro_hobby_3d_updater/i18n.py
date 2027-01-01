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
    "subtitle": ("One window for all the ecosystems. Each one is checked, installed and updated by its own updater; TOOLS from the releases of its repositories.", "Una ventana para todos los ecosistemas. Cada uno se comprueba, instala y actualiza con su propio actualizador; TOOLS, desde las releases de sus repositorios.", "Ein Fenster für alle Ökosysteme. Jedes wird von seinem eigenen Updater geprüft, installiert und aktualisiert; TOOLS aus den Releases seiner Repositorys.", "Une seule fenêtre pour tous les écosystèmes. Chacun est vérifié, installé et mis à jour par son propre outil ; TOOLS depuis les versions publiées de ses dépôts.", "Una finestra per tutti gli ecosistemi. Ciascuno viene controllato, installato e aggiornato dal proprio aggiornatore; TOOLS dalle release dei suoi repository.", "すべてのエコシステムを1つの画面で。各エコシステムは専用のアップデーターが確認・インストール・更新し、TOOLS はリポジトリの公開リリースから行います。", "一个窗口管理所有生态系统。各自由其专用更新器检查、安装和更新；TOOLS 则来自其仓库的发布版本。", "Uma janela para todos os ecossistemas. Cada um é verificado, instalado e atualizado pelo seu próprio atualizador; o TOOLS a partir das releases dos seus repositórios."),
    "open": ("Open its updater", "Abrir su actualizador", "Updater öffnen", "Ouvrir son outil", "Apri il suo aggiornatore", "アップデーターを開く", "打开其更新器", "Abrir o seu atualizador"),
    "check": ("Check status", "Comprobar estado", "Status prüfen", "Vérifier l'état", "Controlla lo stato", "状態を確認", "检查状态", "Verificar estado"),
    "check_all": ("Check all", "Comprobar todos", "Alle prüfen", "Tout vérifier", "Controlla tutti", "すべて確認", "检查全部", "Verificar todos"),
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
    "tag_plugin": ("Installed as an add-on", "Instalado como complemento", "Als Erweiterung installiert", "Installé comme module complémentaire", "Installato come componente aggiuntivo", "アドオンとしてインストール済み", "已作为插件安装", "Instalado como complemento"),
    "tag_tools": ("Tools for the work itself: the GitHub Actions monitor", "Herramientas del propio trabajo: el monitor de GitHub Actions", "Werkzeuge für die Arbeit selbst: der GitHub-Actions-Monitor", "Outils du travail lui-même : le moniteur GitHub Actions", "Strumenti per il lavoro stesso: il monitor di GitHub Actions", "作業のためのツール：GitHub Actions モニター", "工作本身的工具：GitHub Actions 监视器", "Ferramentas do próprio trabalho: o monitor do GitHub Actions"),
    "get_latest": ("Get latest", "Poner al día", "Aktualisieren", "Mettre à jour", "Aggiorna", "最新にする", "获取最新版", "Obter versões"),
    "confirm_tools": ("Get the latest release of each tool (from the local releases or from GitHub, as set), check it, and install or update it in this folder? A new monitor that does not start is not kept: the previous one stays or is put back.", "¿Obtener la última release de cada herramienta (de las releases locales o de GitHub, según el ajuste), comprobarla e instalarla o actualizarla en esta carpeta? Un monitor nuevo que no arranca no se conserva: queda o se restaura el anterior.", "Die neueste Release jedes Werkzeugs holen (aus den lokalen Releases oder von GitHub, je nach Einstellung), prüfen und in diesem Ordner installieren oder aktualisieren? Ein neuer Monitor, der nicht startet, wird nicht behalten: der bisherige bleibt oder wird wiederhergestellt.", "Obtenir la dernière version de chaque outil (des versions locales ou de GitHub, selon le réglage), la vérifier et l'installer ou la mettre à jour dans ce dossier ? Un nouveau moniteur qui ne démarre pas n'est pas conservé : le précédent reste en place ou est rétabli.", "Ottenere l'ultima release di ogni strumento (dalle release locali o da GitHub, secondo l'impostazione), verificarla e installarla o aggiornarla in questa cartella? Un nuovo monitor che non si avvia non viene tenuto: resta o viene ripristinato quello precedente.", "各ツールの最新リリースを（設定に応じてローカルのリリースまたは GitHub から）取得して検証し、このフォルダーにインストールまたは更新しますか？起動しない新しいモニターは残しません。以前のものがそのまま残るか、元に戻されます。", "按设置从本地发布版本或 GitHub 获取每个工具的最新版本，校验后在此文件夹中安装或更新吗？无法启动的新版监视器不会保留：保留或恢复之前的版本。", "Obter a release mais recente de cada ferramenta (das releases locais ou do GitHub, conforme a definição), verificá-la e instalá-la ou atualizá-la nesta pasta? Um monitor novo que não arranca não é mantido: fica ou é reposto o anterior."),
    "unpublished": ("No published releases yet: installs nothing by default", "Sin releases publicadas: por defecto no instala nada", "Noch keine Releases: installiert standardmäßig nichts", "Aucune version publiée : n'installe rien par défaut", "Nessuna release pubblicata: di norma non installa nulla", "公開リリースなし：既定では何もインストールしません", "尚无正式发布版本：默认不安装任何内容", "Sem releases publicadas: por omissão não instala nada"),
    "copy_log": ("Copy the log", "Copiar el registro", "Protokoll kopieren", "Copier le journal", "Copia il registro", "ログをコピー", "复制日志", "Copiar o registo"),
    "busy_folder": ("The folder is not changed while something is running", "La carpeta no se cambia mientras hay algo en marcha", "Der Ordner wird nicht geändert, solange etwas läuft", "Le dossier n'est pas changé tant qu'une action est en cours", "La cartella non si cambia mentre qualcosa è in corso", "処理の実行中はフォルダーを変更できません", "有任务运行时不能更改文件夹", "A pasta não é alterada enquanto há algo em curso"),
    "close_busy": ("Something is still running. Closing now cuts it off.", "Todavía hay algo en marcha. Cerrar ahora lo corta.", "Es läuft noch etwas. Wird jetzt geschlossen, bricht es ab.", "Une action est encore en cours. Fermer maintenant l'interrompt.", "C'è ancora qualcosa in corso. Chiudendo ora lo si interrompe.", "まだ処理中です。今閉じると中断されます。", "仍有任务在运行。现在关闭会中断它。", "Ainda há algo em curso. Fechar agora interrompe-o."),
    "keep_open": ("Keep it open", "Dejar abierta", "Offen lassen", "Laisser ouverte", "Lascia aperta", "開いたままにする", "保持打开", "Manter aberta"),
    "close_anyway": ("Close anyway", "Cerrar igualmente", "Trotzdem schließen", "Fermer quand même", "Chiudi comunque", "それでも閉じる", "仍然关闭", "Fechar mesmo assim"),
    "menu_about": ("About", "Acerca de", "Info", "À propos", "Informazioni", "バージョン情報", "关于", "Acerca de"),
    "about_tagline": ("One window for all the ecosystems", "Una ventana para todos los ecosistemas", "Ein Fenster für alle Ökosysteme", "Une fenêtre pour tous les écosystèmes", "Una finestra per tutti gli ecosistemi", "すべてのエコシステムをひとつの画面で", "一个窗口管理所有生态系统", "Uma janela para todos os ecossistemas"),
    "about_description": ("Opens the updater of each ecosystem and asks it for its status. TOOLS has no updater of its own: this window installs the releases of its repositories after checking them.", "Abre el actualizador de cada ecosistema y le pide su estado. TOOLS no tiene actualizador propio: esta ventana instala las releases de sus repositorios tras comprobarlas.", "Öffnet den Updater jedes Ökosystems und fragt dessen Status ab. TOOLS hat keinen eigenen Updater: Dieses Fenster installiert die Releases seiner Repositorys, nachdem sie geprüft wurden.", "Ouvre l'outil de mise à jour de chaque écosystème et lui demande son état. TOOLS n'a pas d'outil propre : cette fenêtre installe les versions publiées de ses dépôts après les avoir vérifiées.", "Apre l'aggiornatore di ogni ecosistema e ne chiede lo stato. TOOLS non ha un aggiornatore proprio: questa finestra installa le release dei suoi repository dopo averle verificate.", "各エコシステムのアップデーターを開き、状態を問い合わせます。TOOLS には専用のアップデーターがなく、この画面がリポジトリのリリースを検証してからインストールします。", "打开每个生态系统的更新器并查询其状态。TOOLS 没有自己的更新器：本窗口在校验后安装其仓库的发布版本。", "Abre o atualizador de cada ecossistema e pede-lhe o estado. O TOOLS não tem atualizador próprio: esta janela instala as releases dos seus repositórios depois de as verificar."),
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
