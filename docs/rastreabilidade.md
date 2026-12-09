# Rastreabilidade: teste automatizado → caso de teste manual / requisito

Versão testada: MyoHub, commit `715b54e` (`main` de 28/11/2026), API e app web em modo de demonstração.
Os casos CT-xx e os requisitos RF-xx são os da Entrega 1 (Plano de Teste e Relatório de Execução do MyoHub).

Resultado na última execução (`evidencias/`):

- **Passou**: o comportamento esperado foi observado.
- **Falha esperada (xfail)**: o teste reproduz um defeito aberto e falha, como esperado. O defeito aparece no
  relatório como `XFAIL`. Quando o defeito for corrigido, o teste passa a dar `XPASS`, e a suíte falha
  (`xfail_strict = true`), avisando que é hora de tirar a marcação.

## 1. Suíte de API (pytest + requests), pasta `testes/api/`

| Teste automatizado | Caso manual | Requisito | Operações | Itens cobertos | Resultado |
|---|---|---|---|---|---|
| `test_rf01_checkin.py::test_ct01_checkin_sem_sinais_mantem_o_plano` | CT-01 | RF-01 | O1, O2 | CE01, CE04, CE15, CE18 | Passou |
| `test_rf01_checkin.py::test_ct02_regiao_sem_intensidade_e_recusada` | CT-02 | RF-01 | O1 | CE17 | Falha esperada: BUG-05 |
| `test_rf01_checkin.py::test_ct03_intensidade_sem_regiao_e_recusada` | CT-03 | RF-01 | O1 | CE44 | Falha esperada: BUG-05 |
| `test_rf01_checkin.py::test_ct07_limites_das_horas_de_sono` (6 valores) | CT-07 | RF-01 | O1 | Fronteiras 0 e 24 h; CE02, CE03 | Passou |
| `test_rf01_checkin.py::test_ct08_a_ct11_limites_das_notas_de_1_a_5` (4 notas × 7 valores) | CT-08 a CT-11 | RF-01 | O1 | Fronteiras 1 e 5; CE05 a CE07 | Passou |
| `test_rf01_checkin.py::test_ct12_limites_da_intensidade_do_desconforto` (7 valores) | CT-12 | RF-01 | O1 | Fronteiras 1 e 10; CE09 a CE11 | Passou |
| `test_rf01_checkin.py::test_ct13_aceita_hoje_e_amanha` | CT-13 | RF-01 | O1 | CE18, CE19 | Passou |
| `test_rf01_checkin.py::test_ct13_recusa_data_futura` (2 datas) | CT-13 | RF-01 | O1 | CE20 | Falha esperada: BUG-04 |
| `test_rf02_desconforto.py::test_ct14_fronteira_entre_leve_e_moderada` (3 e 4) | CT-14 | RF-02 | O1, O2 | Fronteira 3/4; CE12, CE13, CE16 | Passou |
| `test_rf02_desconforto.py::test_ct15_intensidade_6_ainda_e_moderada` | CT-15 | RF-02 | O1, O2 | Fronteira 6/7; CE13 | Passou |
| `test_rf02_desconforto.py::test_ct15_intensidade_7_retira_o_exercicio` | CT-15 | RF-02 | O1, O2 | Fronteira 6/7; CE14 | Passou |
| `test_rf03_recuperacao.py::test_ct23_a_ct28_tabela_de_decisao` (R1 a R6) | CT-23 a CT-28 | RF-03 | O1, O2 | Regras R1 a R6 | Passou |
| `test_rf04_treino_leve.py::test_ct29_pergunta_e_aceite_aplicam_o_treino_leve` | CT-29 | RF-04 | O1, O2, O3 | TL1, TL2 | Passou |
| `test_rf04_treino_leve.py::test_ct30_recusar_mantem_o_plano` | CT-30 | RF-04 | O3 | TL3 | Passou |
| `test_rf04_treino_leve.py::test_ct31_aluno_muda_a_resposta_no_dia` | CT-31 | RF-04 | O3 | TL4, TL5 | Passou |
| `test_rf04_treino_leve.py::test_ct32_refazer_o_checkin_volta_a_perguntar` (2 estados) | CT-32 | RF-04 | O1, O2, O3 | TL6, TL13 | Passou |
| `test_rf04_treino_leve.py::test_ct33_responder_sem_checkin_e_recusado` | CT-33 | RF-04 | O3 | TL7 | Passou |
| `test_rf04_treino_leve.py::test_ct34_personal_nao_responde_pelo_aluno` (3 estados) | CT-34 | RF-04 | O3 | TL8 a TL10 | Passou |
| `test_rf04_treino_leve.py::test_ct35_segundo_dia_ruim_passa_a_decisao_ao_personal` | CT-35 | RF-04 | O1, O2 | TL11 | Passou |
| `test_rf04_treino_leve.py::test_ct36_aluno_nao_decide_quando_a_decisao_e_do_personal` | CT-36 | RF-04 | O3 | TL12 | Falha esperada: BUG-06 |
| `test_rf05_peso_medidas.py::test_ct16_limites_do_braco` (6 valores) | CT-16 | RF-05 | O8 | Fronteiras 10 e 100 cm; CE21 a CE23 | Passou |
| `test_rf05_peso_medidas.py::test_ct16_mensagem_informa_o_intervalo_aberto` (10 e 100) | CT-16 | RF-05 | O8 | Mensagem do intervalo aberto | Falha esperada: BUG-03 |
| `test_rf05_peso_medidas.py::test_ct17_limites_do_peso` (6 valores) | CT-17 | RF-05 | O9 | Fronteiras 20 e 350 kg; CE24 a CE26 | Passou |
| `test_rf05_peso_medidas.py::test_ct17_mensagem_informa_o_intervalo_aberto` (20 e 350) | CT-17 | RF-05 | O9 | Mensagem do intervalo aberto | Falha esperada: BUG-03 |
| `test_rf05_peso_medidas.py::test_peso_com_data_futura_e_recusado` | Novo (referência do BUG-04) | RF-05 | O9 | Data futura no peso | Passou |
| `test_rf06_series.py::test_ct04_tipo_de_serie` (dropset e cluster) | CT-04 | RF-06 | O7 | CE37, CE38 | Passou |
| `test_rf06_series.py::test_ct19_limites_da_carga` (6 valores) | CT-19 | RF-06 | O7 | Fronteiras 0 e 500 kg; CE27 a CE29 | Passou |
| `test_rf06_series.py::test_ct20_limites_do_rpe` (6 valores) | CT-20 | RF-06 | O7 | Fronteiras 0 e 10; CE30 a CE32 | Passou, exceto RPE 0,5: falha esperada (BUG-07) |
| `test_rf06_series.py::test_ct21_limites_das_repeticoes` (7 valores) | CT-21 | RF-06 | O7 | Fronteiras 0 e 500; CE33 a CE36 | Passou |
| `test_rf07_ciclo_do_plano.py::test_ct37_editar_cria_rascunho_e_aluna_continua_no_aprovado` | CT-37 | RF-07 | O4, O6 | TP1 | Passou (BUG-02 corrigido) |
| `test_rf07_ciclo_do_plano.py::test_ct37_aluna_nao_ve_rascunho_nem_pedindo_a_visao_do_personal` | Novo (regressão do BUG-02) | RF-07 | O6 | Parâmetro `visao` | Passou |
| `test_rf07_ciclo_do_plano.py::test_ct38_edicao_sobre_versao_desatualizada_e_recusada` | CT-38 | RF-07 | O4 | TP2, TP3 | Passou |
| `test_rf07_ciclo_do_plano.py::test_ct39_aprovar_rascunho_arquiva_o_vigente` | CT-39 | RF-07 | O5, O6 | TP4 | Passou |
| `test_rf07_ciclo_do_plano.py::test_ct39_aprovar_sem_rascunho_e_recusado` | CT-39 | RF-07 | O5 | TP5 | Passou |
| `test_rf07_ciclo_do_plano.py::test_ct40_rejeitar_arquiva_o_rascunho` | CT-40 | RF-07 | O10, O6, O5 | TP6, TP7 | Passou |
| `test_rf07_ciclo_do_plano.py::test_ct41_aluna_nao_aprova_nem_edita` | CT-41 | RF-07 | O5, O4 | TP8, TP9 | Passou |
| `test_rf08_teto_de_seguranca.py::test_ct05_grupo_sem_acento_conta_no_mesmo_teto` | CT-05 | RF-08 | O6, O4 | CE42 | Passou (BUG-01 corrigido) |
| `test_rf08_teto_de_seguranca.py::test_ct06_maiusculas_diferentes_contam_no_mesmo_teto` | CT-06 | RF-08 | O6, O4 | CE43 | Passou (BUG-01 corrigido) |
| `test_rf08_teto_de_seguranca.py::test_ct22_fronteira_de_20_series_semanais` (19, 20 e 21) | CT-22 | RF-08 | O6, O4 | Fronteira de 20; CE39 a CE41 | Passou |

Operações da API cobertas (Quadro 6 da Entrega 1): O1 a O10, ou seja, 10 operações em 9 rotas. Todas têm
verificação de status e de corpo, e todas têm ao menos um cenário de erro (403, 404, 409 ou 422).

## 2. Suíte de interface (Playwright), pasta `testes/ui/`

| Teste automatizado | Fluxo crítico | Caso manual | Requisito | Resultado |
|---|---|---|---|---|
| `test_ui01_checkin_e_treino_leve.py::test_ui01_checkin_sem_sinais_segue_o_plano` | UI-01 Check-in e treino do dia | CT-01 | RF-01 | Passou |
| `test_ui01_checkin_e_treino_leve.py::test_ui01_checkin_ruim_pergunta_e_aceite_aplica_o_treino_leve` | UI-01 | CT-29 | RF-03, RF-04 | Passou |
| `test_ui01_checkin_e_treino_leve.py::test_ui01_checkin_ruim_e_recusa_mantem_o_plano` | UI-01 | CT-30 | RF-04 | Passou |
| `test_ui02_medidas.py::test_ui02_registro_valido_aparece_na_lista` | UI-02 Registrar peso e medidas | Novo | RF-05 | Passou |
| `test_ui02_medidas.py::test_ui02_braco_com_10_cm_e_recusado` | UI-02 | CT-18 (recusa) | RF-05 | Passou |
| `test_ui02_medidas.py::test_ui02_ct18_mensagem_informa_o_intervalo_aberto` | UI-02 | CT-18 (mensagem) | RF-05 | Falha esperada: BUG-03 |
| `test_ui03_revisao_do_plano.py::test_ui03_aprovar_e_publicar_a_revisao` | UI-03 Revisão do plano pela personal | Novo (TP4 pela tela) | RF-07 | Passou |
| `test_ui03_revisao_do_plano.py::test_ui03_rejeitar_exige_motivo_e_arquiva` | UI-03 | Novo (TP6 pela tela) | RF-07 | Passou |

## 3. Suíte de unidade (extra), pasta `testes/unidade/`

| Arquivo de teste | Módulo do MyoHub | Requisito relacionado |
|---|---|---|
| `test_ajuste_diario.py` (20 testes) | `treino.domain.ajuste_diario` | RF-02, RF-03, RF-04 |
| `test_politica.py` (11 testes) | `treino.domain.politica` | RF-04 (quem decide) |
| `test_limites.py` (9 testes) | `treino.domain.limites` | Novo (limite de requisições) |
| `test_erros.py` (9 testes, 1 com falha esperada: BUG-03) | `treino.api.erros` | RF-05 (mensagens) |
| `test_sessao_do_dia_com_mocks.py` (4 testes) | `treino.api.rotas.sessoes` (com dublês) | RF-04 (O2) |
