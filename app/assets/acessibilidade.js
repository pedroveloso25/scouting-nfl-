// Acessibilidade que os componentes do Dash não entregam sozinhos.
// 1. As abas (dcc.Tabs) saem como <div> sem papel nem foco: aqui viram tabs de verdade, alcançáveis pelo
//    teclado (Tab, Enter/Espaço para ativar, setas para mover entre elas).
// 2. O link do menu da página aberta recebe aria-current="page" (a classe "ativo" vem do callback do menu).
// Roda a cada mudança do DOM, porque o Dash redesenha as páginas sem recarregar.
(function () {
  function ajustar() {
    document.querySelectorAll(".tab-container").forEach(function (lista) {
      lista.setAttribute("role", "tablist");
      var abas = lista.querySelectorAll(".tab");
      abas.forEach(function (aba) {
        var ativa = aba.classList.contains("tab--selected");
        aba.setAttribute("role", "tab");
        aba.setAttribute("aria-selected", ativa ? "true" : "false");
        aba.setAttribute("tabindex", ativa ? "0" : "-1");
        if (!aba.dataset.teclado) {
          aba.dataset.teclado = "1";
          aba.addEventListener("keydown", function (e) {
            var irmas = Array.prototype.slice.call(lista.querySelectorAll(".tab"));
            var i = irmas.indexOf(aba);
            if (e.key === "Enter" || e.key === " ") { e.preventDefault(); aba.click(); }
            else if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
              e.preventDefault();
              var prox = irmas[(i + (e.key === "ArrowRight" ? 1 : -1) + irmas.length) % irmas.length];
              prox.focus(); prox.click();
            }
          });
        }
      });
    });
    document.querySelectorAll("nav.abas a").forEach(function (a) {
      if (a.classList.contains("ativo")) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
  }
  var agendado = false;
  new MutationObserver(function () {
    if (agendado) return;
    agendado = true;
    requestAnimationFrame(function () { agendado = false; ajustar(); });
  }).observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] });
})();

// No celular, os filtros do ranking começam recolhidos: a primeira tela mostra o dado, não o formulário.
(function () {
  function recolher() {
    document.querySelectorAll("details.dobra-filtros:not([data-ajustado])").forEach(function (d) {
      d.setAttribute("data-ajustado", "1");
      if (window.innerWidth <= 900) d.removeAttribute("open");
    });
  }
  new MutationObserver(recolher).observe(document.documentElement, { childList: true, subtree: true });
})();
