#!/usr/bin/env python3
"""Gera as páginas da apostila (HTML estático) a partir dos arquivos Markdown.

Uso:
    python3 tools/gerar_apostila.py "/caminho/para/apostila"

Lê 00-SUMARIO.md, os módulos NN-*.md e os apêndices A*.md, copia as figuras e
escreve apostila.html (sumário) e apostila/*.html na raiz do site.
Sem dependências além da biblioteca padrão.
"""
import html
import json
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
    def __init__(self, text, quiz=None):
        self.quiz = quiz            # identificador do banco de questões deste capítulo
        self.figs = []              # (arquivo, legenda) na ordem em que aparecem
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
                    # legenda própria de cada figura, pelo número que está no nome do arquivo
                    fm = re.search(r"fig-(\d+)-(\d+)", f)
                    rot = "Figura %d.%d" % (int(fm.group(1)), int(fm.group(2))) if fm else "Figura"
                    plano = re.sub(r"[*`]", "", txt.replace("<br>", " "))
                    dm = re.search(re.escape(rot) + r"\s*—\s*(.+?)(?=\s*Figura \d+\.\d+|$)", plano)
                    desc = dm.group(1).strip(" .;,") if dm and is_caption else ""
                    cap = "**" + rot + "**" + (" — " + desc + "." if desc else "")
                    self.figs.append((f, cap))
                    alt = html.escape(re.sub(r"[*`]", "", cap) or "Figura da apostila", quote=True)
                    fc = "<figcaption>%s</figcaption>" % self.inline(cap) if cap else ""
                    ilu = ilustracao(f)
                    if ilu:   # ilustração pintada + esquema com rótulos recolhido
                        self.out.append('<figure class="apo-fig apo-ilu"><img src="%s" width="1280" height="960" alt="%s" loading="lazy">%s'
                                        '<details class="apo-esq"><summary>Ver esquema com rótulos</summary>'
                                        '<a href="%s" target="_blank" rel="noopener" title="Abrir o esquema ampliado"><img src="%s" alt="Esquema com rótulos: %s" loading="lazy"></a></details></figure>'
                                        % (ilu, alt, fc, f, f, alt))
                    else:
                        self.out.append('<figure class="apo-fig"><img src="%s" alt="%s" loading="lazy">%s</figure>' % (f, alt, fc))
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
                    if self.quiz and "lista de exerc" in txt.lower():
                        self.toc.append(("treino", "Treino interativo"))
                        self.out.append('<h2 id="treino">Treino interativo</h2>'
                                        '<p>Questões de múltipla escolha e de verdadeiro ou falso deste capítulo, sorteadas a cada tentativa.</p>'
                                        '<section class="exercicios" data-modulo="%s" aria-label="Treino interativo"></section>' % self.quiz)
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


def ilustracao(f, mini=False):
    """Caminho (relativo a apostila/) da ilustração pintada de uma figura, se existir."""
    nome = pathlib.Path(f).stem + ("-p" if mini else "") + ".webp"
    return "ilustracoes/" + nome if (ROOT / "apostila" / "ilustracoes" / nome).exists() else ""


def inl(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*([^*]+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"(?<![\w*])\*([^*\n]+?)\*(?![\w*])", r"<em>\1</em>", t)


def parse_exercicios(text, num):
    """Múltipla escolha (seção A) e V/F (seção B) de um capítulo, com a resposta tirada do gabarito."""
    text = EMOJI.sub("", text)
    m = re.search(r"^## .*[Ee]xerc.*$", text, re.M)
    g = re.search(r"^## .*Gabarito.*$", text, re.M)
    if not m or not g:
        return []
    lista, gab = text[m.end():g.start()], text[g.end():]
    nxt = re.search(r"^## ", gab, re.M)
    gab = gab[:nxt.start()] if nxt else gab
    ans = {int(a): b for a, b in re.findall(r"^\*\*(\d+)\.\s*\(?([a-e]|Verdadeir[oa]|Fals[oa])\b", gab, re.M)}
    out = []
    for sec in re.split(r"^### ", lista, flags=re.M):
        head = sec.split("\n", 1)[0]
        kind = "mc" if head.startswith("A.") else "vf" if head.startswith("B.") else None
        if not kind:
            continue
        for qm in re.finditer(r"^\*\*(\d+)\.\*\*\s*([\s\S]*?)(?=^\*\*\d+\.\*\*|\Z)", sec, re.M):
            n, body = int(qm.group(1)), " ".join(qm.group(2).split())
            if "$" in body or "figuras/" in body or "---" in body or n not in ans:
                continue
            a = ans[n]
            if kind == "vf":
                if a[0] not in "VF":
                    continue
                stem = re.sub(r"^\(\s*\)\s*", "", body)
                v = a.startswith("V")
                out.append({"id": "apo-%s-%d" % (num, n), "t": "vf", "q": inl(stem), "o": [["Verdadeiro", v], ["Falso", not v]]})
            else:
                parts = re.split(r"(?:^|\s)([a-e])\)\s+", body)
                stem, letters, opts = parts[0].strip(), parts[1::2], parts[2::2]
                if letters[:4] != list("abcd") or len(letters) != len(set(letters)) or len(a) != 1 or a not in letters or not stem:
                    continue
                out.append({"id": "apo-%s-%d" % (num, n), "t": "mc", "q": inl(stem),
                            "o": [[inl(o.strip()), l == a] for l, o in zip(letters, opts)]})
    return out


def svg_titulo(path):
    m = re.search(r"<text[^>]*>([^<]{6,120})</text>", path.read_text(encoding="utf-8"))
    return html.unescape(m.group(1)).strip() if m else ""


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

<script src="{up}js/exercicios-apostila.js"></script>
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
        # esquema com o layout corrigido (tools/figuras-corrigidas) tem prioridade sobre o original
        corr = ROOT / "tools" / "figuras-corrigidas" / f.name
        shutil.copyfile(corr if corr.exists() else f, fig_out / f.name)

    banco, figuras = {}, {}
    for idx, c in enumerate(flat):
        fonte = (SRC / c["arq"]).read_text(encoding="utf-8")
        if c["num"].isdigit():
            qs = parse_exercicios(fonte, c["num"])
            if qs:
                banco[c["num"]] = qs
        md = MD(fonte, "apo-" + c["num"] if c["num"] in banco else None)
        body = md.run()
        figuras[c["num"]] = md.figs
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

    # ---- banco de questões da apostila (entra nos módulos interativos e nos capítulos)
    js = ("/* Gerado por tools/gerar_apostila.py — questões de múltipla escolha e V/F da apostila.\n"
          "   Não edite à mão: altere a apostila e rode o gerador. */\n"
          "window.EXERCICIOS_APOSTILA = " + json.dumps(banco, ensure_ascii=False, separators=(",", ":")) + ";\n"
          "(function () {\n"
          "  var A = window.EXERCICIOS_APOSTILA, M = " + json.dumps(LEITURA) + ";\n"
          "  var E = window.EXERCICIOS = window.EXERCICIOS || {};\n"
          "  Object.keys(A).forEach(function (k) { E[\"apo-\" + k] = A[k]; });\n"
          "  Object.keys(M).forEach(function (s) { M[s].forEach(function (k) { if (A[k]) E[s] = (E[s] || []).concat(A[k]); }); });\n"
          "})();\n")
    (ROOT / "js" / "exercicios-apostila.js").write_text(js, encoding="utf-8")
    total_apo = sum(len(v) for v in banco.values())

    # ---- módulos interativos: esquemas da apostila + "Leia na apostila" + banco ampliado
    by_num = {c["num"]: c for c in flat}
    for slug, nums in LEITURA.items():
        p = ROOT / "modulos" / (slug + ".html")
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'\n    <aside class="apo-ler"[\s\S]*?</aside>\n', "\n", s)
        s = re.sub(r'\n    <section class="fig-galeria"[\s\S]*?</section>\n', "\n", s)
        cards = ""
        for x in nums:
            for f, cap in figuras.get(x, []):
                capt = re.sub(r"[*`]", "", cap).strip()
                if "—" not in capt:
                    t = svg_titulo(SRC / f)
                    capt = (capt + " — " + t) if capt and t else (capt or t)
                ilu, mini = ilustracao(f), ilustracao(f, True)
                if ilu:
                    cards += ('<figure class="apo-fig apo-ilu"><a href="../apostila/%s" target="_blank" rel="noopener" title="Abrir a ilustração ampliada">'
                              '<img src="../apostila/%s" width="640" height="480" alt="%s" loading="lazy"></a><figcaption>%s <a href="../apostila/%s">ver no capítulo</a></figcaption></figure>'
                              % (ilu, mini or ilu, html.escape(capt, quote=True), html.escape(capt), by_num[x]["html"]))
                else:
                    cards += ('<figure class="apo-fig"><a href="../apostila/%s" target="_blank" rel="noopener" title="Abrir a figura ampliada">'
                              '<img src="../apostila/%s" alt="%s" loading="lazy"></a><figcaption>%s <a href="../apostila/%s">ver no capítulo</a></figcaption></figure>'
                              % (f, f, html.escape(capt, quote=True), html.escape(capt), by_num[x]["html"]))
        galeria = ('    <section class="fig-galeria" aria-label="Ilustrações do tema">\n      <h2>Ilustrações do tema</h2>\n'
                   '      <p>Ilustrações da apostila sobre este assunto. Clique para ampliar; o esquema com rótulos está no capítulo.</p>\n      <div class="fig-grid">%s</div>\n    </section>\n' % cards) if cards else ""
        links = "".join('<li><a href="../apostila/%s"><span>%s</span>%s</a></li>'
                        % (by_num[x]["html"], html.escape(by_num[x]["kicker"]), html.escape(by_num[x]["titulo"])) for x in nums if x in by_num)
        ler = ('    <aside class="apo-ler" aria-label="Leia na apostila">\n      <h2>Leia na apostila</h2>\n'
               '      <p>Teoria completa, exercícios com gabarito e flashcards deste tema:</p>\n      <ul>%s</ul>\n    </aside>\n' % links)
        marker = '    <section class="exercicios"'
        assert s.count(marker) == 1, slug
        s = s.replace(marker, galeria + "\n" + ler + "\n" + marker)
        if "js/exercicios-apostila.js" not in s:
            a = '<script src="../js/exercicios-data.js"></script>'
            assert s.count(a) == 1, slug
            s = s.replace(a, a + '\n<script src="../js/exercicios-apostila.js"></script>')
        p.write_text(s, encoding="utf-8")

    # ---- página inicial: temas que só existem na apostila + total de exercícios
    p = ROOT / "index.html"
    s = p.read_text(encoding="utf-8")
    extras = [c for c in flat if c["num"].isdigit() and c["num"] not in SIMULADOR]
    bloco = ('<!-- apostila-temas:inicio -->\n    <div class="wrap apo-temas">\n      <h3>Mais temas, com teoria e treino interativo na apostila</h3>\n      <div class="apo-grid">'
             + "".join('<a class="apo-card" href="apostila/%s"><span class="apo-num">%s</span><strong>%s</strong></a>'
                       % (c["html"], html.escape(c["kicker"]), html.escape(c["titulo"])) for c in extras)
             + '</div>\n    </div>\n    <!-- apostila-temas:fim -->')
    if "<!-- apostila-temas:inicio -->" in s:
        s = re.sub(r"<!-- apostila-temas:inicio -->[\s\S]*?<!-- apostila-temas:fim -->", lambda m: bloco, s)
    else:
        a = '      </ul>\n    </div>\n  </section>\n\n  <!-- Como usar -->'
        assert s.count(a) == 1
        s = s.replace(a, '      </ul>\n    </div>\n    ' + bloco + '\n  </section>\n\n  <!-- Como usar -->')
    s = re.sub(r"<li><strong>\d+</strong><span>exercícios</span></li>",
               "<li><strong>%d</strong><span>exercícios</span></li>" % (130 + total_apo), s)
    p.write_text(s, encoding="utf-8")

    print("ok:", len(flat), "páginas +", len(list(fig_out.glob('*.svg'))), "figuras +", total_apo, "questões da apostila")


main()
