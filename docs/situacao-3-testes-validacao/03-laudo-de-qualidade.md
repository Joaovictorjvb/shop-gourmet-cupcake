# Laudo de qualidade

**Sistema**: Ateliê do Cupcake v1.0 · **Data**: 01/12/2026 · **Responsável**: João Victor Barbosa Nery

## 1. Resumo
| Indicador | Resultado | Meta |
|---|---|---|
| Testes automatizados aprovados | 65 de 65 (61 pytest + 4 node) | 100% |
| Cobertura de código (back-end) | 91% | ≥ 80% |
| Defeitos encontrados na verificação interna | 2 | — |
| Defeitos corrigidos | 2 | 100% |
| Erros de JavaScript no console (E2E) | 0 | 0 |
| Rolagem horizontal em tela de 390 px | Não há | Não haver |
| Defeitos da validação por pares (simulada) | 4 encontrados, 4 corrigidos; 2 sugestões no backlog | 0 críticos |

## 2. Defeitos encontrados e corrigidos (verificação interna)

### D-01 — Proteção CSRF ignorada quando a sessão ainda não tinha token · Gravidade: **Alta (segurança)**
- **Como foi encontrado**: teste `test_post_sem_csrf_e_rejeitado` falhou (esperado 400, recebido 302).
- **Causa**: a comparação `form["_csrf"] != session["_csrf"]` resultava em `None != None` → falso quando o visitante nunca tinha aberto um formulário; o POST era aceito sem token.
- **Correção**: `app/utils.py` passou a exigir token existente e igual (`if not token or form != token`).
- **Evidência**: teste CT25 aprovado após a correção.

### D-02 — Carrinho perdido ao criar conta durante o checkout · Gravidade: **Alta (perda de venda)**
- **Como foi encontrado**: teste de interface `test_compra_completa_com_cartao` (Playwright). Após criar a conta, o usuário caía na vitrine com o aviso "Seu carrinho está vazio".
- **Causa**: o cadastro chamava `session.clear()` (boa prática contra fixação de sessão), apagando também o carrinho. O login já preservava o carrinho, o cadastro não.
- **Correção**: `app/controllers/auth.py` guarda o carrinho antes de limpar a sessão e o devolve depois.
- **Evidência**: teste de regressão `test_criar_conta_no_checkout_mantem_carrinho` (CT11) e o E2E de compra aprovados.

### Ajustes de qualidade (não eram defeitos do produto)
- Massa de teste: o cartão "recusado" de exemplo (4000 0000 0000 0000) não passava no algoritmo de Luhn; foi trocado por **4000 0000 0002 0000**, e a dica da tela de pagamento foi atualizada.
- Seletores ambíguos nos testes E2E (link "Veganos" e "Criar conta" aparecem duas vezes na tela) foram tornados exatos.

## 3. Defeitos da validação por pares
> ⚠️ Validação feita com **testes simulados (ilustrativos)**; substituir pelos relatos reais dos 5 colegas antes da entrega. Os defeitos abaixo foram confirmados no sistema.

| ID | Origem | Tela | Descrição | Gravidade | Ação | Status |
|---|---|---|---|---|---|---|
| F-01 | Testador simulado 1 | Vitrine | Busca sensível a acentos e maiúsculas | Média | Normalização do termo e do texto | Corrigido |
| F-02 | Testador simulado 2 | Carrinho | Página recarrega a cada toque no + / − | Média | Envio agrupado (700 ms) | Corrigido |
| F-03 | Testador simulado 3 | Pedidos | Datas em UTC e formato do banco | Baixa | Filtro `data_br` (Brasília) | Corrigido |
| F-04 | Testador simulado 4 | Cadastro | Mensagem cita recurso inexistente | Baixa | Texto da mensagem M07 | Corrigido |
| F-05 | Testador simulado 4 | Checkout | Sugestão: endereço pelo CEP | Melhoria | Backlog | Aberto |
| F-06 | Testador simulado 5 | Carrinho | Sugestão: cupom e avaliações | Melhoria | Backlog | Aberto |

## 4. Limitações conhecidas (aceitas na versão 1.0)
- Pagamento é **simulado**; para produção é preciso integrar um gateway real (ex.: Mercado Pago, PagSeguro).
- Acompanhamento da entrega por etapas, sem GPS.
- Sem recuperação de senha por e-mail.
- Em hospedagens gratuitas o arquivo SQLite e os uploads podem ser apagados quando o serviço reinicia (ver guia de hospedagem no README).

## 5. Parecer
Com todos os testes automatizados aprovados, cobertura de 91% e os dois defeitos de severidade alta corrigidos com testes de regressão, o sistema está **apto para a validação por pares**. Após a validação por pares (simulada), os 4 defeitos relatados foram corrigidos com testes de regressão e as 2 sugestões foram para o backlog.
