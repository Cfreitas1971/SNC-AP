/* Formulário de correção: só envia o que a equipa escreveu e escreve o que o servidor devolve.
   Nenhum cálculo é feito aqui (F4a-T3): os totais, as agregadoras, as regras e as diferenças vêm do servidor. */
(function () {
  "use strict";

  document.documentElement.classList.add("js");
  var form = document.getElementById("formulario");
  if (!form) { return; }

  var ESPERA_MS = 300;
  var celulas = {};
  Array.prototype.forEach.call(form.querySelectorAll("[data-celula]"), function (td) {
    celulas[td.getAttribute("data-celula")] = td;
  });
  var campos = Array.prototype.slice.call(form.querySelectorAll("input.valor"));
  var estado = document.getElementById("estado-calculo");
  var temporizador = null;
  var pedido = 0;            // só vale a resposta do último pedido
  var sujo = form.getAttribute("data-sujo") === "1";
  var aEnviar = false;

  function chaveDoCampo(campo) {  // "v:DTAS111:A" -> "DTAS111:A"
    return campo.name.slice(2);
  }

  function valores() {
    var saida = {};
    campos.forEach(function (campo) { saida[chaveDoCampo(campo)] = campo.value; });
    return saida;
  }

  function mostrarEstado(texto) {
    if (estado) { estado.textContent = texto; }
  }

  function aplicar(r) {
    Object.keys(r.celulas).forEach(function (chave) {
      var td = celulas[chave];
      var c = r.celulas[chave];
      if (!td) { return; }  // por exemplo a agregadora que partilha a linha com a sua única rubrica
      td.classList.toggle("difere", !!c.difere);
      if (!c.editavel) {
        var v = td.querySelector(".v");
        if (v) { v.textContent = c.valor; }
      }
    });
    campos.forEach(function (campo) {
      var td = campo.closest("td");
      var erro = r.erros[td.getAttribute("data-celula")] || "";
      var alvo = td.querySelector(".erro-celula");
      if (alvo) { alvo.textContent = erro; }
      if (erro) { campo.setAttribute("aria-invalid", "true"); } else { campo.removeAttribute("aria-invalid"); }
    });
    var regras = document.getElementById("regras-tempo-real");
    if (regras) { regras.innerHTML = r.html_regras; }
    var diferencas = document.getElementById("diferencas-sap");
    if (diferencas) { diferencas.innerHTML = r.html_diferencas; }
    sujo = r.por_gravar > 0 || Object.keys(r.erros).length > 0;
  }

  function calcular() {
    var este = ++pedido;
    mostrarEstado("A recalcular…");
    fetch(form.getAttribute("data-url-calcular"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ versao_base: Number(form.getAttribute("data-versao-base")), valores: valores() })
    }).then(function (resposta) {
      return resposta.json().then(function (corpo) { return { ok: resposta.ok, corpo: corpo }; });
    }).then(function (resultado) {
      if (este !== pedido) { return; }
      if (!resultado.ok) {
        mostrarEstado((resultado.corpo && resultado.corpo.erro) || "Não foi possível recalcular.");
        return;
      }
      aplicar(resultado.corpo);
      mostrarEstado("");
    }).catch(function () {
      if (este === pedido) { mostrarEstado("Não foi possível recalcular; use o botão Recalcular."); }
    });
  }

  function agendar(espera) {
    sujo = true;
    window.clearTimeout(temporizador);
    temporizador = window.setTimeout(calcular, espera);
  }

  campos.forEach(function (campo) {
    campo.addEventListener("input", function () { agendar(ESPERA_MS); });
  });

  form.addEventListener("click", function (evento) {
    var botao = evento.target.closest ? evento.target.closest("button.repor") : null;
    if (!botao) { return; }
    var td = botao.closest("td");
    var campo = td.querySelector("input.valor");
    campo.value = td.getAttribute("data-sap");
    agendar(0);
  });

  form.addEventListener("submit", function () { aEnviar = true; });

  window.addEventListener("beforeunload", function (evento) {
    if (sujo && !aEnviar) {
      evento.preventDefault();
      evento.returnValue = "";
    }
  });
})();
