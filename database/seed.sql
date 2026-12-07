-- Dados iniciais (categorias e catálogo). O usuário administrador é criado
-- pelo comando `flask --app run init-db`, que gera o hash da senha.
INSERT INTO categoria (nome) VALUES ('Clássicos'), ('Recheados'), ('Veganos'), ('Edição Especial');

INSERT INTO produto (categoria_id, nome, descricao, preco, estoque, imagem) VALUES
 (1, 'Baunilha com Frosting de Morango', 'Massa de baunilha de Madagascar com cobertura cremosa de morango fresco.', 9.90, 40, 'baunilha-morango.jpg'),
 (1, 'Chocolate Belga', 'Massa de cacau 70% com ganache de chocolate belga meio amargo.', 10.90, 35, 'chocolate-belga.jpg'),
 (1, 'Red Velvet', 'Clássico red velvet com cream cheese frosting.', 11.90, 30, 'red-velvet.jpg'),
 (2, 'Doce de Leite', 'Recheio de doce de leite artesanal e cobertura de buttercream.', 12.50, 25, 'doce-de-leite.jpg'),
 (2, 'Limão Siciliano', 'Recheio de curd de limão siciliano e merengue maçaricado.', 12.90, 20, 'limao-siciliano.jpg'),
 (2, 'Nutella com Avelã', 'Recheio generoso de creme de avelã e avelãs tostadas.', 13.90, 25, 'nutella-avela.jpg'),
 (3, 'Cenoura Vegana', 'Massa de cenoura sem ingredientes de origem animal, cobertura de cacau.', 11.50, 15, 'cenoura-vegana.jpg'),
 (3, 'Frutas Vermelhas Vegano', 'Massa de baunilha vegana com geleia de frutas vermelhas.', 12.00, 15, 'frutas-vermelhas-vegano.jpg'),
 (4, 'Pistache Gourmet', 'Massa de pistache, recheio de brigadeiro de pistache e cobertura de pasta de pistache.', 15.90, 12, 'pistache-gourmet.jpg'),
 (4, 'Caixa Degustação (6 un.)', 'Seleção do confeiteiro com 6 sabores sortidos.', 59.90, 10, 'caixa-degustacao.jpg');
