/* =========================================================================
   Fisiologia Vegetal — comportamento compartilhado
   ========================================================================= */
(function () {
  "use strict";

  /* ---------- Gradientes, filtros e marcadores compartilhados pelas ilustrações ----------
     Injetados uma vez no topo do <body>; os SVGs das páginas os usam por url(#id). */
  (function () {
    if (!document.body || document.getElementById("fv-defs")) return;
    function lin(id, x1, y1, x2, y2, stops) {
      return '<linearGradient id="' + id + '" x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '">' + stops + '</linearGradient>';
    }
    function rad(id, stops) {
      return '<radialGradient id="' + id + '" cx=".35" cy=".3" r=".8">' + stops + '</radialGradient>';
    }
    function st(o, c, a) {
      return '<stop offset="' + o + '" stop-color="' + c + '"' + (a == null ? '' : ' stop-opacity="' + a + '"') + '/>';
    }
    var defs =
      lin("fvLeaf", 0, 0, 1, 1, st(0, "#bfe682") + st(.5, "#5fa843") + st(1, "#2a6629")) +
      lin("fvLeafB", 1, 0, 0, 1, st(0, "#a6d96c") + st(.55, "#4c9438") + st(1, "#235726")) +
      lin("fvGloss", 0, 0, 0, 1, st(0, "#fff", .42) + st(.6, "#fff", 0)) +
      lin("fvStem", 0, 0, 1, 0, st(0, "#a6d96c") + st(.5, "#5fa843") + st(1, "#35782f")) +
      lin("fvAmber", 0, 0, 1, 0, st(0, "#ffe09a") + st(.5, "#e9a33a") + st(1, "#b26c12")) +
      lin("fvSoil", 0, 0, 0, 1, st(0, "#8f6c49") + st(1, "#3a281a")) +
      lin("fvPot", 0, 0, 1, 0, st(0, "#d9925f") + st(.5, "#aa633a") + st(1, "#784124")) +
      lin("fvDay", 0, 0, 0, 1, st(0, "#fff0a0") + st(1, "#f2bd17")) +
      lin("fvNight", 0, 0, 0, 1, st(0, "#33488a") + st(1, "#111a3d")) +
      rad("fvBubble", st(0, "#fff", .96) + st(.45, "#dcf0fb", .62) + st(1, "#8cc3e0", .38)) +
      rad("fvDrop", st(0, "#f4fbff") + st(.5, "#7cc2ea") + st(1, "#2e86c1")) +
      rad("fvSun", st(0, "#fff8c4") + st(.5, "#f8cf33") + st(1, "#e39a12")) +
      rad("fvGold", st(0, "#fff3c4") + st(.5, "#f0b93a") + st(1, "#c58214")) +
      rad("fvPink", st(0, "#ffe6ef") + st(.5, "#ee8db1") + st(1, "#bd4873")) +
      rad("fvViolet", st(0, "#f4edff") + st(.5, "#b199e6") + st(1, "#6d49ba")) +
      rad("fvCell", st(0, "#f5fcd8") + st(.5, "#b9df72") + st(1, "#6aa538")) +
      rad("fvFruit", st(0, "#ffc2b0") + st(.5, "#e5553f") + st(1, "#9f271f")) +
      '<filter id="fvShadow" x="-25%" y="-25%" width="150%" height="170%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#0b1f10" flood-opacity=".38"/></filter>' +
      '<filter id="fvGlow" filterUnits="userSpaceOnUse" x="-100" y="-100" width="700" height="700"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>' +
      '<marker id="fvArrow" markerUnits="userSpaceOnUse" viewBox="0 0 12 12" markerWidth="13" markerHeight="13" refX="4" refY="6" orient="auto"><path d="M0 0 L12 6 L0 12 Z" fill="#fff" fill-opacity=".85"/></marker>';
    document.body.insertAdjacentHTML("afterbegin",
      '<svg id="fv-defs" xmlns="http://www.w3.org/2000/svg" width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute;overflow:hidden"><defs>' + defs + '</defs></svg>');
  })();

  /* ---------- Tema claro/escuro ---------- */
  var root = document.documentElement;
  try {
    var saved = localStorage.getItem("fv-theme");
    if (saved === "light" || saved === "dark") root.setAttribute("data-theme", saved);
  } catch (e) {}

  function currentTheme() {
    // o visual padrão do site é o esmeralda (escuro); "light" só quando a pessoa escolhe
    return root.getAttribute("data-theme") === "light" ? "light" : "dark";
  }

  window.addEventListener("DOMContentLoaded", function () {
    var btn = document.querySelector(".theme-toggle");
    if (btn) {
      btn.addEventListener("click", function () {
        var next = currentTheme() === "dark" ? "light" : "dark";
        root.setAttribute("data-theme", next);
        try { localStorage.setItem("fv-theme", next); } catch (e) {}
      });
    }

    /* ---------- Marca item de navegação ativo ---------- */
    var here = location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".site-nav a").forEach(function (a) {
      var target = a.getAttribute("href").split("/").pop();
      if (target === here) a.setAttribute("aria-current", "page");
    });

    /* ---------- Glossário: tooltips ---------- */
    initGlossary();

    /* ---------- Quiz clássico inline (se existir) ---------- */
    document.querySelectorAll(".quiz .q").forEach(initQuestion);

    /* ---------- Banco de exercícios (sorteia questões) ---------- */
    document.querySelectorAll("section.exercicios[data-modulo]").forEach(initExercicios);

    /* ---------- Indicações de livros (Amazon) ---------- */
    initLivros();
  });

  /* ---------- Glossário ---------- */
  var GLOSS = {
    "potencial hídrico": "Energia potencial da água por unidade de volume relativa à água pura à pressão atmosférica (Ψw, em MPa). Determina a direção do fluxo de água: sempre do maior para o menor Ψw.",
    "potencial de soluto": "Componente osmótico do potencial hídrico (Ψs, sempre ≤ 0). Quanto mais solutos, mais negativo.",
    "potencial de pressão": "Componente de pressão do potencial hídrico (Ψp). Positivo na turgência da célula viva; negativo (tensão) no xilema em transpiração.",
    "turgor": "Pressão hidrostática exercida pelo protoplasto contra a parede celular. Mantém a rigidez de tecidos não lenhosos e move as células-guarda.",
    "plasmólise": "Retração do protoplasto para longe da parede quando a célula perde água em solução hipertônica.",
    "apoplasto": "Contínuo de paredes celulares e espaços intercelulares por onde a água se move sem cruzar membranas.",
    "simplasto": "Contínuo de citoplasmas conectados por plasmodesmos.",
    "estria de Caspary": "Faixa de suberina nas paredes radiais da endoderme que obriga a água e os solutos a passarem pela membrana (via simplasto/transmembrana), filtrando o que entra no cilindro vascular.",
    "coesão-tensão": "Mecanismo do transporte no xilema: a transpiração gera tensão que é transmitida por colunas contínuas de água mantidas coesas por pontes de hidrogênio.",
    "transpiração": "Perda de vapor d'água pela planta, principalmente pelos estômatos. Motor do fluxo de massa no xilema.",
    "condutância estomática": "Medida da facilidade com que vapor d'água (e CO₂) atravessa os estômatos; proporcional à abertura e à densidade estomática (gs, em mol m⁻² s⁻¹).",
    "células-guarda": "Par de células epidérmicas especializadas que delimitam o poro estomático; mudam de volume por fluxo de K⁺, Cl⁻, malato e água.",
    "ABA": "Ácido abscísico — hormônio do estresse hídrico; sinaliza o fechamento estomático e a dormência.",
    "ponto de compensação de luz": "Irradiância em que a fotossíntese bruta iguala a respiração; a troca líquida de CO₂ é zero.",
    "ponto de compensação de CO₂": "Concentração de CO₂ em que a assimilação líquida é zero. Baixo em plantas C4, mais alto em C3.",
    "fotorrespiração": "Via iniciada pela oxigenação da RuBP pela rubisco; consome O₂ e ATP e libera CO₂ previamente fixado, reduzindo a eficiência em C3 sob calor/seca.",
    "rubisco": "Ribulose-1,5-bisfosfato carboxilase/oxigenase — enzima que fixa CO₂ no ciclo de Calvin; também catalisa a oxigenação (fotorrespiração).",
    "ciclo de Calvin": "Fase bioquímica da fotossíntese (estroma): carboxilação, redução e regeneração da RuBP; produz triose-fosfato.",
    "C4": "Via em que o CO₂ é pré-fixado em ácidos de 4 carbonos no mesofilo e concentrado na bainha vascular, suprimindo a fotorrespiração.",
    "CAM": "Metabolismo ácido das crassuláceas: fixação de CO₂ à noite (estômatos abertos) e descarboxilação de dia (estômatos fechados).",
    "PEP-carboxilase": "Enzima que fixa HCO₃⁻ em oxaloacetato; não reage com O₂, base da concentração de carbono em C4 e CAM.",
    "fitocromo": "Fotorreceptor que alterna entre as formas Pr (absorve vermelho) e Pfr (absorve vermelho-distante); regula germinação, desestiolamento e floração.",
    "fotoperiodismo": "Resposta do desenvolvimento ao comprimento do dia/noite; controla a floração em muitas espécies.",
    "auxina": "Hormônio (AIA) do alongamento celular, dominância apical e tropismos; transportada polarmente pelas proteínas PIN.",
    "gravitropismo": "Crescimento orientado pela gravidade, mediado pela sedimentação de amiloplastos (estatólitos) e redistribuição de auxina.",
    "macronutriente": "Elemento essencial exigido em grande quantidade: N, P, K, Ca, Mg, S.",
    "micronutriente": "Elemento essencial exigido em pequena quantidade: Fe, Mn, Zn, Cu, B, Mo, Cl, Ni.",
    "clorose": "Amarelecimento do tecido foliar por perda ou não formação de clorofila; pode ser uniforme ou internerval.",
    "fonte": "Órgão que exporta carbono pelo floema: folha madura fotossinteticamente ativa, órgão de reserva em mobilização.",
    "dreno": "Órgão que importa carbono pelo floema: raiz, fruto, semente, folha jovem, meristema.",
    "fluxo de pressão": "Hipótese de Münch: o carregamento de açúcar na fonte e a descarga no dreno criam um gradiente de potencial de pressão que empurra a seiva do floema por fluxo de massa.",
    "célula companheira": "Célula viva adjacente ao elemento de tubo crivado; faz o carregamento e mantém o metabolismo do tubo, que é anucleado.",
    "translocação": "Transporte de fotoassimilados e outros solutos a longa distância pelo floema.",
    "glicólise": "Via citosólica que cliva a glicose em dois piruvatos, com saldo líquido de 2 ATP e 2 NADH.",
    "ciclo do ácido cítrico": "Ciclo mitocondrial que oxida o acetil-CoA a CO₂, gerando NADH, FADH₂ e GTP; também chamado ciclo de Krebs.",
    "fosforilação oxidativa": "Síntese de ATP acoplada ao transporte de elétrons de NADH/FADH₂ até o O₂ na membrana mitocondrial interna.",
    "fermentação": "Regeneração de NAD⁺ sem O₂, reduzindo o piruvato a lactato ou a etanol + CO₂; rende só os 2 ATP da glicólise.",
    "quociente respiratório": "Razão CO₂ liberado / O₂ consumido na respiração. ≈ 1,0 para carboidratos, ≈ 0,7 para lipídios, > 1 para ácidos orgânicos.",
    "oxidase alternativa": "Enzima vegetal que transfere elétrons ao O₂ sem bombear H⁺; dissipa energia como calor e alivia o estresse oxidativo.",
    "giberelina": "Hormônio (GA) do alongamento de entrenós, germinação e indução da floração; antagoniza o ABA na dormência.",
    "citocinina": "Hormônio da divisão celular e da formação de parte aérea; retarda a senescência e quebra a dominância apical.",
    "etileno": "Hormônio gasoso do amadurecimento de frutos, senescência, abscisão e respostas a estresse e alagamento.",
    "dominância apical": "Inibição do brotamento das gemas laterais pela auxina produzida na gema apical e transportada para baixo.",
    "criptocromo": "Fotorreceptor de luz azul/UV-A envolvido no desestiolamento, no movimento estomático e no ajuste do relógio circadiano.",
    "florígeno": "Sinal móvel da floração; a proteína FT, produzida na folha sob fotoperíodo indutivo, viaja pelo floema até o meristema apical.",
    "quebra de noite": "Pulso breve de luz (vermelho) no meio da noite que reconverte Pr em Pfr e reinicia a medição do comprimento da noite.",
    "tropismo": "Crescimento com direção determinada por um estímulo vetorial (luz, gravidade, contato).",
    "nastismo": "Movimento cuja direção independe da direção do estímulo, geralmente por mudança de turgor e reversível.",
    "estatólito": "Amiloplasto denso que sedimenta nos estatócitos conforme a orientação do órgão, iniciando a resposta gravitrópica.",
    "pulvino": "Estrutura articular na base do pecíolo/folíolo com células-motoras que movem a folha por variação de turgor.",
    "tigmotropismo": "Crescimento orientado pelo contato, como o enrolamento de gavinhas em um suporte.",
    "aclimatação": "Ganho de tolerância a um estresse após exposição prévia, moderada e reversível, com reprogramação da expressão gênica.",
    "ajuste osmótico": "Acúmulo ativo de solutos (prolina, glicina-betaína, açúcares) que baixa o potencial hídrico e mantém o turgor sob estresse.",
    "espécies reativas de oxigênio": "Moléculas oxidantes (O₂•⁻, H₂O₂, ¹O₂) que danificam células em excesso, mas em baixa dose sinalizam respostas de defesa; sigla ROS.",
    "proteína de choque térmico": "Chaperona (HSP) induzida pelo calor e outros estresses que renatura ou degrada proteínas desdobradas.",
    "aerênquima": "Tecido com grandes espaços de ar, formado sob alagamento, que conduz O₂ da parte aérea até as raízes hipóxicas."
  };

  function initGlossary() {
    var tip;
    document.querySelectorAll(".term").forEach(function (el) {
      var key = (el.dataset.term || el.textContent).trim().toLowerCase();
      var def = GLOSS[key] || el.dataset.def;
      if (!def) return;
      el.setAttribute("tabindex", "0");
      el.setAttribute("role", "button");
      el.setAttribute("aria-label", el.textContent + ": " + def);
      function show() {
        hide();
        tip = document.createElement("span");
        tip.className = "term-tip";
        tip.textContent = def;
        Object.assign(tip.style, {
          position: "absolute", zIndex: 80, maxWidth: "300px",
          background: "var(--panel)", color: "var(--ink)",
          border: "1px solid var(--line-firm)", borderRadius: "8px",
          padding: "10px 13px", font: "400 .85rem/1.5 var(--sans)",
          boxShadow: "var(--shadow-lg)"
        });
        document.body.appendChild(tip);
        var r = el.getBoundingClientRect();
        var top = window.scrollY + r.bottom + 8;
        var left = Math.min(window.scrollX + r.left, window.scrollX + document.documentElement.clientWidth - 320);
        tip.style.top = top + "px";
        tip.style.left = Math.max(12, left) + "px";
      }
      function hide() { if (tip) { tip.remove(); tip = null; } }
      el.addEventListener("mouseenter", show);
      el.addEventListener("mouseleave", hide);
      el.addEventListener("focus", show);
      el.addEventListener("blur", hide);
    });
  }

  /* ---------- Quiz ---------- */
  function initQuestion(q) {
    var opts = q.querySelectorAll(".opts button");
    var fb = q.querySelector(".fb");
    var answered = false;
    opts.forEach(function (b) {
      b.addEventListener("click", function () {
        if (answered) return;
        answered = true;
        var ok = b.dataset.correct === "true";
        b.classList.add(ok ? "correct" : "wrong");
        if (!ok) {
          opts.forEach(function (x) { if (x.dataset.correct === "true") x.classList.add("correct"); });
        }
        if (fb) fb.classList.add("show");
      });
    });
  }

  /* ---------- Banco de exercícios sorteados ---------- */
  function shuffle(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  function initExercicios(sec) {
    var slug = sec.getAttribute("data-modulo");
    var bank = (window.EXERCICIOS && window.EXERCICIOS[slug]) || [];
    var cfg = window.EXERCICIOS_CONFIG || {};
    var N = Math.min(cfg.sortear || 6, bank.length);
    if (!bank.length) { sec.hidden = true; return; }

    function build() {
      sec.innerHTML = "";
      var head = document.createElement("div");
      head.className = "quiz";
      head.innerHTML = '<h3>Exercícios</h3>' +
        '<p class="ex-intro">' + N + " questões sorteadas de um banco de " + bank.length +
        '. Responda todas para ver o resultado — depois é só <em>Refazer</em> para um novo sorteio.</p>' +
        '<div class="ex-body"></div>' +
        '<div class="ex-result" role="status" hidden></div>';
      sec.appendChild(head);
      var body = head.querySelector(".ex-body");
      var chosen = shuffle(bank).slice(0, N);
      var answered = 0, correct = 0;

      chosen.forEach(function (item, idx) {
        var q = document.createElement("div");
        q.className = "q";
        var opts = item.t === "vf" ? item.o : shuffle(item.o);
        var html = '<p class="stem"><span class="ex-n">' + (idx + 1) + "</span> " + item.q + "</p><div class='opts'>";
        opts.forEach(function (o) {
          html += '<button type="button" data-ok="' + (o[1] ? "1" : "0") + '">' + o[0] + "</button>";
        });
        html += "</div>";
        q.innerHTML = html;
        body.appendChild(q);

        var btns = q.querySelectorAll(".opts button");
        var locked = false;
        btns.forEach(function (b) {
          b.addEventListener("click", function () {
            if (locked) return;
            locked = true;
            var ok = b.dataset.ok === "1";
            b.classList.add(ok ? "chosen-ok" : "chosen-x");
            b.setAttribute("aria-pressed", "true");
            b.insertAdjacentHTML("beforeend", '<span class="sr-only"> — ' + (ok ? "resposta correta" : "resposta incorreta") + "</span>");
            btns.forEach(function (x) { if (x !== b) x.disabled = true; });
            answered++; if (ok) correct++;
            if (answered === chosen.length) finish(head, correct, chosen.length);
          });
        });
      });
    }

    function finish(head, correct, total) {
      var box = head.querySelector(".ex-result");
      var pct = correct / total;
      var res = window.FVP ? window.FVP.recordModule(slug, correct, total) : { done: pct >= 0.7, best: correct };
      var faixa = pct === 1 ? "Perfeito!" : pct >= 0.7 ? "Muito bem!" : pct >= 0.5 ? "Quase lá." : "Vale revisar o módulo.";
      var html = '<div class="ex-score"><span class="ex-score-big">' + correct + "/" + total + "</span>" +
        "<span>" + faixa + (res.done ? " Módulo concluído ✔" : "") +
        (res.best > correct ? " · seu recorde: " + res.best + "/" + total : "") + "</span></div>";

      // card de livro ligado ao desempenho
      var livro = pickLivro(slug);
      if (livro) {
        var cap = (window.EXERCICIOS_CAP && window.EXERCICIOS_CAP[slug]) || "";
        var lcfg = window.LIVROS_CONFIG || { amazonTag: "", marketplace: "https://www.amazon.com.br" };
        var url = bookUrl(livro, lcfg);
        var frase = pct >= 0.7
          ? "Mandou bem. Para fixar de vez, veja " + (cap ? cap + " de " : "") + "<strong>" + esc(livro.titulo) + "</strong>."
          : "Antes de refazer, vale ler " + (cap ? cap + " de " : "") + "<strong>" + esc(livro.titulo) + "</strong>.";
        html += '<div class="ex-book"><p>' + frase + '</p>' +
          '<a class="btn" href="' + esc(url) + '" target="_blank" rel="sponsored noopener noreferrer">Ver na Amazon <span class="ar">→</span></a>' +
          '<span class="ex-book-disc">' + esc(lcfg.disclosure || "") + '</span></div>';
      }

      html += '<div class="ex-actions"><button type="button" class="btn btn--ghost ex-redo">Refazer com novas questões</button>' +
        ' <a class="btn btn--ghost" href="' + (pageSlug() === "inicio" ? "" : "../") + 'progresso.html">Meu progresso</a></div>';

      box.innerHTML = html;
      box.hidden = false;
      box.querySelector(".ex-redo").addEventListener("click", build);
      box.scrollIntoView({ behavior: window.FV && window.FV.reduceMotion ? "auto" : "smooth", block: "center" });
    }

    function pickLivro(slug) {
      if (!window.LIVROS) return null;
      var byModule = window.LIVROS.filter(function (b) { return (b.paginas || []).indexOf(slug) >= 0; });
      if (byModule.length) return byModule[0];
      var geral = window.LIVROS.filter(function (b) { var p = b.paginas || []; return p.indexOf("geral") >= 0 || p.indexOf("todas") >= 0; });
      return geral[0] || null;
    }

    build();
  }

  /* ---------- Indicações de livros ---------- */
  function pageSlug() {
    var f = (location.pathname.split("/").pop() || "index.html").toLowerCase();
    if (f === "" || f === "index.html") return "inicio";
    if (f === "livros.html") return "livros";
    if (f === "glossario.html") return "glossario";
    return f.replace(/\.html$/, "");           // ex.: "05-fotossintese"
  }

  /* Monta o link de afiliado. O tag só entra se estiver preenchido de verdade. */
  window.FV_AFIL = {
    tag: function () {
      var t = ((window.LIVROS_CONFIG || {}).amazonTag || "").trim();
      return /^SEU-TAG/i.test(t) ? "" : t;
    },
    comTag: function (url) {
      var t = this.tag();
      return t ? url + (url.indexOf("?") < 0 ? "?" : "&") + "tag=" + encodeURIComponent(t) : url;
    },
    busca: function (termo) {
      var base = (window.LIVROS_CONFIG || {}).marketplace || "https://www.amazon.com.br";
      return this.comTag(base + "/s?k=" + encodeURIComponent(termo));
    },
    produto: function (asin) {
      var base = (window.LIVROS_CONFIG || {}).marketplace || "https://www.amazon.com.br";
      return this.comTag(base + "/dp/" + asin);
    }
  };

  function bookUrl(b, cfg) {
    var A = window.FV_AFIL;
    if (!A) return b.link || (cfg.marketplace + "/s?k=" + encodeURIComponent(b.titulo + " " + (b.autores || "")));
    if (b.link) return A.comTag(b.link);
    var asin = (b.asin || "").trim();
    if (/^[A-Z0-9]{10}$/i.test(asin)) return A.produto(asin);
    // sem ASIN válido: cai numa busca na Amazon, com o tag de associado se houver
    return A.busca(b.titulo + " " + (b.autores || ""));
  }

  /* ---------- Material prático (js/materiais-data.js) ---------- */
  var MAT_ICON = {
    medidor: '<path d="M12 3a7 7 0 0 0-7 7v4a7 7 0 0 0 14 0v-4a7 7 0 0 0-7-7z"/><path d="M12 8v5l3 2"/>',
    luz: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/>',
    lupa: '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
    semente: '<path d="M12 21c-4-2-6-6-6-10 4 0 6 2 6 6 0-4 2-8 6-10 0 6-2 11-6 14z"/>',
    kit: '<rect x="4" y="8" width="16" height="11" rx="2"/><path d="M9 8V6a3 3 0 0 1 6 0v2M4 13h16"/>',
    vidraria: '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3"/><path d="M7.5 15h9"/>'
  };
  function matUrl(m) {
    var A = window.FV_AFIL;
    if (!A) return "https://www.amazon.com.br/s?k=" + encodeURIComponent(m.busca || m.nome);
    if (m.link) return A.comTag(m.link);
    if (/^[A-Z0-9]{10}$/i.test((m.asin || "").trim())) return A.produto(m.asin.trim());
    return A.busca(m.busca || m.nome);
  }
  function matCard(m) {
    var url = matUrl(m), direto = !!(m.link || m.asin);
    var el = document.createElement("article");
    el.className = "mat-card";
    el.innerHTML =
      '<span class="mat-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">' +
        (MAT_ICON[m.tipo] || MAT_ICON.kit) + '</svg></span>' +
      '<div class="mat-meta"><h3>' + esc(m.nome) + '</h3>' +
      (m.nota ? '<p>' + esc(m.nota) + '</p>' : '') +
      '<a class="mat-link" href="' + esc(url) + '" target="_blank" rel="sponsored noopener noreferrer">' +
        (direto ? "Ver na Amazon" : "Buscar na Amazon") + ' <span aria-hidden="true">→</span><span class="sr-only"> (' + esc(m.nome) + ', abre em nova aba)</span></a></div>';
    return el;
  }
  function materiaisForSlug(slug) {
    return (window.MATERIAIS || []).filter(function (m) {
      var p = m.paginas || [];
      return p.indexOf("geral") >= 0 || p.indexOf(slug) >= 0;
    });
  }

  function bookCover(b) {
    if (b.capa) return b.capa;
    var asin = (b.asin || "").trim();
    if (/^[A-Z0-9]{10}$/i.test(asin))
      return "https://images-na.ssl-images-amazon.com/images/P/" + asin + ".01._SCLZZZZZZZ_.jpg";
    return "";
  }

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
  }); }

  function bookCard(b, cfg) {
    var url = bookUrl(b, cfg), cov = bookCover(b);
    var el = document.createElement("article");
    el.className = "book-card";
    el.innerHTML =
      '<a class="book-cover" href="' + esc(url) + '" target="_blank" rel="sponsored noopener noreferrer" aria-hidden="true" tabindex="-1">' +
        (cov ? '<img loading="lazy" alt="" src="' + esc(cov) + '" onerror="this.remove()">' : '') +
        '<span class="book-cover-fallback">' + esc(b.titulo) + '</span>' +
      '</a>' +
      '<div class="book-meta">' +
        '<h3><a href="' + esc(url) + '" target="_blank" rel="sponsored noopener noreferrer">' + esc(b.titulo) + '</a></h3>' +
        '<p class="book-by">' + esc(b.autores || "") + (b.edicao ? ' &middot; ' + esc(b.edicao) : '') + '</p>' +
        (b.nota ? '<p class="book-note">' + esc(b.nota) + '</p>' : '') +
        '<a class="btn book-btn" href="' + esc(url) + '" target="_blank" rel="sponsored noopener noreferrer">Ver na Amazon <span class="ar">→</span></a>' +
      '</div>';
    return el;
  }

  function booksForSlug(slug) {
    if (!window.LIVROS) return [];
    return window.LIVROS.filter(function (b) {
      var p = b.paginas || [];
      return p.indexOf("geral") >= 0 || p.indexOf("todas") >= 0 || p.indexOf(slug) >= 0;
    });
  }

  function disclosureEl(cfg) {
    var p = document.createElement("p");
    p.className = "book-disclosure";
    p.textContent = cfg.disclosure || "Como Associado da Amazon, este site recebe por compras qualificadas.";
    return p;
  }

  function initLivros() {
    var cfg = window.LIVROS_CONFIG || { amazonTag: "", marketplace: "https://www.amazon.com.br" };
    var slug = pageSlug();

    /* Página dedicada: catálogo completo agrupado por módulo */
    var full = document.getElementById("livros-catalogo");
    if (full && window.LIVROS) {
      renderCatalogo(full, cfg);
      var disc = document.getElementById("livros-disclosure");
      if (disc) disc.textContent = cfg.disclosure || "";
      return;
    }

    /* Demais páginas: bloco "Livros recomendados" antes do rodapé / paginação */
    if (slug === "livros" || slug === "glossario" || slug === "progresso" || slug === "apostila") return;
    var books = booksForSlug(slug);
    var mats = materiaisForSlug(slug);
    if (!books.length && !mats.length) return;

    var sec = document.createElement("section");
    sec.className = "book-rack-wrap";
    sec.setAttribute("aria-label", "Livros recomendados");
    var inner = '<div class="wrap"><div class="book-rack-head">' +
      '<h2>Livros sobre este tema</h2>' +
      '<a class="book-rack-all" href="' + (slug === "inicio" ? "" : "../") + 'livros.html">Ver todas as indicações →</a>' +
      '</div><div class="book-rack"></div></div>';
    sec.innerHTML = inner;
    var rack = sec.querySelector(".book-rack");
    books.slice(0, 3).forEach(function (b) { rack.appendChild(bookCard(b, cfg)); });
    if (!books.length) { sec.querySelector(".book-rack-head").remove(); rack.remove(); }
    if (mats.length) {
      var mh = document.createElement("div");
      mh.className = "book-rack-head mat-head";
      mh.innerHTML = '<h2>Para praticar este tema</h2><span class="mat-sub">Material para experimentar em casa ou no laboratório</span>';
      var mg = document.createElement("div");
      mg.className = "mat-rack";
      mats.slice(0, 4).forEach(function (m) { mg.appendChild(matCard(m)); });
      sec.querySelector(".wrap").appendChild(mh);
      sec.querySelector(".wrap").appendChild(mg);
    }
    sec.querySelector(".wrap").appendChild(disclosureEl(cfg));

    var pager = document.querySelector(".pager");
    if (pager && pager.parentNode) {
      pager.parentNode.insertBefore(sec, pager);
    } else {
      var footer = document.querySelector(".site-footer");
      if (footer && footer.parentNode) footer.parentNode.insertBefore(sec, footer);
      else document.body.appendChild(sec);
    }
  }

  function renderCatalogo(mount, cfg) {
    var ORDER = [
      ["geral", "Para toda a disciplina"],
      ["inicio", "Visão geral"],
      ["01-agua", "01 · Água e relações hídricas"],
      ["02-estomatos", "02 · Estômatos e transpiração"],
      ["03-nutricao", "03 · Nutrição mineral"],
      ["04-floema", "04 · Transporte no floema"],
      ["05-fotossintese", "05 · Fotossíntese"],
      ["06-respiracao", "06 · Respiração e metabolismo"],
      ["07-hormonios", "07 · Hormônios vegetais"],
      ["08-luz", "08 · Luz e fotomorfogênese"],
      ["09-tropismos", "09 · Movimentos e tropismos"],
      ["10-estresse", "10 · Fisiologia do estresse"]
    ];
    var shown = {};
    ORDER.forEach(function (pair) {
      var key = pair[0];
      var list = window.LIVROS.filter(function (b) {
        var p = b.paginas || [];
        if (key === "geral") return p.indexOf("geral") >= 0 || p.indexOf("todas") >= 0;
        return p.indexOf(key) >= 0 && p.indexOf("geral") < 0 && p.indexOf("todas") < 0;
      });
      if (!list.length) return;
      var h = document.createElement("h2");
      h.className = "catalogo-h";
      h.textContent = pair[1];
      mount.appendChild(h);
      var grid = document.createElement("div");
      grid.className = "book-rack";
      list.forEach(function (b) { shown[b.id] = 1; grid.appendChild(bookCard(b, cfg)); });
      mount.appendChild(grid);
    });
    if (window.MATERIAIS && window.MATERIAIS.length) {
      var t = document.createElement("h2");
      t.className = "catalogo-h catalogo-mat";
      t.id = "materiais";
      t.textContent = "Material prático por módulo";
      mount.appendChild(t);
      var intro = document.createElement("p");
      intro.className = "mat-intro";
      intro.textContent = "Instrumentos e insumos simples para ver, medir e testar o que cada módulo explica. Cada item abre uma busca na Amazon; compare modelos e avaliações antes de comprar.";
      mount.appendChild(intro);
      ORDER.forEach(function (pair) {
        var ms = window.MATERIAIS.filter(function (m) { return (m.paginas || [])[0] === pair[0]; });
        if (!ms.length) return;
        var h3 = document.createElement("h3");
        h3.className = "catalogo-sub";
        h3.textContent = pair[1];
        mount.appendChild(h3);
        var g = document.createElement("div");
        g.className = "mat-rack";
        ms.forEach(function (m) { g.appendChild(matCard(m)); });
        mount.appendChild(g);
      });
    }
    if (!mount.children.length) {
      mount.innerHTML = '<p>Nenhuma indicação cadastrada ainda. Edite <code>js/livros-data.js</code> ou use <a href="admin-livros.html">admin-livros.html</a>.</p>';
    }
  }

  /* ---------- Helper exposto p/ instrumentos ---------- */
  window.FV = {
    reduceMotion: !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches),
    clamp: function (v, a, b) { return Math.max(a, Math.min(b, v)); },
    lerp: function (a, b, t) { return a + (b - a) * t; },
    fmt: function (v, d) { return (typeof d === "number" ? v.toFixed(d) : String(v)); }
  };
})();
