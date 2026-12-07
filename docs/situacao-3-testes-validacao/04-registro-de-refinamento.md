# Registro de refinamento (sugestões → correções)

> ⚠️ Feedbacks vindos de **testes simulados (ilustrativos)**; os defeitos F-01 a F-04 foram reproduzidos e confirmados no sistema antes da correção.

| Feedback | Sugestão / bug | Pertinente? | Decisão | Arquivos alterados | Teste de regressão |
|---|---|---|---|---|---|
| F-01 | Busca não encontra "limao" / "LIMÃO" | Sim | **Corrigido**: busca ignora acentos e maiúsculas | `app/models/produto.py` (`normalizar`) | `test_busca_ignora_acentos_e_maiusculas` |
| F-02 | Carrinho recarrega a cada toque no + / − | Sim | **Corrigido**: envio agrupado após 700 ms sem toques, com indicação visual | `app/static/js/app.js`, `estilo.css` | `test_stepper_do_carrinho_agrupa_toques` (E2E) |
| F-03 | Datas em formato do banco e em UTC | Sim | **Corrigido**: filtro `data_br` mostra dd/mm/aaaa às HH:MM no horário de Brasília | `app/utils.py`, templates de pedidos e feedbacks | `test_data_br_converte_utc_para_brasilia`, `test_historico_do_pedido_mostra_data_brasileira` |
| F-04 | Mensagem cita "recuperar senha", que não existe | Sim | **Corrigido**: mensagem passou a ser "Use a opção Entrar." | `app/models/usuario.py`, `docs/.../03-ihc.md` (M07) | `test_rejeita_email_duplicado` |
| F-05 | Endereço automático pelo CEP | Sim, mas fora do escopo da v1.0 | **Backlog** (integração ViaCEP) | `01-escopo-revisado.md` | — |
| F-06 | Cupom de desconto e avaliação de sabores | Sim, mas fora do escopo da v1.0 | **Backlog** | `01-escopo-revisado.md` | — |

Critérios de pertinência: (1) está dentro do escopo da v1.0; (2) melhora a usabilidade ou corrige erro; (3) cabe no prazo.
