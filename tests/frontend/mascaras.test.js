// Testes unitários do JavaScript do front-end. Executar: node --test tests/frontend
const test = require("node:test");
const assert = require("node:assert");
const { Mascaras } = require("../../app/static/js/app.js");

test("máscara de CEP", () => {
  assert.strictEqual(Mascaras.cep("01310100"), "01310-100");
  assert.strictEqual(Mascaras.cep("01310-100abc999"), "01310-100");
});

test("máscara de telefone fixo e celular", () => {
  assert.strictEqual(Mascaras.telefone("1133334444"), "(11) 3333-4444");
  assert.strictEqual(Mascaras.telefone("11912345678"), "(11) 91234-5678");
  assert.strictEqual(Mascaras.telefone(""), "");
});

test("máscara de cartão agrupa de 4 em 4", () => {
  assert.strictEqual(Mascaras.cartao("4111111111111111"), "4111 1111 1111 1111");
});

test("máscara de validade MM/AA", () => {
  assert.strictEqual(Mascaras.validade("1229"), "12/29");
  assert.strictEqual(Mascaras.validade("1"), "1");
});
