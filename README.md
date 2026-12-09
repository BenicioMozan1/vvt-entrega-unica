# Testes funcionais automatizados do MyoHub

[![testes](https://github.com/BenicioMozan1/vvt-entrega-unica/actions/workflows/testes.yml/badge.svg)](https://github.com/BenicioMozan1/vvt-entrega-unica/actions/workflows/testes.yml)

Entrega Única (Entregas 2 e 3) de ESTCMP069 Verificação, Validação e Testes, UEA/EST, 2026/02.
Professor: Jonathas Silva dos Santos.
Equipe: Aglison Silva, Benicio Mozan, Davi Guilherme e Thiago Simões.

O sistema testado é o mesmo da Entrega 1, o **MyoHub**, no commit `715b54e` (`main` de 28/11/2026).
Este repositório guarda só os testes. O MyoHub é baixado para a pasta `myohub/`, que fica fora do git, e o
repositório de origem dele não é alterado.

| Suíte | Ferramenta | Onde | O que cobre |
|---|---|---|---|
| Interface (UI) | Playwright (Python) | `testes/ui/` | 3 fluxos críticos: check-in e treino leve, peso e medidas, revisão do plano pela personal |
| API | pytest + requests | `testes/api/` | 10 operações (O1 a O10) e os 41 casos da Entrega 1, com status, corpo e cenários de erro |
| Unidade (extra) | pytest + coverage.py | `testes/unidade/` | 5 módulos do MyoHub, com dublês (mocks) para repositório e relógio |

- Rastreabilidade (teste → caso manual ou requisito): [`docs/rastreabilidade.md`](docs/rastreabilidade.md)
- Relatório de qualidade (métricas, defeitos e análise): [`docs/relatorio-de-qualidade.md`](docs/relatorio-de-qualidade.md)
- Evidência de execução: [`evidencias/`](evidencias/)

## Pré-requisitos

- **Python 3.12**. No Windows, use o instalador do python.org e marque "Add to PATH".
- **Node.js 22** (com npm), para o app web do MyoHub.
- **Git**, e **acesso de leitura ao repositório do MyoHub** (`DaviAssuncaoPinheiro/tcc`, privado).
- Portas 8000 (API) e 8081 (app web) livres.

Não precisa de Supabase, de chave do Gemini nem de nenhuma conta. O MyoHub roda em modo de demonstração,
com banco em memória e os usuários fictícios da Entrega 1: a aluna Ana Ribeiro e a personal Camila Souza.

## Instalação (uma vez)

O script cria a cópia do MyoHub em `myohub/`, no commit testado, o ambiente Python em `.venv/`, instala o
Chromium do Playwright e as dependências do app web.

Windows (PowerShell, na pasta do repositório):

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\preparar.ps1
# Já tem um clone do MyoHub na máquina? Use ele como origem (só é lido, nada nele muda):
# .\scripts\preparar.ps1 -Origem C:\caminho\do\clone\tcc
```

Linux ou macOS:

```bash
bash scripts/preparar.sh
# ou: bash scripts/preparar.sh /caminho/do/clone/tcc
```

## Executar

**1. Suba o MyoHub** (API em modo demo e app web). O script espera os dois responderem.

```powershell
.\scripts\subir_myohub.ps1        # Windows: abre duas janelas; feche as duas para parar
```

```bash
bash scripts/subir_myohub.sh      # Linux/macOS; para parar: bash scripts/parar_myohub.sh
```

**2. Rode as suítes.** Cada uma gera um relatório HTML e um JUnit XML em `relatorios/`.

| Suíte | Windows | Linux/macOS |
|---|---|---|
| Unidade (não precisa do passo 1) | `.\scripts\testar.ps1 unidade` | `bash scripts/testar.sh unidade` |
| API | `.\scripts\testar.ps1 api` | `bash scripts/testar.sh api` |
| UI | `.\scripts\testar.ps1 ui` | `bash scripts/testar.sh ui` |
| As três | `.\scripts\testar.ps1` | `bash scripts/testar.sh` |

Também dá para chamar o pytest direto, com o `.venv` ativado: `pytest -m api`, `pytest -m ui`, `pytest -m unidade`.
Para ver o navegador durante a suíte de UI, defina `HEADED=1` antes de rodar.

Variáveis opcionais:

| Variável | Padrão | Uso |
|---|---|---|
| `MYOHUB_API` | `http://127.0.0.1:8000` | endereço da API |
| `MYOHUB_WEB` | `http://localhost:8081` | endereço do app web |
| `UI_TIMEOUT_MS` | `60000` | tempo máximo de espera de cada passo da UI |
| `CHROME_PATH` | (Chromium do Playwright) | usar outro Chrome ou Chromium |

### Como ler o resultado

- `passed`: o comportamento esperado foi observado.
- `xfailed`: falha esperada. O teste reproduz um **defeito aberto** (BUG-03 a BUG-07) e falhou como esperado. O
  motivo aparece no relatório.
- `XPASS` ou `failed`: algo mudou. Se um defeito marcado for corrigido, o teste passa a dar `XPASS`, e a suíte
  falha de propósito (`xfail_strict`), para alguém tirar a marcação.

Na execução de referência: 168 passaram, 12 falhas esperadas e 0 falhas (`evidencias/`).

## Como os testes funcionam

- **Independentes.** Antes de cada teste de API e de UI, a base é reiniciada com
  `POST /app/demo/seed?reinicial=1`, a mesma regra do plano da Entrega 1 (Quadro 5).
- **Usuários.** O modo demo identifica o usuário pelo cabeçalho `X-Demo-Usuario`: `aluno-demo-regular` é a Ana
  e `personal-demo` é a Camila.
- **Datas.** "Hoje" é o dia no fuso do produto (America/Sao_Paulo), o mesmo que o MyoHub usa.
- **UI sem espera fixa.** Toda sincronização é por `expect` do Playwright, e os seletores são papéis e rótulos de
  acessibilidade (`button`, `tab`, `textbox`). A tela do fim de cada teste vai para `relatorios/capturas/`.
- **Nomes.** Os testes de API levam o número do caso manual (`test_ct29_...`). As operações do cliente seguem o
  Quadro 6 da Entrega 1 (`testes/apoio/myohub.py`: O1 = `registrar_checkin`, O2 = `treino_do_dia` e assim por diante).

## Extras

| Item extra | Onde está | Evidência |
|---|---|---|
| Testes de unidade | `testes/unidade/`: 53 testes em 5 módulos (`ajuste_diario`, `politica`, `limites`, `erros`, rota `sessoes`) | `evidencias/unidade.html` |
| Cobertura de código | coverage.py nos módulos testados: 95% (97%, 100%, 100% e 82%) | `evidencias/cobertura/cobertura.txt` e `evidencias/cobertura/index.html`* |
| Mocks ou stubs | `testes/unidade/test_sessao_do_dia_com_mocks.py`: o repositório (Supabase) vira `Mock`, e o relógio e a leitura do plano usam `patch`. `test_erros.py` usa `MagicMock` para o `Request` | `evidencias/unidade.html` |
| Pipeline de CI/CD | `.github/workflows/testes.yml`: as três suítes a cada push e pull request, com badge no topo | aba Actions do GitHub, artefato `relatorios` |
| Mutation testing | mutmut em `politica` e `limites` (`scripts/mutacao.sh`): 60 de 66 mutantes mortos (90,9%) | `evidencias/mutacao.txt` |
| Relatório de qualidade | métricas, defeitos com status de correção e análise crítica | `docs/relatorio-de-qualidade.md` |

\* As páginas da cobertura que mostram o código-fonte de cada módulo foram retiradas de `evidencias/`, porque o
código é do autor do MyoHub, num repositório privado. Ao rodar `testar unidade`, o relatório completo sai em
`relatorios/cobertura/`.

### Pipeline de CI

O workflow baixa o MyoHub do repositório privado `DaviAssuncaoPinheiro/tcc`. Para isso, cadastre um token de
leitura em **Settings → Secrets and variables → Actions** com o nome `MYOHUB_TOKEN`. Use um *fine-grained
personal access token* de quem tem acesso ao repositório, com permissão "Contents: Read-only".

### Mutation testing

O mutmut roda em Linux ou macOS (no Windows, use o WSL): `bash scripts/mutacao.sh`. O resultado vai para
`relatorios/mutacao.txt`.

## Estrutura

```
.github/workflows/testes.yml   pipeline de CI
docs/                          rastreabilidade e relatório de qualidade
evidencias/                    relatórios da execução de referência (HTML, JUnit XML, cobertura, capturas)
mutacao/                       configuração do mutmut
scripts/                       preparar, subir/parar o MyoHub, testar e mutacao (.ps1 e .sh)
testes/apoio/myohub.py         cliente da API (O1 a O10), usuários fictícios e datas
testes/api/                    suíte de API, um arquivo por requisito (RF-01 a RF-08)
testes/ui/                     suíte de interface, um arquivo por fluxo (UI-01 a UI-03)
testes/unidade/                suíte de unidade (extra)
```
