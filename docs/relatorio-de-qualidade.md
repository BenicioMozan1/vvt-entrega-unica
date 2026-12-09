# Relatório de qualidade

Sistema: MyoHub, commit `715b54e` (`main` de 28/11/2026). API e app web rodando em modo de
demonstração (banco em memória, IA substituída pelos dublês do próprio projeto).
Execução de referência: 06/12/2026, Linux, Python 3.12, Chromium. Os relatórios brutos estão em `evidencias/`.

## 1. Métricas consolidadas

| Suíte | Ferramenta | Execuções | Passaram | Falha esperada (defeito aberto) | Falharam | Tempo |
|---|---|---|---|---|---|---|
| Unidade | pytest | 53 | 52 | 1 | 0 | 2 s |
| API | pytest + requests | 119 | 109 | 10 | 0 | 8 s |
| Interface | Playwright | 8 | 7 | 1 | 0 | 29 s |
| **Total** | | **180** | **168** | **12** | **0** | **39 s** |

Os testes parametrizados contam uma execução por valor. O CT-07, por exemplo, gera seis execuções, uma
para cada valor-limite.

| Indicador | Valor |
|---|---|
| Casos manuais da Entrega 1 automatizados | 41 de 41 (CT-01 a CT-41) |
| Requisitos com ao menos um teste automatizado | 8 de 8 (RF-01 a RF-08) |
| Operações de API cobertas | 10 (O1 a O10), todas com cenário de erro |
| Fluxos de interface | 3 (check-in e treino leve, peso e medidas, revisão do plano) |
| Cobertura de código (módulos testados na unidade) | 95% (304 instruções, 15 sem cobertura) |
| Mutation testing (`politica` e `limites`) | 60 de 66 mutantes mortos (90,9%) |

Cobertura por módulo (coverage.py, `evidencias/cobertura/index.html`):

| Módulo | Instruções | Cobertura |
|---|---|---|
| `treino.domain.ajuste_diario` | 203 | 97% |
| `treino.domain.politica` | 18 | 100% |
| `treino.domain.limites` | 38 | 100% |
| `treino.api.erros` | 45 | 82% |

## 2. Defeitos e status de correção

A Entrega 1 testou o commit `a3fb67f`, que não existe no repositório do MyoHub. A comparação abaixo foi feita
reexecutando, no `715b54e`, os mesmos casos que reprovaram na Entrega 1.

| ID | Descrição | Severidade | Status no `715b54e` | Como foi verificado |
|---|---|---|---|---|
| BUG-01 | O teto de 20 séries ignorava o mesmo grupo escrito de outro jeito | Alta | **Corrigido** | CT-05 e CT-06 passam; CT-22 como regressão |
| BUG-02 | A aluna via o plano em rascunho | Alta | **Corrigido** | CT-37 passa; teste de regressão com `visao=personal` |
| BUG-03 | A mensagem de peso e medidas diz "entre 10 e 100 cm", contradizendo o limite exclusivo | Média | Aberto | Falha esperada em CT-16, CT-17, CT-18 (tela) e no teste de unidade de `erros` |
| BUG-04 | O check-in diário aceita data futura | Média | Aberto | Falha esperada em CT-13 (depois de amanhã e daqui a um ano) |
| BUG-05 | Desconforto incompleto é aceito e ignorado | Média | Aberto | Falha esperada em CT-02 e CT-03 |
| BUG-06 | A aluna aplica o treino leve depois que a decisão passou à personal | Média | Aberto | Falha esperada em CT-36 |
| BUG-07 | RPE 0,5 é recusado ("Informe o RPE entre 1 e 10, ou 0 quando não informado."), mas o RF-06 aceita de 0 a 10 | Baixa | **Novo**, aberto | Falha esperada em CT-20 (valor 0,5) |

Sobre o BUG-07: o sistema passou a seguir uma regra própria (RN07: escala de 1 a 10, com 0 para "não
informado"), que diverge do RF-06 consolidado na Entrega 1. A divergência pode ser resolvida de dois jeitos:
corrigir o código ou atualizar o RF-06. A severidade é baixa porque nenhuma escala de RPE usada na prática tem 0,5.

Comportamentos que mudaram desde a Entrega 1 e não são defeito:

- **CT-37 e CT-39:** a numeração de versão do plano não começa mais em 1. Aprovar também gera uma versão nova
  (rascunho v3 vira aprovado v4). Os testes conferem a relação entre as versões, e não o número absoluto.
- **CT-39:** a mensagem do segundo "aprovar" ganhou uma orientação no fim ("Atualize a tela para ver a versão
  atual."). O teste confere o início da frase, que é o especificado.
- **CT-05:** a violação sai como `volume_limitado:quadriceps:21:20`, sem acento no nome do grupo. Como o RF-08
  manda ignorar acentos, o teste compara sem acento.

## 3. Análise crítica

**O que a automação trouxe.** Os 41 casos manuais da Entrega 1 rodam em menos de um minuto, com a base
reiniciada antes de cada um. A Entrega 1 já pedia isso (Quadro 5), e manualmente era o passo mais sujeito a
erro. A reexecução mostrou que os dois defeitos de severidade alta foram corrigidos e revelou um defeito novo
(BUG-07). Pela recomendação do Quadro 27, a versão `715b54e` atende o critério de saída: não há defeito de
severidade alta em aberto. Os quatro defeitos médios continuam e estão marcados para reteste automático. Quando
um deles for corrigido, o teste correspondente passa a dar `XPASS` e a suíte falha de propósito, para alguém
tirar a marcação.

**Qualidade dos testes.** Cada teste reinicia a base (`POST /app/demo/seed?reinicial=1`) e não depende da ordem.
A interface é sincronizada só por espera de estado (`expect` do Playwright e `esperar_ate`), sem `sleep`. Os
seletores são os rótulos de acessibilidade e os papéis que o próprio app declara (`button`, `tab`, `textbox`),
e não classes CSS geradas. O mutation testing deixou vivos 6 mutantes em `limites.py`
(`evidencias/mutacao.txt`). Eles mostram quatro buracos nos testes:

- Não conferem a mensagem de `LimiteExcedido`.
- Não testam o instante exato em que as janelas de um minuto e de um dia viram (`<` contra `<=`, `>=` contra `>`).
- Começam o relógio em 0, e aí `agora - m` e `agora + m` dão o mesmo resultado.
- Não provam que o `Balde` separa os usuários.

Esses são os próximos testes a escrever.

**Limitações.**

1. Os testes rodam no modo de demonstração: repositório em memória e IA por dublês. O comportamento do
   Supabase real (políticas RLS, concorrência) e o do Gemini ficam fora, como já estavam fora do escopo da
   Entrega 1 (Quadro 3).
2. A interface é testada no app web (Expo para web), não no app nativo Android ou iOS.
3. As datas são relativas a "hoje" no fuso do produto (America/Sao_Paulo), porque o seed do MyoHub acompanha o
   relógio. A data de referência fixa da Entrega 1 (22/09/2026) virou "hoje".
4. O repositório do MyoHub é privado. Para rodar os testes, e para a CI, é preciso ter acesso de leitura a ele.
5. A UI-03 usa a aluna Marina Costa, a única do seed com uma revisão semanal pendente. Os demais testes usam a
   Ana Ribeiro, como na Entrega 1.
