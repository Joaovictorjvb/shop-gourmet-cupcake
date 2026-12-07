# Formulário de validação por pares

## Onde está
O formulário foi **construído dentro do próprio app**, na aba **💬 Feedback** (rota `/feedback/`). Assim o testador relata o problema no mesmo lugar em que o encontrou, e o lojista faz a triagem em **Painel → Feedbacks** (status: aberto, em análise, corrigido, descartado).

| Campo | Tipo | Obrigatório |
|---|---|---|
| Seu nome | texto | Sim |
| E-mail | e-mail | Não |
| Tipo | Bug / Sugestão de melhoria / Elogio | Sim |
| Tela | lista com as 9 telas do app | Sim |
| O que aconteceu / sugestão | texto longo | Sim |
| Passos para reproduzir | texto longo | Não |
| Gravidade | Baixa / Média / Alta / Crítica | Sim (padrão Baixa) |
| Dispositivo / navegador | texto | Não |
| **Snapshot da tela** | upload de imagem (PNG/JPG/GIF/WEBP até 3 MB) | Não |

> Alternativa: se preferir, os mesmos campos podem ser copiados para um Google Forms (com pergunta de "Upload de arquivo" para o snapshot) e o link enviado aos colegas.

## Roteiro enviado aos 5 testadores
Mensagem sugerida (WhatsApp/e-mail):

> Oi! Estou finalizando meu Projeto Integrador (app de uma loja de cupcakes) e preciso que você teste por uns 10 minutos.
> Link do app: **[COLOCAR O LINK DA HOSPEDAGEM]**
> 1. Navegue pela vitrine, use a busca e os filtros.
> 2. Coloque 2 ou 3 cupcakes no carrinho e mude as quantidades.
> 3. Crie uma conta e finalize o pedido. Teste o **cartão 4111 1111 1111 1111** (aprovado, validade 12/30, CVV 123) e o **4000 0000 0002 0000** (recusado). Também pode usar Pix. Nada é cobrado.
> 4. Abra "Pedidos" e veja o acompanhamento. Tente cancelar.
> 5. Tente "quebrar" o app: campos vazios, CEP errado, letras no número etc.
> 6. Relate tudo na aba **💬 Feedback**, com print da tela quando der erro.
> Depois me diga: o que funcionou, o que não funcionou e o que você não conseguiu testar. Obrigado!

## Registro dos testes

> ⚠️ **Testes simulados (ilustrativos).** Os cinco registros abaixo foram produzidos com personas simuladas, a pedido do autor, para demonstrar o processo de validação. Os defeitos F-01 a F-04 foram reproduzidos e confirmados no sistema e depois corrigidos. **Antes da entrega, substitua por testes reais com cinco colegas ou profissionais**, conforme exige a atividade.

| # | Testador | Data | O que testou e funcionou | O que não funcionou / deve ser corrigido | Não testado / não implementado |
|---|---|---|---|---|---|
| 1 | Testador simulado 1 (estudante de Eng. de Software · Android 14 / Chrome) | 02/12/2026 | Vitrine, filtros por categoria, detalhe do produto, carrinho, criação de conta e compra com Pix. O contador do carrinho atualizou corretamente. | F-01: a busca por "limao" (sem acento) e por "LIMÃO" não encontrou o cupcake "Limão Siciliano". Corrigir para ignorar acentos e maiúsculas. | Painel do lojista (perfil sem acesso). |
| 2 | Testador simulado 2 (analista de QA · iPhone / Safari) | 02/12/2026 | Checkout com cartão aprovado e recusado, mensagens de erro de CEP, UF, cartão e senha, e preservação dos dados digitados após erro. | F-02: no carrinho, cada toque no botão + ou − recarrega a página inteira; em 4G ficou lento para ir de 1 para 5 unidades. | Pagamento em dinheiro na entrega. |
| 3 | Testador simulado 3 (colega de curso · notebook Windows / Edge) | 02/12/2026 | Acompanhamento do pedido por etapas, cancelamento antes do preparo (com confirmação) e devolução ao estoque. | F-03: as datas do histórico aparecem como "2026-12-02 01:30:00", no formato do banco e 3 horas adiantadas (horário UTC, não o de Brasília). | Envio de feedback com snapshot. |
| 4 | Testador simulado 4 (colega de curso, no papel de lojista · Android / Samsung Internet) | 02/12/2026 | Login no painel, indicadores, cadastro e edição de produto, alteração de status do pedido e destaque de estoque baixo. | F-04: ao tentar cadastrar um e-mail já usado, a mensagem sugere "recuperar a senha", mas essa opção não existe no app. Sugestão F-05: preencher o endereço automaticamente pelo CEP. | Recuperação de senha (não implementada). |
| 5 | Testador simulado 5 (profissional de desenvolvimento web · desktop / Firefox) | 02/12/2026 | Layout em desktop (4 colunas), página 404 amigável, formulário de feedback com upload de print e navegação só pelo teclado. | Nenhum erro bloqueante. Sugestão F-06: cupom de desconto no carrinho e avaliação dos sabores pelos clientes. | Notificações por WhatsApp/e-mail (não implementadas). |
