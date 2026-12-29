// Builds smartfind_ieee.tex (IEEEtran, for Overleaf) and smartfind_ieee.docx (IEEE two-column layout)
// from content.js. Run:  node paper/build_paper.js   (needs the "docx" npm package)
const fs = require("fs");
const path = require("path");
const C = require("./content.js");
const D = require("docx");
const {
  Document, Packer, Paragraph, TextRun, Tab, ImageRun, Table, TableRow, TableCell, AlignmentType, TabStopType,
  WidthType, BorderStyle, SectionType, HeadingLevel, LevelFormat, VerticalAlign,
} = D;

const DIR = __dirname;
const ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"];

// ---------------------------------------------------------------- numbering of refs, figures, tables, equations
const refOrder = [];
const labels = {};
let nFig = 0, nTab = 0, nEq = 0;
const allText = [C.abstract, ...C.body.flatMap(b => [b.text || "", ...(b.items || []), b.cap || ""])].join(" ");
for (const m of allText.matchAll(/\[@([^\]]+)\]/g))
  for (const k of m[1].split(",").map(s => s.trim()))
    if (!refOrder.includes(k)) { if (!C.refs[k]) throw new Error("unknown ref " + k); refOrder.push(k); }
for (const k of Object.keys(C.refs)) if (!refOrder.includes(k)) throw new Error("ref never cited: " + k);
for (const b of C.body) {
  if (b.t === "fig") labels[b.label] = String(++nFig);
  if (b.t === "table") labels[b.label] = ROMAN[nTab++];
  if (b.t === "eq") labels[b.label] = String(++nEq);
}

// ---------------------------------------------------------------- inline markup tokenizer
const TOKEN = /(\$[^$]+\$|\[@[^\]]+\]|\[#[^\]]+\]|\*\*[^*]+\*\*|\*[^*]+\*)/;
function tokens(s) {
  return s.split(TOKEN).filter(x => x !== "").map(x => {
    if (x.startsWith("$")) return { math: x.slice(1, -1) };
    if (x.startsWith("[@")) return { cite: x.slice(2, -1).split(",").map(k => k.trim()) };
    if (x.startsWith("[#")) return { ref: x.slice(2, -1) };
    if (x.startsWith("**")) return { text: x.slice(2, -2), bold: true };
    if (x.startsWith("*")) return { text: x.slice(1, -1), italic: true };
    return { text: x };
  });
}

// ---------------------------------------------------------------- LaTeX output
function texEsc(s) {
  let out = s.replace(/\\/g, "\\textbackslash{}").replace(/([&%#_{}])/g, "\\$1")
    .replace(/~/g, "\\textasciitilde{}").replace(/\^/g, "\\^{}").replace(/>/g, "\\textgreater{}");
  out = out.replace(/"([^"]*)"/g, "``$1''");
  return out.replace(/ä/g, '\\"{a}').replace(/ć/g, "\\'{c}").replace(/é/g, "\\'{e}");
}
function texInline(s) {
  return tokens(s).map(t => {
    if (t.math) return "$" + t.math + "$";
    if (t.cite) return "~\\cite{" + t.cite.join(",") + "}";
    if (t.ref) return "\\ref{" + t.ref + "}";
    const e = texEsc(t.text);
    return t.bold ? "\\textbf{" + e + "}" : t.italic ? "\\textit{" + e + "}" : e;
  }).join("").replace(/ ~\\cite/g, "~\\cite").replace(/Fig\. \\ref/g, "Fig.~\\ref").replace(/Table \\ref/g, "Table~\\ref");
}
function buildTex() {
  const L = [];
  L.push("\\documentclass[conference,a4paper]{IEEEtran}", "\\usepackage{cite}", "\\usepackage{amsmath,amssymb}",
    "\\usepackage{graphicx}", "\\usepackage[T1]{fontenc}", "", "\\begin{document}", "",
    "\\title{" + texEsc(C.title) + "}", "", "\\author{");
  L.push(C.authors.map(a => "\\IEEEauthorblockN{" + texEsc(a.name) + "}\n\\IEEEauthorblockA{" +
    a.lines.map(l => /College/.test(l) ? "\\textit{" + texEsc(l) + "}" : texEsc(l)).join(" \\\\\n") + "}").join("\n\\and\n"));
  L.push("}", "", "\\maketitle", "", "\\begin{abstract}", texInline(C.abstract), "\\end{abstract}", "",
    "\\begin{IEEEkeywords}", texEsc(C.keywords), "\\end{IEEEkeywords}", "");
  for (const b of C.body) {
    if (b.t === "h1") L.push("\\section{" + texEsc(b.text) + "}");
    else if (b.t === "h2") L.push("\\subsection{" + texEsc(b.text) + "}");
    else if (b.t === "p") L.push(texInline(b.text), "");
    else if (b.t === "list") L.push("\\begin{itemize}", ...b.items.map(i => "\\item " + texInline(i)), "\\end{itemize}", "");
    else if (b.t === "eq") L.push("\\begin{equation}", b.tex, "\\label{" + b.label + "}", "\\end{equation}");
    else if (b.t === "fig") L.push("\\begin{figure}[t]", "\\centering", "\\includegraphics[width=\\columnwidth]{" + b.file + "}",
      "\\caption{" + texInline(b.cap) + "}", "\\label{" + b.label + "}", "\\end{figure}", "");
    else if (b.t === "table") {
      L.push("\\begin{table}[t]", "\\caption{" + texInline(b.cap) + "}", "\\label{" + b.label + "}", "\\centering", "\\footnotesize",
        "\\begin{tabular}{l" + "r".repeat(b.head.length - 1) + "}", "\\hline",
        b.head.map(texInline).join(" & ") + " \\\\", "\\hline",
        ...b.rows.map(r => r.map(texInline).join(" & ") + " \\\\"), "\\hline", "\\end{tabular}");
      if (b.note) L.push("", "\\vspace{2pt}", "{\\scriptsize " + texInline(b.note) + "}");
      L.push("\\end{table}", "");
    } else if (b.t === "ack") L.push("\\section*{Acknowledgment}", texInline(b.text), "");
  }
  L.push("\\begin{thebibliography}{00}");
  for (const k of refOrder) L.push("\\bibitem{" + k + "} " + texInline(C.refs[k]));
  L.push("\\end{thebibliography}", "", "\\end{document}", "");
  fs.writeFileSync(path.join(DIR, "smartfind_ieee.tex"), L.join("\n"));
}

// ---------------------------------------------------------------- Word output
const FONT = "Times New Roman";
const PAGE = { size: { width: 11906, height: 16838 }, margin: { top: 1077, bottom: 1440, left: 812, right: 812 } };
const GAP = 239;
const COLW = Math.floor((11906 - 812 * 2 - GAP) / 2);   // 5021 dxa = 88.9 mm

function smart(s) {
  return s.replace(/--/g, "\u2013").replace(/"([^"]*)"/g, "\u201C$1\u201D").replace(/'/g, "\u2019");
}

// Minimal LaTeX-math to Word runs: italics for single letters, sub/superscripts, common symbols.
const SYM = { cdot: "\u00B7", times: "\u00D7", geq: "\u2265", leq: "\u2264", beta: "\u03B2", lambda: "\u03BB",
  kappa: "\u03BA", sum: "\u2211", log: "log", exp: "exp", max: "max", min: "min", "|": "\u2016", ",": "\u2009",
  ";": " ", quad: "  ", in: "\u2208" };
function mathRuns(tex, size, tight = false) {
  const runs = [];
  let i = 0;
  const push = (text, o = {}) => runs.push({ text, ...o });
  function group() {             // read {..} or a single token, return its source
    while (tex[i] === " ") i++;
    if (tex[i] === "{") {
      let depth = 0, j = i;
      for (; j < tex.length; j++) { if (tex[j] === "{") depth++; else if (tex[j] === "}" && --depth === 0) break; }
      const g = tex.slice(i + 1, j); i = j + 1; return g;
    }
    if (tex[i] === "\\") { let j = i + 1; while (j < tex.length && /[a-zA-Z]/.test(tex[j])) j++; if (j === i + 1) j++; const g = tex.slice(i, j); i = j; return g; }
    return tex[i++];
  }
  function sub(src, o, t = tight) { for (const r of mathRuns(src, size, t)) runs.push({ ...r, ...o }); }
  const last = () => (runs.length ? runs[runs.length - 1].text : "");
  const sp = (x) => (tight ? x : " " + x + " ");
  while (i < tex.length) {
    const ch = tex[i];
    if (ch === " ") { i++; continue; }
    if (ch === "\\") {
      let j = i + 1; while (j < tex.length && /[a-zA-Z]/.test(tex[j])) j++; if (j === i + 1) j++;
      const name = tex.slice(i + 1, j); i = j;
      if (name === "frac") {
        const a = group(), b = group();
        const wrap = s => (s.replace(/\\[a-zA-Z]+|[{} ]/g, "").length > 1 ? ["(", ")"] : ["", ""]);
        const [a0, a1] = wrap(a), [b0, b1] = wrap(b);
        push(a0); sub(a, {}); push(a1 + " / " + b0); sub(b, {}); push(b1);
      } else if (["mathrm", "text", "operatorname"].includes(name)) push(group().replace(/\\,/g, " "));
      else if (name === "mathbf") push(group(), { bold: true, italic: false });
      else if (name === "geq" || name === "leq") push(sp(SYM[name]));
      else if (name === "log") push(tex.slice(i).trimStart()[0] === "_" ? "log" : "log ");
      else if (name in SYM) push(SYM[name]);
      else push(name);
    } else if (ch === "_" || ch === "^") {
      i++; sub(group(), ch === "_" ? { subScript: true } : { superScript: true }, true);
    } else if (ch === "{" || ch === "}") i++;
    else if (/[a-zA-Z]/.test(ch)) { push(ch, { italic: true }); i++; }
    else if ("=+<>".includes(ch)) { push(sp(ch)); i++; }
    else if (ch === "-") { const l = last(); push(!l || /[(=]\s*$/.test(l) ? "\u2212" : sp("\u2212")); i++; }
    else { push(ch); i++; }
  }
  return runs;
}
function wordRuns(s, o = {}) {
  const size = o.size || 20;
  const out = [];
  for (const t of tokens(s)) {
    if (t.math) for (const r of mathRuns(t.math)) out.push(new TextRun({ text: r.text, italics: r.italic, bold: r.bold,
      subScript: r.subScript, superScript: r.superScript, size, font: FONT }));
    else if (t.cite) out.push(new TextRun({ text: t.cite.map(k => "[" + (refOrder.indexOf(k) + 1) + "]").join(", "), size, font: FONT }));
    else if (t.ref) out.push(new TextRun({ text: labels[t.ref], size, font: FONT }));
    else out.push(new TextRun({ text: smart(t.text), bold: t.bold || o.bold, italics: t.italic || o.italic,
      smallCaps: o.smallCaps, size, font: FONT }));
  }
  return out;
}
const body = (s) => new Paragraph({ children: wordRuns(s), alignment: AlignmentType.JUSTIFIED,
  indent: { firstLine: 204 }, spacing: { after: 0, line: 240 } });

function imageSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), data: b };
}

const NONE = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const RULE = { style: BorderStyle.SINGLE, size: 6, color: "000000" };
const THIN = { style: BorderStyle.SINGLE, size: 4, color: "000000" };

function wordTable(b) {
  const n = b.head.length;
  const first = n <= 3 ? Math.round(COLW * 0.5) : n === 4 ? Math.round(COLW * 0.46) : n === 5 ? Math.round(COLW * 0.38) : Math.round(COLW * 0.30);
  const rest = Math.floor((COLW - first) / (n - 1));
  const widths = [COLW - rest * (n - 1), ...Array(n - 1).fill(rest)];
  const cell = (txt, ci, isHead, isLast) => new TableCell({
    width: { size: widths[ci], type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER,
    margins: { top: 30, bottom: 30, left: 60, right: 60 },
    borders: { top: isHead ? RULE : NONE, bottom: isHead ? THIN : isLast ? RULE : NONE, left: NONE, right: NONE },
    children: [new Paragraph({ children: wordRuns(txt, { size: 16 }), keepNext: !isLast, keepLines: true,
      alignment: ci ? AlignmentType.RIGHT : AlignmentType.LEFT })],
  });
  const rows = [new TableRow({ tableHeader: true, children: b.head.map((h, ci) => cell(h, ci, true, false)) }),
    ...b.rows.map((r, ri) => new TableRow({ children: r.map((c, ci) => cell(c, ci, false, ri === b.rows.length - 1)) }))];
  const out = [
    new Paragraph({ children: [new TextRun({ text: "TABLE " + labels[b.label], size: 16, font: FONT })],
      alignment: AlignmentType.CENTER, spacing: { before: 160, after: 0 }, keepNext: true }),
    new Paragraph({ children: wordRuns(b.cap, { size: 16, smallCaps: true }), alignment: AlignmentType.CENTER,
      spacing: { after: 80 }, keepNext: true }),
    new Table({ width: { size: COLW, type: WidthType.DXA }, columnWidths: widths, alignment: AlignmentType.CENTER,
      borders: { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE }, rows }),
  ];
  if (b.note) out.push(new Paragraph({ children: wordRuns(b.note, { size: 14 }), spacing: { before: 40, after: 120 } }));
  else out.push(new Paragraph({ children: [], spacing: { after: 80 } }));
  return out;
}

function authorWidths() {
  const n = C.authors.length, w = Math.floor(10282 / n);
  return [10282 - w * (n - 1), ...Array(n - 1).fill(w)];
}

function buildDocx() {
  let h1 = 0, h2 = 0;
  const head = [
    new Paragraph({ children: [new TextRun({ text: smart(C.title), size: 48, font: FONT })], alignment: AlignmentType.CENTER,
      spacing: { after: 240 } }),
    new Table({
      width: { size: 10282, type: WidthType.DXA }, columnWidths: authorWidths(), alignment: AlignmentType.CENTER,
      borders: { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE },
      rows: [new TableRow({ children: C.authors.map((a, i) => new TableCell({
        width: { size: authorWidths()[i], type: WidthType.DXA }, borders: { top: NONE, bottom: NONE, left: NONE, right: NONE },
        children: [new Paragraph({ children: [new TextRun({ text: a.name, size: 22, font: FONT })], alignment: AlignmentType.CENTER }),
          ...a.lines.map((l, j) => new Paragraph({ children: [new TextRun({ text: l, size: 20, font: FONT, italics: /College/.test(l) })],
            alignment: AlignmentType.CENTER }))],
      })) })],
    }),
    new Paragraph({ children: [], spacing: { after: 240 } }),
  ];
  const col = [];
  col.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120 }, children: [
    new TextRun({ text: "Abstract\u2014", bold: true, italics: true, size: 18, font: FONT }), ...wordRuns(C.abstract, { size: 18, bold: true })] }));
  col.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120 }, children: [
    new TextRun({ text: "Index Terms\u2014", bold: true, italics: true, size: 18, font: FONT }),
    new TextRun({ text: C.keywords, bold: true, size: 18, font: FONT })] }));
  for (const b of C.body) {
    if (b.t === "h1") {
      h2 = 0;
      col.push(new Paragraph({ heading: HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER, spacing: { before: 160, after: 80 },
        keepNext: true, children: [new TextRun({ text: ROMAN[h1++] + ". " + b.text, smallCaps: true, size: 20, font: FONT })] }));
    } else if (b.t === "h2") {
      col.push(new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 120, after: 60 }, keepNext: true,
        children: [new TextRun({ text: String.fromCharCode(65 + h2++) + ". " + b.text, italics: true, size: 20, font: FONT })] }));
    } else if (b.t === "p") col.push(body(b.text));
    else if (b.t === "list") for (const it of b.items) col.push(new Paragraph({ children: wordRuns(it), alignment: AlignmentType.JUSTIFIED,
      numbering: { reference: "bul", level: 0 }, spacing: { after: 0 } }));
    else if (b.t === "eq") col.push(new Paragraph({ spacing: { before: 80, after: 80 },
      tabStops: [{ type: TabStopType.CENTER, position: Math.round(COLW / 2) }, { type: TabStopType.RIGHT, position: COLW }],
      children: [new TextRun({ children: [new Tab()], font: FONT }), ...wordRuns("$" + b.tex + "$"),
        new TextRun({ children: [new Tab(), "(" + labels[b.label] + ")"], size: 20, font: FONT })] }));
    else if (b.t === "fig") {
      const im = imageSize(path.join(DIR, b.file));
      const w = 330, h = Math.round(w * im.h / im.w);
      col.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
        children: [new ImageRun({ type: "png", data: im.data, transformation: { width: w, height: h } })] }));
      col.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 160 },
        children: [new TextRun({ text: "Fig. " + labels[b.label] + ". ", size: 16, font: FONT }), ...wordRuns(b.cap, { size: 16 })] }));
    } else if (b.t === "table") col.push(...wordTable(b));
    else if (b.t === "ack") {
      col.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 160, after: 80 }, keepNext: true,
        children: [new TextRun({ text: "Acknowledgment", smallCaps: true, size: 20, font: FONT })] }));
      col.push(body(b.text));
    }
  }
  col.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 160, after: 80 }, keepNext: true,
    children: [new TextRun({ text: "References", smallCaps: true, size: 20, font: FONT })] }));
  refOrder.forEach((k, n) => col.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 20 },
    indent: { left: 360, hanging: 360 }, tabStops: [{ type: TabStopType.LEFT, position: 360 }],
    children: [new TextRun({ text: "[" + (n + 1) + "]", size: 16, font: FONT }), new TextRun({ children: [new Tab()], size: 16 }),
      ...wordRuns(C.refs[k], { size: 16 })] })));

  const doc = new Document({
    creator: C.authors.map(a => a.name).join(", "), title: C.title,
    styles: {
      default: { document: { run: { font: FONT, size: 20 } },
        heading1: { run: { font: FONT, size: 20, bold: false, color: "000000" }, paragraph: { spacing: { before: 160, after: 80 }, keepNext: true } },
        heading2: { run: { font: FONT, size: 20, bold: false, italics: true, color: "000000" }, paragraph: { spacing: { before: 120, after: 60 }, keepNext: true } } },
    },
    numbering: { config: [{ reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022",
      alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 300, hanging: 200 } } } }] }] },
    sections: [
      { properties: { page: PAGE }, children: head },
      { properties: { type: SectionType.CONTINUOUS, page: PAGE, column: { count: 2, space: GAP, equalWidth: true } }, children: col },
    ],
  });
  return Packer.toBuffer(doc).then(buf => fs.writeFileSync(path.join(DIR, "smartfind_ieee.docx"), buf));
}

buildTex();
buildDocx().then(() => console.log("wrote smartfind_ieee.tex and smartfind_ieee.docx;", refOrder.length, "references,",
  nFig, "figures,", nTab, "tables,", nEq, "equations"));
