#!/usr/bin/env python3
"""Gera as páginas da apostila (HTML estático) a partir dos arquivos Markdown.

Uso:
    python3 tools/gerar_apostila.py "/caminho/para/apostila"

Lê 00-SUMARIO.md, os módulos NN-*.md e os apêndices A*.md, copia as figuras e
escreve apostila.html (sumário) e apostila/*.html na raiz do site.
Sem dependências além da biblioteca padrão.
"""
import html
import pathlib
import re
import shutil
import sys

SRC = pathlib.Path(sys.argv[1])
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "apostila"

EMOJI = re.compile("[\U0001F000-\U0001FAFF\uFE0F\u26A0\u2705]")

# capítulo da apostila -> simulador do site que trata do mesmo assunto
SIMULADOR = {
    "03": ("01-agua", "Água e relações hídricas"), "04": ("01-agua", "Água e relações hídricas"),
    "10": ("02-estomatos", "Estômatos e transpiração"),
    "05": ("03-nutricao", "Nutrição mineral"), "13": ("03-nutricao", "Nutrição mineral"),
    "11": ("04-floema", "Transporte no floema"),
    "07": ("05-fotossintese", "Fotossíntese"), "08": ("05-fotossintese", "Fotossíntese"), "09": ("05-fotossintese", "Fotossíntese"),
    "12": ("06-respiracao", "Respiração e metabolismo"),
    "17": ("09-tropismos", "Movimentos e tropismos"),
    "18": ("07-hormonios", "Hormônios vegetais"), "19": ("07-hormonios", "Hormônios vegetais"),
    "20": ("07-hormonios", "Hormônios vegetais"), "21": ("07-hormonios", "Hormônios vegetais"),
    "22": ("07-hormonios", "Hormônios vegetais"),
    "16": ("08-luz", "Luz e fotomorfogênese"), "27": ("08-luz", "Luz e fotomorfogênese"),
    "31": ("10-estresse", "Fisiologia do estresse"),
}
# simulador do site -> capítulos da apostila (para o bloco "Leia na apostila")
LEITURA = {
    "01-agua": ["03", "04"], "02-estomatos": ["10", "21"], "03-nutricao": ["05", "06", "13"],
    "04-floema": ["11"], "05-fotossintese": ["07", "08", "09"], "06-respiracao": ["12"],
    "07-hormonios": ["17", "18", "19", "20", "21", "22"], "08-luz": ["16", "27"],
    "09-tropismos": ["17", "16"], "10-estresse": ["31", "30"],
}


def clean(s):
    return EMOJI.sub("", s).replace("  ", " ").strip()


def slugify(s):
    s = clean(s).lower()
    rep = str.maketrans("áàâãäéèêëíìîïóòôõöúùûüç", "aaaaaeeeeiiiiooooouuuuc")
    s = s.translate(rep)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60] or "secao"


# ------------------------------------------------------------ markdown -> html
class MD:
    def __init__(self, text):
        self.math = []
        self.has_math = False
        text = EMOJI.sub("", text)
        text = re.sub(r"\$\$([\s\S]+?)\$\$", self._keep_block, text)
        text = re.sub(r"\$(?!\s)([^$\n]{1,240}?)(?<!\s)\$", self._keep_inline, text)
        self.lines = text.split("\n")
        self.toc = []
        self.title = ""
        self.out = []

    def _keep_block(self, m):
        self.has_math = True
        self.math.append('<div class="apo-math">$$' + html.escape(m.group(1).strip()) + "$$</div>")
        return "\n\n\x00%d\x00\n\n" % (len(self.math) - 1)

    def _keep_inline(self, m):
        self.has_math = True
        self.math.append('<span class="apo-imath">$' + html.escape(m.group(1)) + "$</span>")
        return "\x00%d\x00" % (len(self.math) - 1)

    def inline(self, t):
        t = html.escape(t, quote=False)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        t = re.sub(r"\*\*([^*]+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\w*])\*([^*\n]+?)\*(?![\w*])", r"<em>\1</em>", t)
        t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', t)
        return re.sub(r"\x00(\d+)\x00", lambda m: self.math[int(m.group(1))], t)

    # ---- blocos
    def run(self):
        L, i, n = self.lines, 0, len(self.lines)
        para = []
        open_details = False
        flash = False

        def flush():
            nonlocal para
            if para:
                txt = para[0]
                for ln in para[1:]:
                    txt += ("<br>" if re.match(r"^[a-e]\) ", ln) else " ") + ln
                # figuras citadas no texto como `figuras/arquivo.svg` viram <figure> logo após o parágrafo
                figs = re.findall(r"`(figuras/[\w.-]+\.svg)`", txt)
                if figs:
                    txt = re.sub(r"\s*[,:]?\s*`figuras/[\w.-]+\.svg`", "", txt).strip()
                is_caption = bool(figs) and txt.startswith("**Figura")
                if txt and not is_caption:
                    parts = txt.split("<br>")
                    self.out.append("<p>" + "<br>".join(self.inline(p) for p in parts) + "</p>")
                for f in figs:
                    if is_caption:
                        cap = txt.replace("<br>", " ")
                    else:
                        mm = re.search(r"\*\*(Figura [\d.]+)[^*]*\*\*", txt)
                        cap = "**" + mm.group(1) + "**" if mm else ""
                    alt = html.escape(re.sub(r"[*`]", "", cap) or "Figura da apostila", quote=True)
                    self.out.append('<figure class="apo-fig"><img src="%s" alt="%s" loading="lazy">%s</figure>'
                                    % (f, alt, "<figcaption>%s</figcaption>" % self.inline(cap) if cap else ""))
                para = []

        while i < n:
            ln = L[i]
            s = ln.strip()
            if not s:
                flush(); i += 1; continue
            m = re.match(r"^\x00(\d+)\x00$", s)
            if m and self.math[int(m.group(1))].startswith("<div"):
                flush(); self.out.append(self.math[int(m.group(1))]); i += 1; continue
            m = re.match(r"^(#{1,4}) (.+)$", s)
            if m:
                flush()
                lvl, txt = len(m.group(1)), clean(m.group(2))
                if lvl == 1:
                    if not self.title:
                        self.title = txt
                    i += 1; continue
                if lvl == 2:
                    if open_details:
                        self.out.append("</div></details>"); open_details = False
                    flash = "flashcard" in txt.lower()
                    sid = slugify(txt)
                    self.toc.append((sid, txt))
                    if "gabarito" in txt.lower():
                        self.out.append('<h2 id="%s">%s</h2>' % (sid, self.inline(txt)))
                        self.out.append('<details class="deepen apo-gab"><summary>Mostrar o gabarito comentado</summary><div class="deepen-body">')
                        open_details = True
                    else:
                        self.out.append('<h2 id="%s">%s</h2>' % (sid, self.inline(txt)))
                else:
                    self.out.append("<h%d>%s</h%d>" % (lvl, self.inline(txt), lvl))
                i += 1; continue
            if re.match(r"^-{3,}$", s):
                flush(); i += 1; continue
            if s.startswith(">"):
                flush(); buf = []
                while i < n and L[i].strip().startswith(">"):
                    buf.append(L[i].strip()[1:].strip()); i += 1
                self.out.append("<blockquote>" + "<br>".join(self.inline(b) for b in buf if b) + "</blockquote>")
                continue
            if s.startswith("|") and i + 1 < n and re.match(r"^\|?[\s:|-]+\|?$", L[i + 1].strip()) and "-" in L[i + 1]:
                flush()
                cells = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
                head = cells(s); i += 2; rows = []
                while i < n and L[i].strip().startswith("|"):
                    rows.append(cells(L[i])); i += 1
                t = '<div class="tbl-wrap"><table><thead><tr>' + "".join("<th>%s</th>" % self.inline(c) for c in head) + "</tr></thead><tbody>"
                for r in rows:
                    t += "<tr>" + "".join("<td>%s</td>" % self.inline(c) for c in r) + "</tr>"
                self.out.append(t + "</tbody></table></div>")
                continue
            if re.match(r"^\s*([-*]|\d+\.) ", ln):
                flush(); block = []
                while i < n:
                    cur = L[i]
                    if not cur.strip():
                        if i + 1 < n and re.match(r"^\s*([-*]|\d+\.) |^\s{2,}\S", L[i + 1]):
                            i += 1; continue
                        break
                    if not re.match(r"^\s*([-*]|\d+\.) ", cur) and not cur.startswith(" "):
                        break
                    block.append(cur); i += 1
                self.out.append(self.listing(block, flash))
                continue
            para.append(s); i += 1
        flush()
        if open_details:
            self.out.append("</div></details>")
        return "\n".join(self.out)

    def listing(self, block, flash):
        items = []          # (indent, ordered, text)
        for ln in block:
            m = re.match(r"^(\s*)([-*]|\d+\.) (.*)$", ln)
            if m:
                items.append([len(m.group(1)), m.group(2)[0].isdigit(), m.group(3).strip()])
            elif items:
                items[-1][2] += " " + ln.strip()

        def build(pos, indent):
            ordered = items[pos][1]
            h = "<ol%s>" % (' class="apo-flash"' if flash and ordered else "") if ordered else "<ul>"
            while pos < len(items) and items[pos][0] >= indent:
                if items[pos][0] > indent:
                    sub, pos = build(pos, items[pos][0])
                    h = h[:-5] + sub + "</li>" if h.endswith("</li>") else h + sub
                    continue
                txt = items[pos][2]
                if flash and ordered and " → " in txt:
                    q, a = txt.split(" → ", 1)
                    h += '<li><span class="fq">%s</span><button type="button" class="fa" aria-expanded="false"><span>%s</span></button></li>' % (self.inline(q), self.inline(a))
                else:
                    h += "<li>%s</li>" % self.inline(txt)
                pos += 1
            return h + ("</ol>" if ordered else "</ul>"), pos

        out, pos = "", 0
        while pos < len(items):
            part, pos = build(pos, items[pos][0])
            out += part
        return out


# ------------------------------------------------------------------- páginas
LEAF = ('<svg class="leaf" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M11 20A7 7 0 0 1 4 13c0-5 4-9 12-9 0 8-4 13-9 13Z"/><path d="M4 20c2-4 5-7 9-9"/></svg>')
SUN = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/>'
       '<path d="M12 2v2M12 20v2M4 12H2M22 12h-2M5 5 3.6 3.6M20.4 20.4 19 19M19 5l1.4-1.4M3.6 20.4 5 19"/></svg>')
KATEX = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">\n'
         '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>\n'
         '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" '
         'onload="renderMathInElement(document.querySelector(\'.apo\'),{delimiters:[{left:\'$$\',right:\'$$\',display:true},{left:\'$\',right:\'$\',display:false}],throwOnError:false})"></script>\n')
FLASH_JS = ('<script>document.querySelectorAll(".apo-flash .fa").forEach(function(b){b.addEventListener("click",function(){'
            'var on=b.classList.toggle("on");b.setAttribute("aria-expanded",on?"true":"false");});});</script>\n')


def page(title, desc, hero, body, up, math=False, extra_js=""):
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | Fisiologia Vegetal</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}css/style.css">
{KATEX if math else ""}</head>
<body>
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>

<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{up}index.html">
      {LEAF}
      Fisiologia Vegetal
    </a>
    <nav class="site-nav" aria-label="Principal">
      <a href="{up}index.html#modulos">Módulos</a>
      <a href="{up}apostila.html">Apostila</a>
      <a href="{up}livros.html">Livros</a>
      <a href="{up}glossario.html">Glossário</a>
      <button class="theme-toggle" type="button" aria-label="Alternar tema claro/escuro">
        {SUN}
      </button>
    </nav>
  </div>
</header>

<main id="conteudo">
{hero}
{body}
</main>

<footer class="site-footer">
  <div class="wrap">
    <div class="refs">
      <b>Sobre a apostila</b>
      Guia Prático de Fisiologia Vegetal — material de estudo original, com texto, figuras e exercícios próprios, organizado segundo o currículo clássico da disciplina.
    </div>
    <div><a href="{up}index.html">Início</a> · <a href="{up}apostila.html">Sumário da apostila</a> · <a href="{up}glossario.html">Glossário</a></div>
  </div>
</footer>

<script src="{up}js/livros-data.js"></script>
<script src="{up}js/gamify.js"></script>
<script src="{up}js/main.js"></script>
{extra_js}</body>
</html>
'''


def main():
    sumario = (SRC / "00-SUMARIO.md").read_text(encoding="utf-8")
    units, cur = [], None
    for ln in sumario.split("\n"):
        m = re.match(r"^### (.+)$", ln)
        if m:
            cur = {"nome": clean(m.group(1)), "caps": []}; units.append(cur); continue
        m = re.match(r"^- \*\*(.+?)\*\* — `([\w.-]+\.md)`", ln)
        if m and cur:
            cur["caps"].append({"rot": clean(m.group(1)), "arq": m.group(2), "sub": ""}); continue
        m = re.match(r"^\s+- (.+)$", ln)
        if m and cur and cur["caps"]:
            cur["caps"][-1]["sub"] = clean(m.group(1))
    units = [u for u in units if u["caps"]]
    flat = [c for u in units for c in u["caps"]]
    for u in units:
        for c in u["caps"]:
            c["unidade"] = u["nome"]
            c["html"] = c["arq"][:-3] + ".html"
            c["num"] = c["arq"].split("-")[0]
            rot = c["rot"].split(" — ", 1)
            c["kicker"], c["titulo"] = (rot[0], rot[1]) if len(rot) == 2 else ("", c["rot"])

    OUT.mkdir(exist_ok=True)
    fig_out = OUT / "figuras"
    fig_out.mkdir(exist_ok=True)
    for f in (SRC / "figuras").glob("*.svg"):
        shutil.copyfile(f, fig_out / f.name)

    for idx, c in enumerate(flat):
        md = MD((SRC / c["arq"]).read_text(encoding="utf-8"))
        body = md.run()
        chips = "".join('<a href="#%s">%s</a>' % (sid, html.escape(t)) for sid, t in md.toc)
        sim = SIMULADOR.get(c["num"])
        sim_html = ""
        if sim:
            sim_html = ('<a class="apo-sim" href="../modulos/%s.html"><img src="../assets/img/%s-p.webp" alt="" loading="lazy" width="640" height="480">'
                        '<span><small>Simulador interativo deste tema</small><strong>%s</strong><em>Abrir o simulador →</em></span></a>' % (sim[0], sim[0], sim[1]))
        prev = flat[idx - 1] if idx else None
        nxt = flat[idx + 1] if idx + 1 < len(flat) else None
        pager = '<div class="pager">'
        pager += ('<a class="prev" href="%s"><span>Anterior</span><strong>%s</strong></a>' % (prev["html"], html.escape(prev["rot"]))
                  if prev else '<a class="prev" href="../apostila.html"><span>Voltar</span><strong>Sumário da apostila</strong></a>')
        pager += ('<a class="next" href="%s"><span>Próximo</span><strong>%s</strong></a>' % (nxt["html"], html.escape(nxt["rot"]))
                  if nxt else '<a class="next" href="../apostila.html"><span>Fim</span><strong>Sumário da apostila</strong></a>')
        pager += "</div>"
        hero = ('  <section class="module-hero apo-hero">\n    <div class="wrap">\n'
                '      <p class="kicker">Apostila · %s</p>\n      <h1>%s</h1>\n      <p class="lead">%s</p>\n    </div>\n  </section>'
                % (html.escape(c["unidade"].split(" — ")[0] + (" · " + c["kicker"] if c["kicker"] else "")),
                   html.escape(c["titulo"]), html.escape(c["sub"] or c["unidade"])))
        content = ('  <div class="wrap prose apo">\n    <nav class="apo-toc" aria-label="Seções deste capítulo">%s</nav>\n%s\n%s\n%s\n  </div>'
                   % (chips, sim_html, body, pager))
        (OUT / c["html"]).write_text(
            page(c["rot"], (c["sub"] or c["titulo"])[:150], hero, content, "../", md.has_math, FLASH_JS), encoding="utf-8")

    # ---- sumário (apostila.html na raiz)
    intro = MD(sumario.split("## Sumário")[0].split("---", 1)[-1])
    intro_html = intro.run()
    roteiro = ""
    if "## Roteiro rápido" in sumario:
        r = MD("## Roteiro rápido" + sumario.split("## Roteiro rápido", 1)[1])
        roteiro = r.run()
    grid = ""
    for u in units:
        grid += '<section class="apo-unit"><h2>%s</h2><div class="apo-grid">' % html.escape(u["nome"])
        for c in u["caps"]:
            grid += ('<a class="apo-card" href="apostila/%s"><span class="apo-num">%s</span><strong>%s</strong>%s</a>'
                     % (c["html"], html.escape(c["kicker"] or c["num"]), html.escape(c["titulo"]),
                        "<small>%s</small>" % html.escape(c["sub"]) if c["sub"] else ""))
        grid += "</div></section>"
    n_mod = sum(1 for c in flat if c["num"].isdigit())
    hero = ('  <section class="module-hero apo-hero">\n    <div class="wrap">\n      <p class="kicker">Material de estudo</p>\n'
            '      <h1>Guia Prático de Fisiologia Vegetal</h1>\n'
            '      <p class="lead">A apostila completa da disciplina: teoria em blocos curtos, quadros-resumo, erros clássicos, '
            'exercícios com gabarito comentado e flashcards.</p>\n'
            '      <ul class="hero-stats"><li><strong>%d</strong><span>módulos</span></li><li><strong>%d</strong><span>unidades</span></li>'
            '<li><strong>94</strong><span>figuras</span></li><li><strong>4</strong><span>apêndices</span></li></ul>\n    </div>\n  </section>'
            % (n_mod, sum(1 for u in units if u["nome"].startswith("Unidade"))))
    body = ('  <div class="wrap apo apo-index">\n    <div class="prose">%s</div>\n%s\n    <div class="prose">%s</div>\n  </div>'
            % (intro_html, grid, roteiro))
    (ROOT / "apostila.html").write_text(
        page("Apostila — Guia Prático de Fisiologia Vegetal",
             "Apostila completa de Fisiologia Vegetal: 31 módulos com teoria, exercícios com gabarito e flashcards.",
             hero, body, "", intro.has_math), encoding="utf-8")

    # ---- bloco "Leia na apostila" nos módulos interativos
    by_num = {c["num"]: c for c in flat}
    for slug, nums in LEITURA.items():
        p = ROOT / "modulos" / (slug + ".html")
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'\n    <aside class="apo-ler"[\s\S]*?</aside>\n', "\n", s)
        links = "".join('<li><a href="../apostila/%s"><span>%s</span>%s</a></li>'
                        % (by_num[x]["html"], html.escape(by_num[x]["kicker"]), html.escape(by_num[x]["titulo"])) for x in nums if x in by_num)
        block = ('\n    <aside class="apo-ler" aria-label="Leia na apostila">\n      <h2>Leia na apostila</h2>\n'
                 '      <p>Teoria completa, exercícios com gabarito e flashcards deste tema:</p>\n      <ul>%s</ul>\n    </aside>\n' % links)
        marker = '    <section class="exercicios"'
        assert s.count(marker) == 1, slug
        p.write_text(s.replace(marker, block.lstrip("\n") + "\n" + marker), encoding="utf-8")

    print("ok:", len(flat), "páginas +", len(list(fig_out.glob('*.svg'))), "figuras")


main()
