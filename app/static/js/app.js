/* Ateliê do Cupcake - comportamentos do front-end (JavaScript puro, sem dependências). */
"use strict";

const Mascaras = {
  cep: (v) => v.replace(/\D/g, "").slice(0, 8).replace(/^(\d{5})(\d)/, "$1-$2"),
  telefone: (v) => {
    const d = v.replace(/\D/g, "").slice(0, 11);
    if (d.length <= 2) return d.length ? `(${d}` : "";
    if (d.length <= 6) return `(${d.slice(0, 2)}) ${d.slice(2)}`;
    if (d.length <= 10) return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
    return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
  },
  cartao: (v) => v.replace(/\D/g, "").slice(0, 19).replace(/(\d{4})(?=\d)/g, "$1 "),
  validade: (v) => v.replace(/\D/g, "").slice(0, 4).replace(/^(\d{2})(\d)/, "$1/$2"),
};

const MENSAGENS = {
  valueMissing: "Este campo é obrigatório.",
  typeMismatch: "Formato inválido. Confira o que foi digitado.",
  tooShort: (el) => `Digite pelo menos ${el.minLength} caracteres.`,
  rangeUnderflow: (el) => `O valor mínimo é ${el.min}.`,
};

function mensagemDe(el) {
  for (const chave of Object.keys(MENSAGENS)) {
    if (el.validity[chave]) {
      const m = MENSAGENS[chave];
      return typeof m === "function" ? m(el) : m;
    }
  }
  return "";
}

function mostrarErro(el, msg) {
  const campo = el.closest(".campo") || el.parentElement;
  let aviso = campo.querySelector(".msg-campo");
  if (!msg) {
    el.removeAttribute("aria-invalid");
    campo.classList.remove("com-erro");
    if (aviso) aviso.remove();
    return;
  }
  el.setAttribute("aria-invalid", "true");
  campo.classList.add("com-erro");
  if (!aviso) {
    aviso = document.createElement("p");
    aviso.className = "msg-campo";
    aviso.id = `${el.id || el.name}-erro`;
    campo.appendChild(aviso);
    el.setAttribute("aria-describedby", aviso.id);
  }
  aviso.textContent = msg;
}

function camposVisiveis(form) {
  return [...form.querySelectorAll("input, select, textarea")].filter(
    (el) => el.type !== "hidden" && !el.closest("[hidden]") && !el.disabled
  );
}

function validarFormulario(form) {
  let primeiro = null;
  for (const el of camposVisiveis(form)) {
    const msg = mensagemDe(el);
    mostrarErro(el, msg);
    if (msg && !primeiro) primeiro = el;
  }
  if (primeiro) primeiro.focus();
  return !primeiro;
}

function alternarGrupos() {
  const novo = document.querySelector('input[data-endereco][value="novo"]');
  const grupoEndereco = document.querySelector("[data-novo-endereco]");
  if (novo && grupoEndereco) grupoEndereco.hidden = !novo.checked;
  const cartao = document.querySelector('input[data-metodo][value="cartao"]');
  const grupoCartao = document.querySelector("[data-cartao]");
  if (cartao && grupoCartao) grupoCartao.hidden = !cartao.checked;
}

function iniciar() {
  document.querySelectorAll("[data-mascara]").forEach((el) => {
    const fn = Mascaras[el.dataset.mascara];
    el.addEventListener("input", () => { el.value = fn(el.value); });
    if (el.value) el.value = fn(el.value);
  });

  document.querySelectorAll("form[data-validar]").forEach((form) => {
    form.addEventListener("submit", (ev) => {
      if (!validarFormulario(form)) { ev.preventDefault(); return; }
      const botao = form.querySelector("[data-enviando]");
      if (botao) { botao.disabled = true; botao.textContent = botao.dataset.enviando; }
    });
    form.addEventListener("input", (ev) => {
      if (ev.target.getAttribute("aria-invalid")) mostrarErro(ev.target, mensagemDe(ev.target));
    });
  });

  document.querySelectorAll("[data-stepper]").forEach((box) => {
    const input = box.querySelector("input[type=number]");
    // Carrinho: espera o usuário parar de tocar (700 ms) antes de enviar, em vez de
    // recarregar a página a cada toque (feedback F-02).
    let espera = null;
    const enviar = () => {
      if (!box.hasAttribute("data-autoenvio")) return;
      clearTimeout(espera);
      box.classList.add("atualizando");
      espera = setTimeout(() => box.submit(), 700);
    };
    const passo = (d) => {
      const min = Number(input.min || 0), max = Number(input.max || 99);
      input.value = Math.min(max, Math.max(min, Number(input.value || 0) + d));
      enviar();
    };
    box.querySelector("[data-menos]").addEventListener("click", () => passo(-1));
    box.querySelector("[data-mais]").addEventListener("click", () => passo(1));
    input.addEventListener("change", enviar);
  });

  document.querySelectorAll("form[data-confirmar]").forEach((form) => {
    form.addEventListener("submit", (ev) => { if (!window.confirm(form.dataset.confirmar)) ev.preventDefault(); });
  });

  document.querySelectorAll(".alerta .fechar").forEach((b) => b.addEventListener("click", () => b.parentElement.remove()));
  document.querySelectorAll("[data-endereco], [data-metodo]").forEach((r) => r.addEventListener("change", alternarGrupos));
  alternarGrupos();
}

if (typeof document !== "undefined") document.addEventListener("DOMContentLoaded", iniciar);
if (typeof module !== "undefined") module.exports = { Mascaras };
