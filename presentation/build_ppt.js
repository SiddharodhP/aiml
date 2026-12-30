// Builds SmartFind_EL_Phase3.pptx in the RVCE EL Phase-III deck style (logo, red Bookman titles, navy boxes).
// Run: NODE_PATH=<folder with pptxgenjs> node presentation/build_ppt.js
const path = require("path");
const pptxgen = require("pptxgenjs");

const HERE = __dirname;
const A = (f) => path.join(HERE, "assets", f);
const SCR = (f) => path.join(HERE, "..", "report", "screens", f);
const F = "Bookman Old Style";
const RED = "C00000", NAVY = "002060", INK = "1A1A2E", GREY = "F2F2F2", LINE = "D0D0D0", PURPLE = "422C75";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in, as the reference deck
pres.title = "SmartFind: EL Phase-III";
pres.author = "Siddharodh Punneshetty, Shreyas S V, Srujan Nayak";
pres.theme = { headFontFace: F, bodyFontFace: F };

const frame = [
  { image: { x: 0, y: 0.08, w: 2.42, h: 1.1, path: A("rvce_logo.png"), altText: "RV College of Engineering logo" } },
  { text: { text: "Go, change the world", options: { x: 4.4, y: 6.98, w: 4.5, h: 0.4, align: "center", fontFace: F, fontSize: 14, bold: true, italic: true, color: PURPLE } } },
];
const slideNumber = { x: 12.45, y: 7.0, w: 0.6, h: 0.35, fontFace: F, fontSize: 12, bold: true, color: NAVY, align: "right" };
pres.defineSlideMaster({ title: "RVCE_TITLE", background: { color: "FFFFFF" }, objects: frame, slideNumber });
pres.defineSlideMaster({
  title: "RVCE_CONTENT", background: { color: "FFFFFF" }, slideNumber,
  objects: [
    ...frame,
    { placeholder: { options: { name: "title", type: "title", x: 2.45, y: 0.1, w: 10.2, h: 0.8, fontFace: F, fontSize: 34, bold: true, color: RED, align: "center", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: 2.45, y: 0.88, w: 10.2, h: 0.42, fontFace: F, fontSize: 18, bold: true, color: NAVY, align: "center", valign: "middle", margin: 0 }, text: "" } },
  ],
});

function content(title, sub, notes) {
  const s = pres.addSlide({ masterName: "RVCE_CONTENT" });
  s.addText(title, { placeholder: "title" });
  if (sub) s.addText(sub, { placeholder: "sub" });
  if (notes) s.addNotes(notes);
  return s;
}
function box(s, x, y, w, h, o = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: o.r ?? 0.08, fill: { color: o.fill ?? GREY }, line: { color: o.line ?? LINE, width: o.lw ?? 1 } });
}
function tx(s, text, x, y, w, h, o = {}) {
  s.addText(text, { x, y, w, h, isTextBox: true, fontFace: F, fontSize: o.size ?? 16, color: o.color ?? NAVY, bold: o.bold ?? false,
    italic: o.italic ?? false, align: o.align ?? "left", valign: o.valign ?? "top", margin: o.margin ?? 0.08, paraSpaceAfter: o.psa ?? 0, ...(o.extra || {}) });
}
function arrow(s, x1, y1, x2, y2, color = NAVY, w = 1.5) {
  s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
    flipH: x2 < x1, flipV: y2 < y1, line: { color, width: w, endArrowType: "triangle" } });
}
const B = (t) => ({ text: t, options: { bold: true } });
function bullets(items, o = {}) {   // items: [[boldLead, rest], ...]
  const out = [];
  items.forEach((it, i) => {
    const last = i === items.length - 1;
    if (Array.isArray(it)) {
      out.push({ text: it[0], options: { bold: true, bullet: { indent: 18 }, color: o.color ?? NAVY } });
      out.push({ text: it[1], options: { breakLine: !last, color: o.color ?? NAVY } });
    } else out.push({ text: it, options: { bullet: { indent: 18 }, breakLine: !last, color: o.color ?? NAVY } });
  });
  return out;
}
function table(s, rows, x, y, w, colW, o = {}) {
  const head = rows[0].map((c) => ({ text: c, options: { bold: true, color: "FFFFFF", fill: { color: NAVY } } }));
  const body = rows.slice(1).map((r, i) => r.map((c, j) => {
    const cell = typeof c === "object" ? c : { text: String(c), options: {} };
    return { text: cell.text, options: { bold: j === 0 || cell.options.bold, color: cell.options.color ?? INK, fill: { color: cell.options.fill ?? (i % 2 ? "EEF1F8" : "FFFFFF") } } };
  }));
  s.addTable([head, ...body], { x, y, w, colW, fontFace: F, fontSize: o.size ?? 12, valign: "middle", border: { type: "none" },
    rowH: o.rowH ?? 0.36, margin: [0.03, 0.08, 0.03, 0.08] });
}

// 1 title -------------------------------------------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "RVCE_TITLE" });
  s.addImage({ path: A("campus_rounded.png"), x: 0.48, y: 1.15, w: 12.5, h: 4.31, altText: "RV College of Engineering main gate" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.65, y: 4.55, w: 12.15, h: 1.25, rectRadius: 0.12, fill: { color: NAVY }, line: { color: "2E4A86", width: 1 } });
  s.addText("SmartFind: Hierarchy-Aware Multimodal Lost-and-Found System for a College Campus", { x: 0.8, y: 4.58, w: 11.85, h: 1.2, isTextBox: true,
    fontFace: F, fontSize: 28, bold: true, color: "FF0000", align: "center", valign: "middle", margin: 0.05 });
  s.addText([
    { text: "Course: AI and Machine Learning (IS353IA)", options: { bold: true, breakLine: true } },
    { text: "1RV24CS272 - Siddharodh Punneshetty", options: { breakLine: true } },
    { text: "1RV24CS268 - Shreyas S V", options: { breakLine: true } },
    { text: "1RV24CS289 - Srujan Nayak" },
  ], { x: 0.75, y: 5.9, w: 7.2, h: 1.45, isTextBox: true, fontFace: "Arial", fontSize: 16, color: "000000", valign: "top", margin: 0 });
  s.addText([
    { text: "Guide:", options: { bold: true, breakLine: true } },
    { text: "Dr. Suma B", options: { breakLine: true } },
    { text: "Associate Professor, RVCE" },
  ], { x: 8.9, y: 5.9, w: 4.0, h: 1.05, isTextBox: true, fontFace: "Arial", fontSize: 16, color: "000000", align: "right", valign: "top", margin: 0 });
  s.addNotes("Introduce the team and the project: SmartFind helps a campus return lost items using AI that understands both photos and words.");
}

// 2 outline -----------------------------------------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "RVCE_TITLE" });
  s.addText([{ text: "EL Phase-III", options: { breakLine: true } }, { text: "Presentation Outline" }], { x: 2.45, y: 0.05, w: 10.2, h: 1.3, isTextBox: true,
    fontFace: F, fontSize: 36, bold: true, color: RED, align: "center", valign: "middle", margin: 0 });
  const items = ["Introduction and Problem Statement", "Objectives", "Project Execution", "Methodology", "Tools and Techniques", "Results"];
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 22 }, breakLine: i < items.length - 1 } })),
    { x: 2.75, y: 1.75, w: 8.5, h: 4.4, isTextBox: true, fontFace: F, fontSize: 24, color: RED, paraSpaceAfter: 14, valign: "top", margin: 0 });
}

// 3 intro + problem ---------------------------------------------------------------------------------
{
  const s = content("Introduction and Problem Statement", null,
    "Everyday problem: items are lost on campus and found by someone else. Keyword search fails, look-alikes confuse, anyone can claim.");
  const cols = [
    ["Introduction", ["AI lost-and-found for RVCE", "Finder uploads a photo", "Owner describes it in words"]],
    ["Problem", ["Different words for one item", "Many look-alike items", "Anyone can claim “it is mine”"]],
  ];
  cols.forEach(([h, items], c) => {
    const x = 0.6 + c * 6.25;
    tx(s, h, x, 1.4, 5.9, 0.5, { size: 22, bold: true, color: RED });
    s.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 22 }, breakLine: i < items.length - 1 } })),
      { x, y: 2.0, w: 5.9, h: 2.6, isTextBox: true, fontFace: F, fontSize: 20, color: NAVY, paraSpaceAfter: 14, valign: "top", margin: 0.05 });
  });
  box(s, 0.6, 5.1, 12.15, 1.2, { fill: NAVY, line: NAVY, r: 0.06 });
  tx(s, "Match words to photos, separate look-alikes, verify the owner", 0.75, 5.1, 11.85, 1.2,
    { size: 22, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
}

// 4 objectives --------------------------------------------------------------------------------------
{
  const s = content("Objectives", null, "Each objective with its measured outcome on 29 unseen test items.");
  const rows = [
    ["Search by meaning", "93.1% right item first"],
    ["Confirm the same object", "100% with an owner photo"],
    ["Rank with campus trees", "90.7% category labels"],
    ["Verify the owner", "0.6% impostors accepted"],
  ];
  rows.forEach(([o, d], i) => {
    const y = 1.5 + i * 1.27;
    box(s, 1.2, y, 4.9, 0.95, { fill: GREY });
    tx(s, o, 1.3, y, 4.7, 0.95, { size: 20, color: INK, valign: "middle", align: "center" });
    s.addShape(pres.shapes.RIGHT_ARROW, { x: 6.38, y: y + 0.27, w: 0.6, h: 0.42, fill: { color: RED }, line: { color: RED } });
    box(s, 7.25, y, 4.9, 0.95, { fill: NAVY, line: NAVY });
    tx(s, d, 7.35, y, 4.7, 0.95, { size: 20, color: "FFFFFF", bold: true, valign: "middle", align: "center" });
  });
}

// 5 project execution: architecture -----------------------------------------------------------------
{
  const s = content("Project Execution", "System architecture",
    "Users use the web page; it calls the API; the engine runs all the models on the laptop CPU; data goes to a local store.");
  const layer = (t, y, fill = "DCE3F0") => { box(s, 1.2, y, 10.95, 0.72, { fill, line: "9FB0D3" }); tx(s, t, 1.2, y, 10.95, 0.72, { size: 18, bold: true, color: NAVY, align: "center", valign: "middle" }); };
  layer("Finder  ·  Owner  ·  Claimant", 1.5, GREY);
  arrow(s, 6.67, 2.22, 6.67, 2.5);
  layer("Streamlit web page", 2.5);
  arrow(s, 6.67, 3.22, 6.67, 3.5);
  layer("FastAPI server", 3.5);
  arrow(s, 6.67, 4.22, 6.67, 4.5);
  const chips = ["SigLIP", "DINOv2", "LightGlue", "LightGBM", "MLP", "NLI"];
  chips.forEach((c, i) => {
    const x = 1.2 + i * 1.85;
    const hot = i === 2 || i === 5;
    box(s, x, 4.5, 1.7, 0.85, { fill: hot ? RED : NAVY, line: hot ? RED : NAVY });
    tx(s, c, x, 4.5, 1.7, 0.85, { size: 16, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
  });
  arrow(s, 6.67, 5.35, 6.67, 5.65);
  layer("JSON store / PostgreSQL + pgvector", 5.65, "FFFFFF");
}

// 6 project execution: the app ----------------------------------------------------------------------
{
  const s = content("Project Execution", "The SmartFind app",
    "Live demo here: text search, search with a photo, then the owner check.");
  s.addImage({ path: SCR("s2_results.jpg"), x: 0.6, y: 1.5, w: 7.6, h: 4.76, altText: "Search results for a blue hiking bag" });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 1.5, w: 7.6, h: 4.76, fill: { type: "none" }, line: { color: LINE, width: 1 } });
  tx(s, "Search in your own words", 0.6, 6.3, 7.6, 0.4, { size: 15, bold: true, align: "center" });
  s.addImage({ path: SCR("s4_photo.jpg"), x: 8.75, y: 1.5, w: 3.95, h: 2.47, altText: "Search with a second photo marks the same object" });
  tx(s, "Same object, 684 points", 8.75, 3.98, 3.95, 0.4, { size: 15, bold: true, align: "center" });
  s.addImage({ path: SCR("s5_claim.jpg"), x: 8.75, y: 4.45, w: 3.95, h: 1.81, sizing: { type: "crop", w: 3.95, h: 1.81 }, altText: "Owner check dialog" });
  tx(s, "Hidden-detail owner check", 8.75, 6.3, 3.95, 0.4, { size: 15, bold: true, align: "center" });
}

// 7 methodology ------------------------------------------------------------------------------------
{
  const s = content("Methodology", "From a lost item to a verified handover",
    "Steps 2 to 5 run for every search; step 6 runs when someone clicks This is mine.");
  const steps = ["Upload photo", "SigLIP + DINOv2 vectors", "Top-50 shortlist", "LambdaRank ranking", "Same-object check", "Owner question", "Handover"];
  const W = 2.55, H = 1.05, xs = [0.8, 3.95, 7.1, 10.25];
  const pos = [[xs[0], 1.8], [xs[1], 1.8], [xs[2], 1.8], [xs[3], 1.8], [xs[3], 4.1], [xs[2], 4.1], [xs[1], 4.1]];
  steps.forEach((t, i) => {
    const [x, y] = pos[i];
    const fill = i === steps.length - 1 ? RED : NAVY;
    box(s, x, y, W, H, { fill, line: fill, r: 0.06 });
    tx(s, `${i + 1}. ${t}`, x, y, W, H, { size: 17, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
  });
  [0, 1, 2].forEach((i) => arrow(s, xs[i] + W, 1.8 + H / 2, xs[i + 1], 1.8 + H / 2, RED, 2.25));
  arrow(s, xs[3] + W / 2, 1.8 + H, xs[3] + W / 2, 4.1, RED, 2.25);
  [3, 2].forEach((i) => arrow(s, xs[i], 4.1 + H / 2, xs[i - 1] + W, 4.1 + H / 2, RED, 2.25));
}

// 8 tools -------------------------------------------------------------------------------------------
{
  const s = content("Tools and Techniques", null, "One card per building block.");
  const cards = [
    ["SigLIP", "Words ↔ photos"], ["DINOv2", "Photo look"], ["U2-Net + LightGlue", "Same object"], ["LightGBM", "LambdaRank"],
    ["PyTorch MLP", "39 categories"], ["MiniLM + NLI", "Owner check"], ["FastAPI", "API server"], ["Streamlit", "Web page"],
  ];
  cards.forEach(([t, d], i) => {
    const x = 0.6 + (i % 4) * 3.07, y = 1.45 + Math.floor(i / 4) * 2.65;
    box(s, x, y, 2.85, 2.35, { fill: GREY, r: 0.1 });
    s.addShape(pres.shapes.OVAL, { x: x + 1.12, y: y + 0.22, w: 0.6, h: 0.6, fill: { color: NAVY }, line: { color: NAVY } });
    tx(s, String(i + 1), x + 1.12, y + 0.22, 0.6, 0.6, { size: 16, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
    tx(s, t, x + 0.1, y + 0.95, 2.65, 0.6, { size: 18, bold: true, color: RED, align: "center", valign: "middle" });
    tx(s, d, x + 0.1, y + 1.55, 2.65, 0.5, { size: 16, color: INK, align: "center", valign: "middle" });
  });
}

// 9 results: retrieval ------------------------------------------------------------------------------
{
  const s = content("Results", "Finding the right item (Recall@1)",
    "58 owner descriptions of 29 unseen items. SigLIP beats text-only matching by 17 points; DINOv2 gets every photo search right.");
  s.addChart(pres.charts.BAR, [
    { name: "All queries", labels: ["Text only", "CLIP", "SigLIP"], values: [0.759, 0.793, 0.931] },
    { name: "Look-alikes", labels: ["Text only", "CLIP", "SigLIP"], values: [0.725, 0.75, 0.9] },
  ], { x: 0.5, y: 1.45, w: 7.7, h: 5.25, barDir: "col", barGrouping: "clustered", chartColors: [RED, NAVY], barGapWidthPct: 60,
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 13, dataLabelColor: INK, dataLabelFontFace: F,
    valAxisMinVal: 0.5, valAxisMaxVal: 1.0, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0", valAxisLabelFontSize: 12, valAxisLabelColor: "555555",
    valAxisLabelFontFace: F, catAxisLabelFontSize: 15, catAxisLabelColor: INK, catAxisLabelFontFace: F,
    valGridLine: { color: "E3E3E3", size: 0.75 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 14, legendFontFace: F, legendColor: INK });
  const stats = [["0.931", "text → photo"], ["1.000", "photo → photo"], ["445 vs 33", "matches: same vs different"]];
  stats.forEach(([v, l], i) => {
    const y = 1.5 + i * 1.75;
    box(s, 8.7, y, 4.1, 1.55, { fill: GREY, r: 0.08 });
    s.addText([{ text: v, options: { fontSize: 32, bold: true, color: RED, breakLine: true } }, { text: l, options: { fontSize: 15, color: INK } }],
      { x: 8.75, y, w: 4.0, h: 1.55, isTextBox: true, fontFace: F, align: "center", valign: "middle", margin: 0.05 });
  });
}

// 10 results: owner check + classifier + speed ------------------------------------------------------
{
  const s = content("Results", "Owner check, categories and speed",
    "Pass mark 0.75: 45 of 46 owners in, 1 of 173 impostors in. The old fuzzy check let in 12.1%.");
  const th = ["0.50", "0.60", "0.70", "0.75", "0.80", "0.85", "0.90"];  // measured points (report Table 6.x)
  s.addChart(pres.charts.LINE, [
    { name: "Owners accepted", labels: th, values: [1.0, 0.978, 0.978, 0.978, 0.957, 0.913, 0.891] },
    { name: "Impostors accepted", labels: th, values: [0.023, 0.017, 0.012, 0.006, 0.006, 0, 0] },
  ], { x: 0.5, y: 1.45, w: 7.7, h: 5.25, chartColors: [NAVY, RED], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 8,
    valAxisMinVal: 0, valAxisMaxVal: 1.0, valAxisMajorUnit: 0.2, valAxisLabelFormatCode: "0.0", valAxisLabelFontSize: 12, valAxisLabelColor: "555555", valAxisLabelFontFace: F,
    catAxisLabelFontSize: 13, catAxisLabelColor: INK, catAxisLabelFontFace: F, catAxisTitle: "pass mark (0.75 used)", showCatAxisTitle: true, catAxisTitleFontSize: 13, catAxisTitleColor: INK,
    valGridLine: { color: "E3E3E3", size: 0.75 }, catGridLine: { style: "none" }, showLegend: true, legendPos: "b", legendFontSize: 14, legendFontFace: F, legendColor: INK });
  const stats = [["97.8%", "owners accepted"], ["0.6%", "impostors accepted"], ["90.7%", "category accuracy"], ["≈ 2 s", "per text search"]];
  stats.forEach(([v, l], i) => {
    const x = 8.7 + (i % 2) * 2.1, y = 1.6 + Math.floor(i / 2) * 2.55;
    box(s, x, y, 1.95, 2.25, { fill: i < 2 ? NAVY : GREY, line: i < 2 ? NAVY : LINE, r: 0.08 });
    s.addText([{ text: v, options: { fontSize: 26, bold: true, color: i < 2 ? "FFFFFF" : RED, breakLine: true } }, { text: l, options: { fontSize: 14, color: i < 2 ? "FFFFFF" : INK } }],
      { x, y, w: 1.95, h: 2.25, isTextBox: true, fontFace: F, align: "center", valign: "middle", margin: 0.08 });
  });
}

// 11 thank you --------------------------------------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "RVCE_TITLE" });
  s.addImage({ path: A("thank_you.jpg"), x: 3.44, y: 1.75, w: 6.44, h: 4.0, altText: "Thank you" });
}

pres.writeFile({ fileName: path.join(HERE, "SmartFind_EL_Phase3.pptx") }).then((f) => console.log("saved", f));
