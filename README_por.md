<!-- =============================================================================
ELECTRO-HOBBY-3D-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/ELECTRO_HOBBY_3D_BANNER.svg" alt="ELECTRO-HOBBY-3D-UPDATER banner" width="100%">
</p>

# <img src="images/brand/png/icon-64.png" alt="" width="40" height="40" align="absmiddle"> ELECTRO-HOBBY-3D-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | 🇵🇹 <b>Português</b></p>

### Uma linha de comandos e uma janela para os ecossistemas da Electro Hobby 3D: escolhe um sistema, descarrega e atualiza os seus pacotes com o atualizador que esse sistema já tem

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Stack-Python%203.10%2B-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/Languages-8-00E5FF.svg" alt="Languages">
  <img src="https://img.shields.io/badge/Version-0.2.5-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-4CAF50.svg" alt="Maturity">
</p>

---

**Verificação de honestidade - o que funciona hoje:** isto é um despachante fino, não uma quinta implementação da descoberta de ecossistemas: não tem lógica própria de análise de manifestos, instalação ou atualização. Quatro dos ecossistemas têm o seu próprio atualizador, que encontra os seus projetos pelo manifesto `<ecossistema>.project.json` de cada repositório; esta ferramenta instala os quatro como dependências fixadas e executa o que escolhes como um processo à parte (`status` para todos ao mesmo tempo). O despacho e os comandos que constrói estão testados (passam 291 testes, com um executor de processos simulado). `status --ecosystem all` foi executado a sério contra uma cópia real de três dos ecossistemas e `install` uma vez a partir de um ambiente limpo (um projeto clonado, construído, testado e promovido pelo atualizador do A.R.M.O.R.); o responsável já atualizou programas reais com esta ferramenta, sem registo de quais; a passagem ao atualizador do EH3D foi acrescentada a partir dos testes desse atualizador e não foi executada por esta ferramenta contra uma cópia real. O TOOLS é a exceção: não tem pacote atualizador, por isso um módulo desta ferramenta instala a release mais recente dos seus repositórios depois de verificar o que cada release publica; está testado com releases inventadas e ainda nenhum programa do TOOLS foi instalado ou atualizado a sério com ele.

---

> **Estado de segurança (safety) e de segurança informática:** substitui ficheiros na tua máquina através dos atualizadores que executa, por isso só faz o que cada um deles faz, um projeto de cada vez e após uma confirmação pedida por esta ferramenta (`--yes` para scripts; sem terminal nada é executado sem ela). Não executa nada sozinho, nunca atualiza «tudo através dos ecossistemas» e não controla nenhuma máquina. Cada atualizador está fixado a um commit revisto, nunca a um ramo que se move; o que uma revisão tem de ter para ser instalada é regra de cada atualizador, e por omissão os quatro fixados só instalam revisões ou releases assinadas. No TOOLS é esta ferramenta que transfere das releases do GitHub para uma pasta própria, nunca por cima de uma cópia do código-fonte, e só usa um ficheiro se o SHA-256 publicado (e, no monitor, a assinatura Ed25519) coincidir.

## 📋 Num relance

| | |
|---|---|
| Versão | `0.2.5` |
| Maturidade | Funcional |
| Tecnologia | Python 3.10+ / hydra-umc-updater / urtc-updater / eh3d-updater / armor-updater |
| Destino | O PC de quem o usa |
| Em hardware real | Não aplicável: nada aqui corre em hardware |

**Ir para:** [Visão geral](#-visão-geral) · [Arquitetura](#-arquitetura) · [Segurança e proteção](#-segurança-e-proteção) · [Interfaces](#-interfaces) · [Configuração](#-configuração) · [Início rápido](#-início-rápido) · [Testes](#-testes) · [Resolução de problemas](#-resolução-de-problemas) · [Estrutura do repositório](#-estrutura-do-repositório) · [Projetos relacionados](#-projetos-relacionados)

## 🚦 Estado do projeto

Cada linha é uma parte deste repositório e a luz diz até onde chega hoje. É escrita com o que o repositório consegue demonstrar (testes, compilações, execuções), não com o que está previsto.

🟢 Feito e verificado · 🟡 Funciona, com limites conhecidos · 🟠 Feito a meio ou ainda por verificar · 🔴 Por fazer ou a não funcionar

| Área | Estado | O que significa aqui |
|---|---|---|
| Software | 🟡 | Um despachante fino: não tem lógica própria de descoberta, instalação ou atualização e passa `--ecosystem hydra-umc\|urtc\|armor\|eh3d` ao atualizador de cada ecossistema, que instala como dependências fixadas. O TOOLS é a exceção: um módulo desta ferramenta instala as releases dos seus repositórios. |
| Testes | 🟢 | Passam 291 testes (`pytest`) contra um executor de processos simulado; outros seis são ignorados quando o PySide6 não está instalado, e mais dois fora do Windows. |
| Uso real | 🟠 | `status` foi executado contra uma cópia real de três dos ecossistemas e `install` uma vez a partir de um ambiente limpo; o responsável já atualizou programas reais com ela, sem registo de quais. Ainda nenhuma release do TOOLS foi instalada com esta ferramenta. |
| Janela | 🟡 | A janela (um cartão por ecossistema, um registo, oito idiomas) abre o atualizador próprio de cada ecossistema; os seus textos e as suas regras de threads estão testados, o resto só à mão. O TOOLS não tem janela própria: o seu cartão instala ou atualiza os programas após uma confirmação. |
| Integração | 🟠 | A passagem ao atualizador do EH3D foi acrescentada a partir dos testes desse atualizador e não foi executada por este despachante contra uma cópia real. |
| Segurança | 🟡 | Cada sub-atualizador está fixado a um commit revisto, nunca a um ramo que se move; cada execução é um processo à parte com limite de tempo; por omissão os quatro atualizadores fixados só instalam o que está assinado, e não houve revisão independente. As releases do TOOLS só são usadas se o SHA-256 coincidir, e a do monitor também com uma assinatura válida; a assinatura de uma release de APK é exigida por omissão (`require_apk_signature`). |
| Hardware real | 🟡 | O responsável por manutenção usa-o no seu próprio computador com os seus repositórios reais. |
| Documentação | 🟢 | README em oito idiomas, verificado em cada alteração contra o manifesto e o registo de alterações. |

## 🎯 Visão geral

* **Uma ferramenta, cinco ecossistemas:** [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC-UPDATER), [URTC](https://github.com/JuanenRac/URTC-UPDATER), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-UPDATER) e [EH3D](https://github.com/JuanenRac/EH3D-UPDATER) têm cada um o seu atualizador, testado no seu próprio repositório. Este projeto não reimplementa nada disso: instala os quatro como dependências e passa `--ecosystem hydra-umc|urtc|armor|eh3d` ao que corresponde.
* **A descoberta fica em cada atualizador:** cada ecossistema encontra os seus projetos pelo manifesto de cada repositório (`hydra-umc.project.json`, `urtc.project.json`, `armor.project.json`, `eh3d.project.json`), por isso um repositório novo aparece no seu ecossistema por ter um manifesto e nada nesta ferramenta enumera os projetos. O manifesto desta ferramenta, `electro-hobby-3d.project.json`, não pertence a nenhum dos ecossistemas por desenho.
* **Dependências fixadas e revistas:** `pyproject.toml` fixa cada atualizador a um commit revisto, nunca a um `main` que se move. `versions` mostra a versão instalada de cada um e assinala os que estão atrás do GitHub.
* **Um processo à parte de cada vez:** cada chamada executa `python -m <módulo desse ecossistema> --cli ...` como o seu próprio interpretador; vários programas argparse que podem chamar `sys.exit()` estragar-se-iam uns aos outros num só processo. Cada um é iniciado sem a pasta atual no caminho dos módulos (`-P`; o mesmo à mão no Python 3.10) e, a partir da linha de comandos, na sua pasta pessoal, pelo que um módulo colocado num espaço de trabalho não é executado em vez de um atualizador.
* **Atualizadores encontrados instalados:** outro pacote `<nome>-updater` do mesmo responsável instalado neste Python recebe em execução o seu próprio cartão e valor de `--ecosystem`, e é executado como os outros. Está desligado enquanto não for pedido: `ELECTRO_HOBBY_3D_UPDATER_PLUGINS=1` ou `"plugins": true` no ficheiro de definições liga-o. Experimentado apenas com pacotes inventados nos testes.
* **Atualizadores extra próprios:** não há nenhum até os indicar em `~/.electro_hobby_3d_updater_extras.json` (`ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` indica outro ficheiro): `{"extras": [{"name": "example-updater", "enabled": false, "source": "D:/repositories/EXAMPLE-UPDATER", "commit": "<40>", "version": "1.0.0"}]}`. Uma entrada fica desligada enquanto `enabled` não for `true`. Com `source` (uma pasta que contém o seu repositório, ou um endereço `https://`), `commit` (um identificador de commit completo) e `version`, o `install-updaters` instala-o; sem eles, instala-o você. `display_name`, `tags`, `accent` e `stripes` dizem como é o seu cartão. A lista instala código com as suas permissões: ponha nela só aquilo em que confia. Experimentado apenas com atualizadores inventados nos testes.
* **O TOOLS instala-se a partir das releases:** `status`, `install` e `update` abrangem o monitor do GitHub Actions, a sua aplicação Android e a sua aplicação Wear OS. A release do monitor é verificada (assinatura de `SHA256SUMS` e depois SHA-256) e atualizada pelo seu próprio atualizador publicado, que pergunta antes de mudar algo; o APK é verificado e guardado, para ser instalado à mão no telemóvel; uma release que não publica nada instalável (hoje a do Wear OS) é apresentada como tal. Os programas ficam em `~/ElectroHobby3D/tools`.
* **Uma versão nova que não arranca não é mantida:** o monitor de uma release é arrancado a partir do zip antes de se mexer em algo (versão e ajuda, com pastas próprias vazias, sem servidor) e novamente depois de o seu atualizador correr; se não arrancar, ou se a atualização for cortada (falha de energia, janela fechada), repõe-se o que estava instalado, logo ou na execução seguinte. A instalação é primeiro copiada para `.previous/` e a versão que falhou é movida para `.failed/`: nada teu é apagado. O `install-updaters` faz o mesmo com os quatro atualizadores, reinstalando o commit anterior. Um APK não é executado neste computador, por isso não há nada para arrancar: os APK anteriores ficam. **Assinaturas de APK:** o `SHA256SUMS.ed25519.sig` de uma release é sempre verificado; uma release sem ele não instala nada. `require_apk_signature` está ligado por omissão; desligado, essa release é aceite com um aviso. Experimentado só com releases inventadas, não em equipamento real.
* **O que é guardado pode ser reposto:** `restore-backup --ecosystem tools <projeto>` (`--list`, `--backup NOME`) repõe uma versão anterior de um programa TOOLS e guarda a que lá estava; `clean-backups --ecosystem tools` (`--keep N`, `--dry-run`) remove as cópias mais antigas. O espaço livre é verificado antes de copiar ou descomprimir o monitor, o que é feito fica registado em `actions.log` na pasta dos programas (sem caminhos, tamanho limitado), e a lista de releases pedida ao GitHub é guardada durante alguns minutos e depois só se pergunta se mudou; quando o limite por hora se esgota, indica quando voltar a tentar.
* **`status --ecosystem all`:** executa as verificações de estado dos cinco ecossistemas ao mesmo tempo, imprime cada relatório inteiro numa ordem fixa e diz quais falharam sem parar no primeiro.
* **`install` e `update` precisam sempre de um ecossistema e de um nome de projeto:** não há «atualizar tudo em todos os ecossistemas», a mesma posição de cada atualizador.
* **Uma janela:** sem argumentos, uma janela Qt Quick mostra um cartão por ecossistema e um registo, abre o atualizador próprio de cada ecossistema e pede-lhe o seu estado, em oito idiomas. O TOOLS não tem janela própria: o seu cartão instala ou atualiza os programas após uma confirmação.

### 📦 Sem o GitHub (por omissão)

A ferramenta trabalha com os repositórios de uma pasta deste computador, ou de uma partilha de rede: `versions` e `pins` leem-nos e nada consulta o GitHub.

* **`install-updaters`** instala cada um dos quatro atualizadores a partir do seu repositório local exatamente no commit que o `pyproject.toml` fixa (o identificador de um commit designa o seu conteúdo, por isso é o código revisto). Não descarrega outras dependências, e um atualizador mais recente do que o fixado fica como está, salvo com `--allow-downgrade`.
* Os projetos **EH3D** são instalados pelo EH3D-UPDATER (0.1.3 ou posterior) a partir das versões assinadas, na sua própria pasta, por isso o `--workspace` só lhe é passado se o indicar.
* Os atualizadores dos outros três ecossistemas têm as suas próprias origens; esta ferramenta apenas os executa. Nada disto foi ainda executado a sério: está coberto por testes.
* As releases do **TOOLS** também seguem o `update_source`: com `local` são lidas de `<local_root>/<repository>/dist/release-X.Y.Z/` (ou `<local_root>/<repository>/release-X.Y.Z/`), com `github` do GitHub, e são verificadas da mesma forma; uma pasta local não indica se uma release é preliminar. `status --offline` não pergunta nada. Uma pasta local que não existe, ou que não contém nenhuma pasta de release, é uma falha que diz onde se procurou (e não «sem releases publicadas»); uma pasta `release-X.Y.Z-github` também é lida quando não há a pasta sem sufixo.

Definições em `~/.electro_hobby_3d_updater_settings.json`: `update_source` (`local`, por omissão, ou `github`) e `local_root` (por omissão a pasta que contém esta); `ELECTRO_HOBBY_3D_UPDATER_UPDATE_SOURCE` e `ELECTRO_HOBBY_3D_UPDATER_LOCAL_ROOT` têm prioridade. Um espelho definido com `source_base_url` continua a ser usado.

```bash
pip install -e . --no-deps
electro-hobby-3d-updater install-updaters --dry-run
electro-hobby-3d-updater install-updaters
electro-hobby-3d-updater versions
electro-hobby-3d-updater status --ecosystem eh3d
```

## 🧩 Papel no Electro Hobby 3D

O ELECTRO-HOBBY-3D-UPDATER é a quinta peça da família de atualizadores da Electro Hobby 3D e está acima dos ecossistemas: envolve os outros quatro em vez de substituir algum. É o único sítio onde quem trabalha com mais de um ecossistema pode ver todos e escolher qual atualizar.

## 🏛️ Arquitetura

<p align="center">
  <img src="images/architecture.svg" alt="Arquitetura de ELECTRO-HOBBY-3D-UPDATER: quem o usa, o que contém e de que depende" width="100%">
</p>

Como as partes deste repositório se encaixam: quem o usa, o que contém e de que depende. A imagem é desenhada a partir de `docs/architecture.json` e verificada com o código.

## 🔒 Segurança e proteção

| Ameaça | Defesa |
|---|---|
| Um `main` móvel ou comprometido de um atualizador a chegar a esta ferramenta | cada atualizador está fixado em `pyproject.toml` a um commit revisto, nunca a um ramo; para passar a um mais recente revê-se primeiro e muda-se aqui a fixação |
| Um atualizador a estragar outro | cada chamada executa o atualizador como o seu próprio processo de interpretador (`python -m <módulo> --cli ...`), nunca importado neste, por isso nenhum pode mudar os argumentos, o estado ou a saída de outro |
| Um atualizador que bloqueia (um pedido de credenciais do git, uma rede morta) | um limite de tempo em cada execução: 900 s para `status` e 7200 s para `install` e `update`, alterável com `--timeout-seconds` (0 significa sem limite) |
| Uma alteração em massa indesejada | `install` e `update` recebem exatamente um ecossistema e um nome de projeto e recusam `--ecosystem all`; esta ferramenta pergunta antes de executar o atualizador (`--yes` para omitir), e sem terminal não executa nada sem `--yes` |
| Olhar para a pasta errada | a área de trabalho é sempre reenviada de forma explícita (por omissão a pasta-mãe desta ferramenta), porque de outro modo um atualizador instalado procuraria no ambiente virtual desta e não encontraria nada em silêncio |
| Um commit de origem desconhecida | fica a cargo de cada atualizador: por omissão os quatro fixados só instalam revisões ou releases assinadas |
| A falha de um ecossistema a esconder os outros | `status --ecosystem all` executa-os todos, imprime cada relatório e nomeia os que falharam |
| Uma release do TOOLS alterada ou que não coincide | o monitor exige uma assinatura Ed25519 válida de `SHA256SUMS` contra a chave fixada aqui e somas SHA-256 coincidentes; o APK exige o SHA-256 coincidente, uma assinatura correta, que só pode faltar se `require_apk_signature` estiver desligado; caso contrário nada é instalado |

**O que não é defendido:** esta ferramenta executa o que cada atualizador faz, com os teus direitos, incluindo o script de compilação do projeto que instalas; o atualizador do A.R.M.O.R. ainda estraga a sua própria instalação quando se atualiza a si mesmo, por isso atualiza o ARMOR-UPDATER à mão; e a ferramenta não teve revisão independente. Comunica uma vulnerabilidade em privado (ver [SECURITY.md](SECURITY.md)). O APK só é tão fiável quanto a release que o publica com a sua soma.

## 🔌 Interfaces

| Interface | O que é | Onde |
|---|---|---|
| Linha de comandos | `electro-hobby-3d-updater` com `status`, `install`, `update` e `versions`; para o EH3D também `check`, `restore-backup`, `clean-backups`, `signature` e `source` (com `--ecosystem eh3d`; `check` sai com 10 quando há algo a atualizar); `--version`; `install` e `update` perguntam primeiro (`--yes` omite a pergunta); códigos de saída 0, 1 (uma execução falhou ou esgotou o tempo, a resposta foi não, ou `versions`/`pins` não conseguiu verificar algo), 2 (`versions`/`pins`: algo está atrasado), 64 (utilização errada, ou era preciso confirmar e não há terminal) e 130 (Ctrl+C) | `main.py` Para `tools`, `install` e `update` recebem o nome do repositório; `--preview` não muda nada. |
| Janela | sem argumentos abre uma janela Qt Quick (um cartão por ecossistema e um registo); precisa do extra opcional `PySide6` | `qt_gui.py`, `qml/Main.qml` O TOOLS não tem janela própria: o seu cartão instala ou atualiza os programas após uma confirmação. |
| Para cada atualizador | um processo à parte: `python -m <hydra_umc_updater.main, urtc_updater.main, armor_updater.main ou eh3d_updater.main> --cli <ação> [projeto] --workspace <pasta>` | `ecosystems.py` Para o TOOLS: `python -m electro_hobby_3d_updater.tools_ecosystem`. |
| GitHub | `versions` lê o `pyproject.toml` do repositório de cada atualizador em `main` para comparar versões; nada mais | `main.py` Para o TOOLS, com `github`, lê as releases de cada repositório e transfere os seus ficheiros. |

## ⚙️ Configuração

Não é preciso configurar nada; as opções da linha de comandos são toda a configuração, e tudo o resto pertence a cada atualizador.

| Opção | Por omissão | Gama | O que faz |
|---|---|---|---|
| `--ecosystem` | nenhum | `hydra-umc`, `urtc`, `armor`, `eh3d` ou `tools`, ou o de um atualizador encontrado instalado; `all` só para `status` | que atualizador faz o trabalho |
| `--workspace` | a pasta-mãe desta ferramenta | uma pasta | a área de trabalho que cada atualizador percorre (sempre reenviada) |
| `tools_folder` no ficheiro de definições / `ELECTRO_HOBBY_3D_UPDATER_TOOLS_FOLDER` / `--workspace` | `~/ElectroHobby3D/tools` | uma pasta | onde os programas do TOOLS são instalados |
| `require_apk_signature` no ficheiro de definições / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_SIGNATURE` | ligado | ligado ou desligado; só um não claro (0, false, no, off) o desliga | uma release de APK sem assinatura de `SHA256SUMS` não instala nada |
| `require_apk_certificate` no ficheiro de definições / `ELECTRO_HOBBY_3D_UPDATER_REQUIRE_APK_CERTIFICATE` | ativado | ativado ou desativado; só um não claro (0, false, no, off) o desativa | um APK que não declare o certificado das versões não instala nada (a assinatura em si é verificada pelo telemóvel) |
| `apk_certificate_sha256` no ficheiro de definições / `ELECTRO_HOBBY_3D_UPDATER_APK_CERTIFICATE_SHA256` | o certificado das versões | uma impressão digital SHA-256 | outro certificado a exigir, para o dia em que a chave mude |
| `start_timeout_seconds` no ficheiro de definições | 60 | segundos, mais de 0 e menos de 3600 | quanto pode demorar um monitor novo a responder à verificação de arranque |
| `--offline` (`status`, `versions`) | desativado | ativado ou desativado | saltar a verificação do GitHub |
| `plugins` no ficheiro de definições / `ELECTRO_HOBBY_3D_UPDATER_PLUGINS` | desligado | ligado ou desligado; só um sim claro (1, true, yes, on) na variável, ou `true` no ficheiro | se são acrescentados outros atualizadores encontrados instalados |
| `~/.electro_hobby_3d_updater_extras.json` / `ELECTRO_HOBBY_3D_UPDATER_EXTRAS_FILE` | sem ficheiro: nada de extra | um ficheiro JSON com uma lista `extras`; cada entrada desligada salvo se `enabled` for `true` | os seus atualizadores extra |
| `source_base_url` em `~/.electro_hobby_3d_updater_settings.json` / `ELECTRO_HOBBY_3D_UPDATER_SOURCE_BASE` | os repositórios locais | um endereço `https://` ou uma pasta deste computador | de onde `versions` lê o `pyproject.toml` de cada atualizador (`<base>/<repositório>/main/pyproject.toml`, ou `<pasta>/<repositório>/pyproject.toml`), para um espelho; qualquer outro valor não é usado. As dependências fixadas são descarregadas pelo git, por isso `git config url.<espelho>.insteadOf https://github.com/` envia-as também para um espelho, e o commit fixado tem de continuar a coincidir |
| `--timeout-seconds` | 900 para `status`, 7200 para `install` e `update` | um número de segundos; 0 ou menos significa sem limite | parar um atualizador que não terminou |
| as fixações | quatro commits em `pyproject.toml` | um commit revisto de cada atualizador | que código de atualizador se instala; só muda depois de rever um mais recente |

As fixações desta versão são HYDRA-UMC-UPDATER 0.6.4, URTC-UPDATER 0.4.1, ARMOR-UPDATER 0.3.1 e EH3D-UPDATER 0.1.8.

## 🚀 Início rápido

Precisa de Python 3.10 ou mais recente; a janela precisa também do PySide6.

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

`run.bat` / `run.sh` sem argumentos abrem a janela. `install` e `update` precisam de um ecossistema e de um nome de projeto, escrito como o manifesto desse ecossistema o declara.

## 🧪 Testes

A suite tem 291 testes que passam (`pytest tests`), e mais seis que são ignorados quando o PySide6 não está instalado, e mais dois fora do Windows. Correm contra um executor de processos simulado, sem rede nem subprocessos reais, e cobrem: o registo tem os cinco ecossistemas por ordem, um atualizador encontrado instalado é acrescentado sem ser importado (só se for pedido), tal como um extra da sua lista depois de ligado, e de um que diz não ter release publicada avisa-se antes de o executar; `status` executa o módulo certo e reenvia `--offline`; `status --ecosystem all` executa cada ecossistema uma vez, imprime-os por ordem, executa-os ao mesmo tempo e nunca pára na primeira falha; `install` e `update` precisam de um ecossistema e de um projeto e recusam `all`; um atualizador que falha passa o seu próprio código de saída; a área de trabalho é por omissão a pasta-mãe; `versions` informa as versões instaladas, assinala um atualizador atrasado e nunca contacta o GitHub com `--offline`; um atualizador que bloqueia é parado com uma mensagem clara e um limite de tempo de zero significa sem limite; e os textos da janela existem nos oito idiomas. A CI executa `python tools/ci_validate.py` (manifesto, versão, registo de alterações e paridade dos README) e depois `python tools/build_test.py`, que compila cada fonte e executa a suite. A CI executa também a suite em Python 3.10 e 3.13, a mais antiga e a mais recente que o pacote promete, e um teste em `tools/` verifica que o código continua a ser lido pela gramática da mais antiga. Os testes do TOOLS usam releases inventadas e abrangem as verificações de assinatura e somas, zips perigosos, instalação, atualização, pré-visualização e a recusa de instalar sobre uma cópia do código-fonte.

## 🏗️ Compilação e publicação

A versão vive em `pyproject.toml`, em `electro-hobby-3d.project.json` e no pacote, e cada versão tem a sua entrada em [CHANGELOG.md](CHANGELOG.md). `build.sh` / `build.bat` criam um ambiente virtual, instalam esta ferramenta com os seus quatro atualizadores fixados e verificam-na por compilação; `build-test.sh` / `build-test.bat` fazem o mesmo e depois executam a suite; `test.sh` / `test.bat` executam só os testes, cada um num painel em direto, e nenhum altera a versão. As versões são publicadas no GitHub; a ferramenta instala-se a partir deste repositório e não está no PyPI.

## 🩺 Resolução de problemas

| Sintoma | O que fazer |
|---|---|
| Um ecossistema não indica projetos | O atualizador procura na área de trabalho pastas vizinhas com o seu manifesto; passa `--workspace` com a pasta que contém os repositórios. |
| `versions` diz que um atualizador está ATRÁS (código de saída 2) | As fixações são deliberadas: revê o commit mais recente desse atualizador, põe-no em `pyproject.toml`, sobe a versão desta ferramenta e reinstala. |
| A janela não abre | Precisa do PySide6: `pip install -e ".[gui]"`; a linha de comandos funciona sem ele. |
| Um atualizador demorou demasiado | Foi parado ao atingir o limite (900 s para `status`, 7200 s para `install` e `update`); um `install` ou `update` pode ter ficado a meio, por isso executa primeiro `status`; sobe-o com `--timeout-seconds`, ou 0 para não ter limite. |
| O ARMOR-UPDATER estraga-se depois de se atualizar a si mesmo | A sua instalação editável aponta para a sua pasta de preparação: atualiza o ARMOR-UPDATER à mão e executa de novo `build.bat` / `build.sh`. |

## 📂 Estrutura do repositório

<p align="center">
  <img src="images/repository-structure.svg" alt="Estrutura do repositório ELECTRO-HOBBY-3D-UPDATER" width="100%">
</p>

<details>
<summary>Versão em texto da árvore</summary>

```text
ELECTRO-HOBBY-3D-UPDATER/
├── src/electro_hobby_3d_updater/
│   ├── ecosystems.py                            o único sítio que nomeia os ecossistemas
│   ├── plugins.py                               os outros atualizadores encontrados instalados
│   ├── extras.py                                os atualizadores extra listados por cada um
│   ├── main.py                                  a linha de comandos, o despacho e as versões
│   ├── children.py                              como o texto dos atualizadores é escrito e lido
│   ├── local.py                                 sem o GitHub: a origem local e install-updaters
│   ├── tools_ecosystem.py                       TOOLS: verifica, instala e atualiza as suas releases
│   ├── rollback.py                              verificação de arranque de uma versão nova e o regresso à anterior
│   ├── qt_gui.py qml/                           a janela Qt Quick e o seu QML
│   ├── i18n.py                                  as palavras da janela em oito idiomas
│   └── assets/                                  o ícone do programa
├── tests/                                       o despacho contra um executor de processos simulado
├── docs/                                        os dados das imagens de Arquitetura e Estrutura
├── tools/                                       CI, construção, README e imagens
├── images/                                      banner e as imagens de Arquitetura e Estrutura do repositório
├── .github/                                     fluxos de CI e de publicação, modelos de issues e pull requests
├── build.sh build.bat                           venv, instalação editável e verificação num painel em direto
├── build-test.sh build-test.bat                 o mesmo, e depois a suite de testes real
├── run.sh run.bat                               abre a janela, ou a linha de comandos com argumentos
├── bump*.py                                     os scripts que sobem a versão
├── electro-hobby-3d.project.json                o manifesto: versão, papel e maturidade
├── pyproject.toml                               o pacote e os quatro atualizadores fixados
├── CHANGELOG.md                                 o que mudou em cada versão
├── AGENTS.md                                    as regras para quem altera o repositório
├── SECURITY.md SUPPORT.md                       como comunicar uma vulnerabilidade e onde perguntar
└── CONTRIBUTING.md CODE_OF_CONDUCT.md LICENSE   como contribuir, o código de conduta e a licença
```

</details>

## 🗺️ Roteiro e limites conhecidos

**Limites conhecidos hoje**

* o responsável já atualizou programas reais com esta ferramenta, sem registo de quais; está registado um só `install`; `status` foi executado contra uma cópia real de três ecossistemas.
* Ainda nenhum programa do TOOLS foi instalado ou atualizado a sério com esta ferramenta, e a janela desta alteração só foi carregada sem ecrã.
* A passagem ao EH3D-UPDATER não foi executada por esta ferramenta contra uma cópia real.
* Não há «atualizar tudo em todos os ecossistemas», por desenho.
* Saber se um commit tem de estar assinado fica a cargo de cada atualizador, e o atualizador do A.R.M.O.R. estraga a sua própria instalação quando se atualiza a si mesmo.
* A ferramenta não teve revisão independente e não está no PyPI.

**A seguir**

* Executar `status`, `install` e `update` dos projetos EH3D por esta ferramenta numa cópia real.
* Mover as fixações para commits revistos mais recentes dos quatro atualizadores à medida que publiquem.
* Executar `update` a sério num ecossistema e registar o que aparecer.

## 🌍 Idiomas

O README e os textos existem em inglês, espanhol, francês, italiano, alemão, chinês, japonês e português europeu.

## 🔗 Projetos relacionados

Esta ferramenta é a quinta peça da família de atualizadores de JuanenRac (Electro Hobby 3D); envolve os outros quatro em vez de substituir algum:

* [HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER): deteta, instala e atualiza os repositórios do HYDRA-UMC
* [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER): deteta, instala e atualiza os repositórios do URTC
* [ARMOR-UPDATER](https://github.com/JuanenRac/ARMOR-UPDATER): deteta, instala e atualiza os repositórios do A.R.M.O.R.
* [EH3D-UPDATER](https://github.com/JuanenRac/EH3D-UPDATER): deteta, instala e atualiza os repositórios do EH3D
* [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC), [URTC](https://github.com/JuanenRac/URTC), [A.R.M.O.R.](https://github.com/JuanenRac/ARMOR-COMMON), [EH3D](https://github.com/JuanenRac/EH3D-DOCS): os quatro ecossistemas com atualizador próprio

## 📚 Documentação

* [Registo de alterações](CHANGELOG.md): cada versão, o que mudou e o que foi encontrado.
* [Âmbito](docs/SCOPE.md): para que serve o programa, o que não fará e o que nunca decide.
* [Requisitos](docs/REQUIREMENTS.md): o registo das capacidades, o estado de cada uma e o teste que a mostra.
* [Estado](docs/STATUS.md): o que existe, o que falta e o que continua em aberto.
* [Modelo de ameaças](docs/THREAT_MODEL.md): o que o programa protege, em que não confia e o que fica em aberto.
* [Ainda não](docs/NOT_YET.md): boas ideias que ficam fora desta versão.
* [Regras para alterar o repositório](AGENTS.md): as regras para quem altera o repositório.
* [Contribuir](CONTRIBUTING.md), [Política de segurança](SECURITY.md) e [Suporte](SUPPORT.md).
* A documentação do atualizador próprio de cada ecossistema vive no seu repositório (ver Projetos relacionados).

## 🤝 Contribuir e comunidade

* Antes de um pull request execute `python -m pytest tests -q` e `python tools/ci_validate.py`: ambos têm de passar. Consulte [CONTRIBUTING.md](CONTRIBUTING.md) e o [código de conduta](CODE_OF_CONDUCT.md).
* O README existe em oito idiomas: uma alteração ao texto faz-se nos oito ficheiros, e as duas imagens são desenhadas a partir de `docs/architecture.json` e `docs/structure.json` com `tools/make_architecture.py` e `tools/make_structure.py`.
* Esta ferramenta tem de continuar a ser um despachante: a lógica que descobre, instala ou atualiza pertence ao atualizador do ecossistema, não a esta, e um ecossistema novo é uma alteração de uma linha em `ecosystems.py`.
* Comunique uma vulnerabilidade em privado: [SECURITY.md](SECURITY.md). Perguntas, ideias e relatórios: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENÇA

Software: GPL-3.0-or-later. Ver [LICENSE](LICENSE). Os projetos de hardware da suite usam a CERN OHL-S.
