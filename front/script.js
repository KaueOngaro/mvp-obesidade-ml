const API_URL = "http://127.0.0.1:5000/api";

const formulario = document.getElementById("formulario");
const botaoEnviar = document.getElementById("enviar");
const painelVazio = document.getElementById("vazio");
const painelResultado = document.getElementById("resultado");
const painelErro = document.getElementById("erro");

const PESSOA_EXEMPLO = {
  Gender: "Male", Age: 30, Height: 1.75, Weight: 95,
  family_history_with_overweight: "yes", FAVC: "yes", FCVC: 2, NCP: 3,
  CAEC: "Sometimes", SMOKE: "no", CH2O: 2, SCC: "no",
  FAF: 1, TUE: 1, CALC: "Sometimes", MTRANS: "Automobile",
};

/** Lê o formulário e monta o JSON esperado pela API (campos numéricos como número). */
function lerFormulario() {
  const dados = {};
  for (const campo of formulario.elements) {
    if (!campo.name) continue;
    const numerico = campo.type === "number" || campo.hasAttribute("data-numerico");
    dados[campo.name] = numerico ? Number(campo.value) : campo.value;
  }
  return dados;
}

/** Validação no navegador, só para dar retorno rápido. A validação de verdade é feita na API. */
function camposInvalidos() {
  const invalidos = [];
  for (const campo of formulario.querySelectorAll("input")) {
    const ok = campo.value !== "" && campo.checkValidity();
    campo.classList.toggle("invalido", !ok);
    if (!ok) invalidos.push(`${campo.parentElement.firstChild.textContent.trim()}: entre ${campo.min} e ${campo.max}`);
  }
  return invalidos;
}

function mostrarErros(erros) {
  painelResultado.hidden = true;
  painelVazio.hidden = true;
  painelErro.hidden = false;
  painelErro.innerHTML = "<strong>Não foi possível classificar:</strong>";
  const lista = document.createElement("ul");
  for (const erro of erros) {
    const item = document.createElement("li");
    item.textContent = erro;
    lista.appendChild(item);
  }
  painelErro.appendChild(lista);
}

function mostrarResultado({ classe, descricao, imc }) {
  painelVazio.hidden = true;
  painelErro.hidden = true;
  painelResultado.hidden = false;
  document.getElementById("classe").textContent = descricao;
  document.getElementById("imc").textContent = imc.toFixed(1).replace(".", ",");
  for (const nivel of document.querySelectorAll("#escala li")) {
    nivel.classList.toggle("ativo", nivel.dataset.classe === classe);
  }
}

async function classificar(evento) {
  evento.preventDefault();
  const invalidos = camposInvalidos();
  if (invalidos.length) {
    mostrarErros(invalidos);
    return;
  }

  botaoEnviar.disabled = true;
  botaoEnviar.textContent = "Classificando...";
  try {
    const resposta = await fetch(`${API_URL}/predicao`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(lerFormulario()),
    });
    const corpo = await resposta.json();
    if (resposta.ok) {
      mostrarResultado(corpo);
    } else {
      mostrarErros(corpo.erros || ["Erro inesperado na API."]);
    }
  } catch {
    mostrarErros(["Não consegui falar com a API. Confira se o back-end está rodando em http://127.0.0.1:5000."]);
  } finally {
    botaoEnviar.disabled = false;
    botaoEnviar.textContent = "Classificar";
  }
}

function preencherExemplo() {
  for (const [nome, valor] of Object.entries(PESSOA_EXEMPLO)) {
    formulario.elements[nome].value = valor;
    formulario.elements[nome].classList.remove("invalido");
  }
}

formulario.addEventListener("submit", classificar);
document.getElementById("exemplo").addEventListener("click", preencherExemplo);
