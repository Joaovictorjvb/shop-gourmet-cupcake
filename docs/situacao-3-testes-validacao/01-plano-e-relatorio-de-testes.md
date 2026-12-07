# Situação 3 — Plano e relatório de testes (verificação e validação)

## 1. Estratégia
| Nível | Ferramenta | O que verifica | Arquivos |
|---|---|---|---|
| Unidade (back-end) | pytest | Regras dos Models: validações, frete, estoque, pagamento, máquina de estados | `tests/unit/` |
| Integração (back-end) | pytest + cliente de teste do Flask | Rotas, sessão, CSRF, permissões, fluxo de compra | `tests/integration/` |
| Unidade (front-end) | node:test | Máscaras de CEP, telefone, cartão e validade em `app.js` | `tests/frontend/` |
| Interface / E2E (front-end) | Playwright (Chromium, tela de celular 390×844) | Telas reais, JavaScript, responsividade, ausência de erros no console | `tests/e2e/` |
| Validação por pares | Formulário `/feedback` + tabela do relatório | Uso real por 5 colegas | `02-formulario-validacao-por-pares.md` |

**Como executar**
```bash
pip install -r requirements-dev.txt && playwright install chromium
pytest --cov=app                      # unidade + integração + E2E
node --test tests/frontend/mascaras.test.js
EVIDENCIAS=docs/situacao-3-testes-validacao/evidencias pytest tests/e2e   # salva prints
```

## 2. Resultado da execução (02/12/2026, após o refinamento)
- **pytest**: 61 testes, **61 aprovados**, 0 falhas (≈17 s). Inclui 4 testes de regressão dos feedbacks F-01 a F-03.
- **node:test**: 4 testes, **4 aprovados**.
- **Cobertura de código** (`pytest-cov`): **91%** do pacote `app` (meta RNF05: ≥ 80%).

| Módulo | Cobertura |
|---|---|
| models/usuario.py | 97% |
| models/pagamento.py | 95% |
| models/db.py | 94% |
| models/pedido.py | 87% |
| models/produto.py | 86% |
| controllers/* | 79% a 100% |
| utils.py, catalogo.py, erros.py, feedback.py | 100% |

## 3. Casos de teste (rastreados às histórias de usuário)

| ID | História | Caso | Esperado | Teste automatizado | Resultado |
|---|---|---|---|---|---|
| CT01 | US01 | Abrir a vitrine | 10 produtos ativos; sem rolagem horizontal no celular | `test_vitrine_lista_produtos`, `test_vitrine_responsiva_sem_rolagem_horizontal` | ✅ |
| CT02 | US01 | Filtrar categoria "Veganos" / buscar "chocolate" | Só itens da categoria / que contêm o termo | `test_filtra_por_categoria_e_busca` | ✅ |
| CT03 | US01 | Buscar termo inexistente | "Nenhum cupcake encontrado" | `test_busca_sem_resultado_mostra_mensagem` | ✅ |
| CT04 | US02 | Somar itens e frete | 2×9,90 + 10,90 = 30,70 + 7,00 = 37,70 | `test_carrinho_soma_itens_e_frete` | ✅ |
| CT05 | US02 | Frete grátis | < 80 → R$ 7,00; ≥ 80 → grátis | `test_frete_gratis_a_partir_de_80` | ✅ |
| CT06 | US02 | Quantidade acima do estoque / do limite | Mensagens M10 e M11 | `test_carrinho_respeita_estoque_e_limite`, `test_carrinho_atualizar_remover_e_limite` | ✅ |
| CT07 | US03 | Cadastro válido e login | Conta criada, senha em hash, "Olá, Ana" | `test_cria_usuario_com_senha_criptografada`, `test_cadastro_e_login` | ✅ |
| CT08 | US03 | Dados inválidos no cadastro | Mensagem do campo (nome, e-mail, senha) | `test_rejeita_dados_invalidos` (4 casos), `test_cadastro_com_senhas_diferentes` | ✅ |
| CT09 | US03 | E-mail duplicado / senha errada | M07 / M08 | `test_rejeita_email_duplicado`, `test_login_invalido_mostra_erro` | ✅ |
| CT10 | US03 | Validação no navegador e máscara | Erro antes de enviar; "(11) 91234-5678" | `test_validacao_no_navegador_e_mascaras`, `mascaras.test.js` | ✅ |
| CT11 | US03 | Criar conta durante o checkout | Volta ao checkout com o carrinho | `test_criar_conta_no_checkout_mantem_carrinho` | ✅ (após correção D-02) |
| CT12 | US04 | Compra com Pix | Pedido "confirmado", código PIX, estoque baixado | `test_pedido_pix_confirma_e_baixa_estoque`, `test_fluxo_de_compra_completo` | ✅ |
| CT13 | US04 | Cartão recusado | Mensagem M17; nenhum pedido gravado | `test_cartao_recusado_nao_grava_pedido`, `test_compra_completa_com_cartao` | ✅ |
| CT14 | US04 | Cartão inválido, vencido, CVV errado | M15 / M16 / CVV | `test_validacao_de_cartao` (4 casos), `test_luhn` | ✅ |
| CT15 | US04 | CEP inválido no checkout | M13, dados preservados | `test_checkout_com_cep_invalido_mantem_dados` | ✅ |
| CT16 | US04 | Checkout sem login | Redireciona para login | `test_checkout_exige_login` | ✅ |
| CT17 | US05 | Acompanhar etapas | Linha do tempo com etapas concluídas | `test_admin_atualiza_status_e_cliente_acompanha` | ✅ |
| CT18 | US06 | Pular etapa de status | Bloqueado (M21) | `test_maquina_de_estados_e_cancelamento_devolve_estoque` | ✅ |
| CT19 | US06 | Fluxo até "entregue" com dinheiro | Pagamento passa a "aprovado" | `test_fluxo_completo_ate_entrega_aprova_dinheiro` | ✅ |
| CT20 | US07 | Cadastrar produto válido / inválido | Salva / rejeita preço 0, estoque −1 etc. | `test_cria_produto_aceita_virgula_no_preco`, `test_rejeita_produto_invalido` (5 casos), `test_admin_altera_status_e_cadastra_produto` | ✅ |
| CT21 | US07 | Produto inativo | Some da vitrine, continua no painel | `test_produto_inativo_some_da_vitrine` | ✅ |
| CT22 | US08 | Cliente cancela pedido | Status "cancelado", estoque devolvido | `test_cliente_cancela_pedido_pelo_app` | ✅ |
| CT23 | US09 | Feedback com snapshot | Gravado e visível no painel | `test_formulario_de_feedback_com_snapshot`, `test_formulario_de_feedback` | ✅ |
| CT24 | US09 | Snapshot que não é imagem | Rejeitado (M22) | `test_feedback_rejeita_arquivo_que_nao_e_imagem` | ✅ |
| CT25 | RNF02 | POST sem token CSRF | 400 | `test_post_sem_csrf_e_rejeitado` | ✅ (após correção D-01) |
| CT26 | RNF02 | Redirecionamento para site externo | Bloqueado | `test_redirect_externo_e_bloqueado` | ✅ |
| CT27 | RNF02 | Cliente abre pedido de outro / área admin | 403 | `test_cliente_nao_ve_pedido_de_outro`, `test_area_admin_bloqueada_para_cliente` | ✅ |
| CT28 | RNF02 | Endereço de outro cliente no pedido | Rejeitado | `test_pedido_rejeita_endereco_de_outro_cliente` | ✅ |
| CT30 | Feedback F-01 | Buscar "limao" e "LIMÃO" | Encontra "Limão Siciliano" | `test_busca_ignora_acentos_e_maiusculas` | ✅ |
| CT31 | Feedback F-02 | Tocar 3× no + do carrinho | Um único envio, quantidade 4 | `test_stepper_do_carrinho_agrupa_toques` | ✅ |
| CT32 | Feedback F-03 | Ver histórico do pedido | Data dd/mm/aaaa às HH:MM (Brasília) | `test_data_br_converte_utc_para_brasilia`, `test_historico_do_pedido_mostra_data_brasileira` | ✅ |
| CT29 | RNF01 | Página inexistente | 404 amigável com volta à vitrine | `test_produto_inexistente_retorna_404_amigavel`, `test_pagina_404_amigavel` | ✅ |

## 4. Evidências
Capturas geradas automaticamente pelos testes E2E em `evidencias/`:
`01-vitrine.png`, `02-cadastro-validacao.png`, `03-carrinho.png`, `04-checkout-cartao-recusado.png`, `05-pedido-confirmado.png`, `06-painel-admin.png`, `07-rastreamento.png`, `08-formulario-feedback.png`, `09-erro-404.png`.
