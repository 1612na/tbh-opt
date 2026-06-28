# TBH Bot

Bot de automação para **TBH: Task Bar Hero** (Steam) — um idle RPG que roda como uma janela na taskbar do Windows. O jogo não resolve duas tarefas repetitivas de forma eficiente, então o bot cuida delas por você:

1. **Abrir chests** — detecta chests fechados na tela (normal, rare e boss) e clica neles.
2. **Stash All quando o inventário enche** — detecta quando o inventário do herói está cheio e clica em "Stash All" automaticamente, trocando de aba da stash se a aba atual também estiver cheia.

## Como funciona

O bot não usa coordenadas fixas de tela. A cada ciclo, ele:

1. Tira um screenshot da área de trabalho (via `mss`).
2. Procura por elementos conhecidos (ícones de chest, botão "Stash All", indicadores de inventário cheio) usando *template matching* do OpenCV — comparando recortes de imagem salvos em `assets/templates/` contra o screenshot atual.
3. Decide a próxima ação com base no que foi encontrado (abrir chest, esvaziar inventário, ou esperar).
4. Executa a ação com cliques de mouse simulados (`pyautogui`), com pequenos delays e retorno automático do cursor pra posição original — pra não tomar o controle do mouse por muito tempo enquanto você usa o PC.

Como a detecção é por imagem (não por coordenada fixa), o bot funciona mesmo que a janela do jogo seja movida entre monitores ou de posição na tela.

## Arquitetura

O projeto segue Clean Architecture, em camadas que não conhecem as de fora:

```
src/
├── domain/          # Entidades puras (GameState, ChestType, ChestSighting)
├── application/     # Casos de uso e contratos (BotDecision, interfaces, StashAttemptTracker)
├── infrastructure/  # Implementações concretas (captura de tela, detecção de imagem, mouse)
└── interfaces/       # Adapters que combinam detecção + ação (ChestClicker, StashClicker, StashTabSwitcher)
```

`main.py` é o ponto de entrada: monta todas as peças (via `config.yaml`) e roda o loop principal.

## Pré-requisitos

- Windows (o bot usa APIs específicas do Windows via `mss`/`pyautogui` para multi-monitor)
- Python 3.10+
- O jogo **TBH: Task Bar Hero** instalado e em execução

## Instalação

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## ⚠️ Calibração necessária (importante!)

Os templates em `assets/templates/` e os offsets em `config.yaml` foram capturados numa máquina específica, com uma resolução/escala de tela específica. **Eles provavelmente não vão bater perfeitamente em outra máquina.** Antes de usar:

1. **Templates de imagem** (`assets/templates/*.png`): são recortes de tela do próprio jogo (ícones de chest normal/rare/boss, botão "Stash All", indicadores de inventário cheio). Se a detecção não funcionar, recapture esses recortes a partir do seu próprio jogo e substitua os arquivos.
2. **`screen_capture.monitor_index`**: qual monitor capturar (`0` = todos os monitores combinados — recomendado se você move a janela do jogo entre telas).
3. **`stash_tabs.offsets`**: posição das 6 abas da stash, calculada como deslocamento fixo a partir do botão "Stash All". Precisa ser remedido se a UI do jogo renderizar em outra escala.
4. **`detection.confidence_threshold`**: se a detecção falhar ou der falso positivo, ajuste esse valor (0.0 a 1.0).

Sem essa calibração, o bot pode simplesmente não encontrar nada (mais seguro) ou clicar no lugar errado.

## Como rodar

**Opção 1 — duplo clique:** dá duplo-clique em `start_bot.bat`. Abre uma janela mostrando os logs em tempo real e salvando tudo em `bot_log.txt`.

**Opção 2 — manual:**
```powershell
.\.venv\Scripts\python.exe -u main.py
```

**Para parar o bot:**
- `Ctrl+C` na janela do terminal, ou
- mova o mouse para o **canto superior esquerdo da tela** (failsafe do `pyautogui` — interrompe qualquer ação imediatamente).

### Estatísticas no log

Além do log de cada ação (`[chest:tipo] clicando em (...)`, `[stash] clicando em (...)`), o bot imprime um resumo periódico (a cada `loop.stats_summary_interval_minutes`, padrão 10 minutos) e também ao ser interrompido:

```
[stats] Tempo de execucao: 1h23m45s | Chests abertos: normal=12, rare=5, boss=1 (total=18, 9.7/h) | Cliques em Stash All: 6 | Trocas de aba: 1
```

## Rodando os testes

```powershell
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

## Limitações conhecidas

- O template `boss_chest_icon.png` é opcional — se o arquivo não existir em `assets/templates/`, esse tipo de chest é simplesmente ignorado (sem erro).
- Se **todas as 6 abas da stash** estiverem cheias ao mesmo tempo, o bot fica ciclando entre elas indefinidamente sem conseguir esvaziar o inventário — nesse caso é necessário esvaziar a stash manualmente.
