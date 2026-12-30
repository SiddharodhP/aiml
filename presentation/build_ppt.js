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
    "Explain the everyday problem first, then why keyword search and admin approval are not enough.");
  tx(s, "Introduction", 0.5, 1.05, 6.0, 0.4, { size: 20, bold: true, color: RED });
  s.addText(bullets([
    ["What it is: ", "a lost-and-found system for a college campus that matches lost and found items with AI."],
    ["Where we apply it: ", "RV College of Engineering, where bottles, chargers, earphones and ID cards are lost every day."],
    ["How it works: ", "a finder uploads a photo; an owner describes the item in their own words, and SmartFind finds it."],
    ["What is new: ", "it tells look-alike items apart and checks ownership with a hidden-detail question."],
  ]), { x: 0.5, y: 1.5, w: 6.05, h: 3.9, isTextBox: true, fontFace: F, fontSize: 16, paraSpaceAfter: 8, valign: "top", margin: 0.05 });
  tx(s, "Problem", 6.95, 1.05, 6.0, 0.4, { size: 20, bold: true, color: RED });
  s.addText(bullets([
    ["Different words: ", "the owner says “black Milton bottle”, the finder writes “dark steel flask”. Keyword search misses it."],
    ["Many look-alikes: ", "dozens of black wallets and white chargers; the difference is a sticker or a scratch."],
    ["False claims: ", "anyone can say “that is mine”. Existing systems leave the check to an admin."],
  ]), { x: 6.95, y: 1.5, w: 5.9, h: 3.9, isTextBox: true, fontFace: F, fontSize: 16, paraSpaceAfter: 8, valign: "top", margin: 0.05 });
  box(s, 0.5, 5.55, 12.35, 1.1, { fill: NAVY, line: NAVY, r: 0.06 });
  s.addText([B("Problem statement: "), { text: "match an owner’s words to a finder’s photo, separate look-alike items, and hand the item only to its real owner, on an ordinary laptop." }],
    { x: 0.65, y: 5.55, w: 12.05, h: 1.1, isTextBox: true, fontFace: F, fontSize: 18, color: "FFFFFF", valign: "middle", margin: 0.05 });
}

// 4 objectives --------------------------------------------------------------------------------------
{
  const s = content("Objectives", "What we set out to do, and what we achieved", "Each objective on the left has a measured outcome on the right; the numbers come from the test split of 29 unseen items.");
  tx(s, "Objective", 0.6, 1.4, 4, 0.4, { size: 18, bold: true, color: RED });
  tx(s, "Outcome", 7.35, 1.4, 4, 0.4, { size: 18, bold: true, color: RED });
  const rows = [
    ["Match an owner’s description to finders’ photos by meaning", "Done: SigLIP finds the right item first for 93.1% of descriptions (text only: 75.9%)"],
    ["Tell look-alikes apart and confirm the same object", "Done: photo search R@1 1.000; same object 445 vs at most 33 keypoint matches"],
    ["Use category and campus trees to rank and label", "Done: LambdaRank on 7 clues; category labels 90.7% correct"],
    ["Check ownership before the handover", "Done: 97.8% of owners accepted, only 0.6% of impostors"],
  ];
  rows.forEach(([o, d], i) => {
    const y = 1.85 + i * 1.22;
    box(s, 0.6, y, 5.85, 0.95, { fill: GREY });
    tx(s, o, 0.72, y, 5.6, 0.95, { size: 15, color: INK, valign: "middle" });
    s.addShape(pres.shapes.RIGHT_ARROW, { x: 6.68, y: y + 0.3, w: 0.5, h: 0.36, fill: { color: RED }, line: { color: RED } });
    box(s, 7.35, y, 5.5, 0.95, { fill: NAVY, line: NAVY });
    tx(s, d, 7.47, y, 5.28, 0.95, { size: 15, color: "FFFFFF", bold: true, valign: "middle" });
  });
}

// 5 project execution: architecture -----------------------------------------------------------------
{
  const s = content("Project Execution", "Three kinds of users, one AI engine, running on a laptop",
    "Walk top to bottom: users use the web page, the page calls the API, the engine runs all the models, and data is kept in a local store.");
  const users = [["Finder (browser): photo, place, time", 0.7], ["Owner (browser): description, optional photo", 4.85], ["Claimant (browser): answers the hidden question", 9.0]];
  users.forEach(([t, x]) => { box(s, x, 1.45, 3.65, 0.62, { fill: GREY }); tx(s, t, x, 1.45, 3.65, 0.62, { size: 13, color: INK, align: "center", valign: "middle" }); arrow(s, x + 1.82, 2.07, x + 1.82, 2.4); });
  box(s, 0.7, 2.4, 11.95, 0.6, { fill: "DCE3F0", line: "9FB0D3" });
  tx(s, [B("Streamlit web page (port 8501): "), { text: "two panels, “I lost something” and “I found something”; it only draws the screens" }], 0.85, 2.4, 11.7, 0.6, { size: 14, color: NAVY, valign: "middle", align: "center" });
  arrow(s, 6.67, 3.0, 6.67, 3.3);
  box(s, 0.7, 3.3, 11.95, 0.6, { fill: "DCE3F0", line: "9FB0D3" });
  tx(s, [B("FastAPI server (port 8000): "), { text: "/found  /search  /claim  /image  /taxonomy; the stored answer is never sent" }], 0.85, 3.3, 11.7, 0.6, { size: 14, color: NAVY, valign: "middle", align: "center" });
  arrow(s, 6.67, 3.9, 6.67, 4.2);
  const chips = ["SigLIP\nwords ↔ photos", "DINOv2\nphoto look", "U2-Net + LightGlue\nsame object?", "LightGBM\nranker", "MLP\ncategory", "MiniLM + NLI\nowner check"];
  chips.forEach((c, i) => {
    const x = 0.7 + i * 2.0;
    box(s, x, 4.2, 1.88, 1.05, { fill: i === 2 || i === 5 ? RED : NAVY, line: i === 2 || i === 5 ? RED : NAVY });
    tx(s, c, x, 4.2, 1.88, 1.05, { size: 12.5, color: "FFFFFF", bold: true, align: "center", valign: "middle" });
  });
  tx(s, "SmartFind engine (pipeline.py): loads every model once and keeps it in memory", 0.7, 5.28, 11.95, 0.35, { size: 13, color: INK, align: "center", italic: true });
  arrow(s, 6.67, 5.65, 6.67, 5.9);
  box(s, 0.7, 5.9, 11.95, 0.75, { fill: "FFFFFF", line: LINE });
  tx(s, [B("Storage: "), { text: "found.json, claims.json, embeddings.npz and public / private photos, or PostgreSQL + pgvector from our DBMS project" }], 0.85, 5.9, 11.7, 0.75, { size: 13.5, color: INK, valign: "middle", align: "center" });
}

// 6 project execution: the app ----------------------------------------------------------------------
{
  const s = content("Project Execution", "The SmartFind app: one panel for owners, one for finders",
    "Live demo goes here: search “black wallet with a blue stripe”, then a search with a second photo, then the owner check.");
  s.addImage({ path: SCR("s2_results.jpg"), x: 0.45, y: 1.45, w: 7.3, h: 4.57, altText: "Search results for a blue hiking bag" });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y: 1.45, w: 7.3, h: 4.57, fill: { type: "none" }, line: { color: LINE, width: 1 } });
  s.addText([B("Owner search: "), { text: "a description in plain words returns the closest found items first, with place and time." }],
    { x: 0.45, y: 6.07, w: 7.3, h: 0.7, isTextBox: true, fontFace: F, fontSize: 13, color: NAVY, margin: 0.03, valign: "top" });
  s.addImage({ path: SCR("s4_photo.jpg"), x: 8.05, y: 1.45, w: 2.68, h: 1.68, altText: "Search with a second photo marks the same object" });
  s.addText([B("With a photo: "), { text: "the match is marked “Same object as your photo (684 points match)”." }],
    { x: 10.8, y: 1.45, w: 2.15, h: 1.7, isTextBox: true, fontFace: F, fontSize: 12, color: NAVY, margin: 0.03, valign: "top" });
  s.addImage({ path: SCR("s5_claim.jpg"), x: 8.05, y: 3.35, w: 2.68, h: 1.68, altText: "Owner check dialog" });
  s.addText([B("Owner check: "), { text: "“This is mine” asks the hidden question; 3 tries." }],
    { x: 10.8, y: 3.35, w: 2.15, h: 1.7, isTextBox: true, fontFace: F, fontSize: 12, color: NAVY, margin: 0.03, valign: "top" });
  s.addImage({ path: SCR("s6_found.jpg"), x: 8.05, y: 5.25, w: 2.68, h: 1.42, sizing: { type: "crop", w: 2.68, h: 1.42 }, altText: "Finder panel" });
  s.addText([B("Finder: "), { text: "photo, place, time and an optional hidden detail." }],
    { x: 10.8, y: 5.25, w: 2.15, h: 1.5, isTextBox: true, fontFace: F, fontSize: 12, color: NAVY, margin: 0.03, valign: "top" });
}

// 7 project execution: owner check ------------------------------------------------------------------
{
  const s = content("Project Execution", "Handing over safely: the owner check, tested on 219 answers",
    "The score keeps the better of spelling and meaning, then cuts it for extra guesses. Pass mark 0.75.");
  box(s, 0.45, 1.45, 6.0, 2.85, { fill: "1E1E2E", line: "1E1E2E", r: 0.05 });
  tx(s, "missing  = key words not said (typos allowed)\ncoverage = 1 - missing / key words\nspell    = (0.6*fuzzy + 0.4*MiniLM) * coverage\nmeaning  = NLI entailment(question, answer, stored)\nscore    = max(spell, meaning)\n           * 0.5 ** competing_guesses\n           * 0.8 ** (unrelated_words - 1)\naccept if score >= 0.75", 0.6, 1.55, 5.75, 2.7,
    { size: 12, color: "FFFFFF", extra: { fontFace: "Courier New" } });
  const out = [["Accepted", "Item marked returned", NAVY], ["Rejected", "Wrong detail; tries left shown", NAVY], ["Locked", "3 wrong answers: go to the office", RED], ["Refused", "More than 12 words", RED]];
  out.forEach(([t, d, c], i) => {
    const x = 0.45 + (i % 2) * 3.07, y = 4.5 + Math.floor(i / 2) * 1.12;
    box(s, x, y, 2.93, 0.98, { fill: c, line: c });
    s.addText([{ text: t, options: { bold: true, fontSize: 15, breakLine: true } }, { text: d, options: { fontSize: 11.5 } }],
      { x, y, w: 2.93, h: 0.98, isTextBox: true, fontFace: F, color: "FFFFFF", align: "center", valign: "middle", margin: 0.05 });
  });
  table(s, [
    ["Rule", "How it was tested"],
    ["Same detail, other words passes", "“kitten sticker” accepted for “cat sticker” (NLI)"],
    ["Half answers fail", "“red” rejected for “white and red”"],
    ["Lists of guesses fail", "Each competing guess halves the score"],
    ["The answer stays secret", "The API returns only accepted or not"],
    ["Owners get in", "45 of 46 simulated owners accepted"],
    ["Impostors stay out", "1 of 173 impostor answers accepted"],
  ], 6.75, 1.45, 6.1, [2.65, 3.45], { size: 12.5, rowH: 0.62 });
  tx(s, "Earlier fuzzy-only check: 95.7% of owners but 12.1% of impostors accepted.", 6.75, 5.95, 6.1, 0.6, { size: 13, color: INK, italic: true });
}

// 8 methodology ------------------------------------------------------------------------------------
{
  const s = content("Methodology", null, "Steps 4 to 7 repeat until every part beats its baseline on the validation split.");
  const W = 2.55, H = 0.95;
  const stepBox = (n, t, x, y, fill = NAVY) => { box(s, x, y, W, H, { fill, line: fill, r: 0.05 }); tx(s, `${n}. ${t}`, x, y, W, H, { size: 13.5, color: "FFFFFF", align: "center", valign: "middle" }); };
  const xs = [0.8, 3.95, 7.1, 10.25];
  stepBox(1, "Study the problem and literature", xs[0], 1.4);
  stepBox(2, "Design category and campus trees", xs[1], 1.4);
  stepBox(3, "Build the 99-item photo dataset", xs[2], 1.4);
  stepBox(4, "Text-to-photo search with SigLIP", xs[3], 1.4);
  [0, 1, 2].forEach((i) => arrow(s, xs[i] + W, 1.4 + H / 2, xs[i + 1], 1.4 + H / 2, RED, 2));
  arrow(s, xs[3] + W / 2, 1.4 + H, xs[3] + W / 2, 3.05, RED, 2);
  stepBox(5, "Same-object check: DINOv2 + LightGlue", xs[3], 3.05);
  stepBox(6, "Train the ranker and the classifier", xs[2], 3.05);
  stepBox(7, "Owner check: MiniLM + NLI", xs[1], 3.05);
  [3, 2].forEach((i) => arrow(s, xs[i], 3.05 + H / 2, xs[i - 1] + W, 3.05 + H / 2, RED, 2));
  s.addShape(pres.shapes.DIAMOND, { x: 0.95, y: 2.95, w: 2.25, h: 1.15, fill: { color: RED }, line: { color: RED } });
  tx(s, "Beats the baselines?", 0.95, 2.95, 2.25, 1.15, { size: 13, color: "FFFFFF", bold: true, align: "center", valign: "middle" });
  arrow(s, xs[1], 3.05 + H / 2, 3.2, 3.05 + H / 2, RED, 2);
  // no: loop back up to step 4
  s.addShape(pres.shapes.LINE, { x: 2.07, y: 2.62, w: 0.001, h: 0.33, line: { color: RED, width: 1.5 } });
  s.addShape(pres.shapes.LINE, { x: 2.07, y: 2.62, w: 9.45, h: 0.001, line: { color: RED, width: 1.5, dashType: "dash" } });
  tx(s, "No: fix and repeat", 2.2, 2.38, 2.2, 0.28, { size: 10.5, color: RED, extra: { fill: { color: "FFFFFF" } } });
  arrow(s, 2.07, 4.1, 2.07, 4.75, RED, 2);
  tx(s, "Yes", 2.15, 4.25, 0.6, 0.3, { size: 11, color: RED });
  stepBox(8, "Build the API and the web app", 0.8, 4.75);
  stepBox(9, "Test with our own phone photos", xs[1], 4.75);
  stepBox(10, "Report, paper and live demo", xs[2], 4.75, RED);
  [0, 1].forEach((i) => arrow(s, xs[i] + W, 4.75 + H / 2, xs[i + 1], 4.75 + H / 2, RED, 2));
  box(s, 10.25, 4.75, 2.55, 0.95, { fill: GREY });
  tx(s, "Data split by item: 53 train, 17 validation, 29 test", 10.25, 4.75, 2.55, 0.95, { size: 11.5, color: INK, align: "center", valign: "middle" });
  tx(s, "Every reported number comes from the 29 test items, which no model saw during training; ties are counted against us.", 0.8, 6.0, 12.0, 0.6, { size: 13, color: INK, italic: true, align: "center" });
}

// 9 tools -------------------------------------------------------------------------------------------
{
  const s = content("Tools and Techniques", "What we built with, and the methods behind it", "One card per building block; point to the ones the demo shows.");
  const cards = [
    ["Python + PyTorch", "All code, about 3,100 lines; every model runs on the laptop CPU"],
    ["SigLIP", "Turns a description and a photo into 768-number vectors compared by cosine similarity"],
    ["DINOv2 + GeM", "Describes how a photo looks; finds the same item from an owner’s photo"],
    ["U2-Net · DISK · LightGlue", "Cuts out the object, matches keypoints, MAGSAC keeps rigid matches"],
    ["LightGBM LambdaRank", "Learns to order the 50 closest items with 7 clues"],
    ["Hierarchy-aware MLP", "1536 inputs, 256 hidden, 39 outputs; soft targets from tree distance"],
    ["MiniLM + DeBERTa NLI", "Checks that the claimant’s answer means the stored detail"],
    ["FastAPI + Streamlit", "API server and the web page; JSON store or PostgreSQL + pgvector"],
  ];
  cards.forEach(([t, d], i) => {
    const x = 0.5 + (i % 4) * 3.12, y = 1.5 + Math.floor(i / 4) * 2.62;
    box(s, x, y, 2.95, 2.42, { fill: GREY, r: 0.1 });
    s.addShape(pres.shapes.OVAL, { x: x + 0.18, y: y + 0.2, w: 0.48, h: 0.48, fill: { color: NAVY }, line: { color: NAVY } });
    tx(s, String(i + 1), x + 0.18, y + 0.2, 0.48, 0.48, { size: 14, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
    tx(s, t, x + 0.75, y + 0.13, 2.15, 0.65, { size: 14, bold: true, color: RED, valign: "middle" });
    tx(s, d, x + 0.15, y + 0.88, 2.68, 1.45, { size: 13, color: INK });
  });
}

// 10 tools: ranking + trees -------------------------------------------------------------------------
{
  const s = content("Tools and Techniques", "Hierarchy-aware ranking: one search, seven clues, one score",
    "The category and campus trees turn place and category into distances. LambdaRank learns how much each clue matters.");
  box(s, 0.5, 1.45, 12.35, 1.75, { fill: "FFFFFF", line: "D6B4B4", r: 0.05 });
  tx(s, "Runs for every search, in about 2 s on the laptop", 0.65, 1.5, 6, 0.3, { size: 12, color: RED, bold: true });
  const st = [["Description", "owner’s own words"], ["SigLIP vector", "768 numbers"], ["Shortlist", "50 closest photos"], ["7 clues", "similarity, trees, time, colour"], ["LambdaRank", "one score each"], ["Top 10 check", "same object? (with a photo)"]];
  st.forEach(([t, d], i) => {
    const x = 0.7 + i * 2.03;
    const hi = i === 4;
    box(s, x, 1.88, 1.82, 1.15, { fill: hi ? "E8E2F4" : "FAFAFA", line: hi ? "9C86C9" : LINE });
    s.addText([{ text: t, options: { bold: true, fontSize: 12.5, color: NAVY, breakLine: true } }, { text: d, options: { fontSize: 10.5, color: "555555" } }],
      { x, y: 1.88, w: 1.82, h: 1.15, isTextBox: true, fontFace: F, align: "center", valign: "middle", margin: 0.05 });
    if (i < st.length - 1) arrow(s, x + 1.82, 2.45, x + 2.03, 2.45, NAVY, 1.25);
  });
  table(s, [
    ["Clue", "What it captures"],
    ["text_image_sim", "SigLIP similarity of words and photo"],
    ["tis_gap / tis_rank", "Distance from the best match"],
    ["category_dist", "Steps in the category tree"],
    ["location_dist", "Steps in the RVCE campus tree"],
    ["time_gap_h", "Hours between lost and found"],
    ["colour_match", "Owner’s colour in the photo"],
  ], 0.5, 3.45, 6.0, [2.3, 3.7], { size: 12, rowH: 0.43 });
  table(s, [
    ["Two places or categories", "Tree steps"],
    ["Same floor, same building", "0"],
    ["Other floor, same building", "2"],
    ["Different place on campus", "4"],
    ["Chargers vs power banks", "2"],
    ["Chargers vs water bottles", "4"],
  ], 6.85, 3.45, 6.0, [4.4, 1.6], { size: 12, rowH: 0.43 });
  tx(s, "Campus tree: 31 places, 107 choices. Category tree: 8 groups, 39 categories.", 6.85, 6.15, 6.0, 0.5, { size: 12, color: INK, italic: true });
}

// 11 results: retrieval -----------------------------------------------------------------------------
{
  const s = content("Results", "Finding the right item: 58 descriptions of 29 unseen items",
    "SigLIP beats text-only matching by 17 points overall and on look-alike items. With an owner photo, DINOv2 gets every item first.");
  tx(s, "Recall@1: share of searches with the right item first", 0.5, 1.4, 7.5, 0.35, { size: 13, bold: true, color: NAVY, align: "center" });
  s.addChart(pres.charts.BAR, [
    { name: "All queries", labels: ["Text only (MiniLM)", "Zero-shot CLIP", "Zero-shot SigLIP"], values: [0.759, 0.793, 0.931] },
    { name: "Look-alike items", labels: ["Text only (MiniLM)", "Zero-shot CLIP", "Zero-shot SigLIP"], values: [0.725, 0.75, 0.9] },
  ], { x: 0.5, y: 1.75, w: 7.6, h: 4.9, barDir: "bar", barGrouping: "clustered", chartColors: [RED, NAVY], barGapWidthPct: 60,
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 11, dataLabelColor: INK, dataLabelFontFace: F,
    valAxisMinVal: 0.5, valAxisMaxVal: 1.0, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0", valAxisLabelFontSize: 11, valAxisLabelColor: "555555",
    valAxisLabelFontFace: F, catAxisLabelFontSize: 12, catAxisLabelColor: INK, catAxisLabelFontFace: F, catAxisOrientation: "maxMin",
    valGridLine: { color: "E3E3E3", size: 0.75 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 12, legendFontFace: F, legendColor: INK });
  const stats = [["0.759 → 0.931", "first-place matches, text only vs SigLIP"], ["1.000", "photo search Recall@1 with DINOv2 (SigLIP alone: 0.947)"], ["445 vs 33", "median keypoint matches for the same object vs the most for different objects"]];
  stats.forEach(([v, l], i) => {
    const y = 1.5 + i * 1.75;
    box(s, 8.55, y, 4.3, 1.55, { fill: GREY, r: 0.08 });
    s.addText([{ text: v, options: { fontSize: 26, bold: true, color: RED, breakLine: true } }, { text: l, options: { fontSize: 12, color: INK } }],
      { x: 8.6, y, w: 4.2, h: 1.55, isTextBox: true, fontFace: F, align: "center", valign: "middle", margin: 0.05 });
  });
}

// 12 results: owner check ---------------------------------------------------------------------------
{
  const s = content("Results", "Owner check: real owners in, impostors out (219 simulated answers)",
    "0.75 keeps 97.8% of owners and lets in 1 of 173 impostors. A higher threshold stops every impostor but turns away more owners.");
  const th = ["0.50", "0.60", "0.70", "0.75", "0.80", "0.85", "0.90"];  // measured points (report Table 6.x)
  s.addChart(pres.charts.LINE, [
    { name: "Owners accepted (TAR)", labels: th, values: [1.0, 0.978, 0.978, 0.978, 0.957, 0.913, 0.891] },
    { name: "Impostors accepted (FAR)", labels: th, values: [0.023, 0.017, 0.012, 0.006, 0.006, 0, 0] },
  ], { x: 0.5, y: 1.45, w: 7.4, h: 5.2, chartColors: [NAVY, RED], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 7,
    showTitle: true, title: "Acceptance rate against the pass mark", titleFontSize: 13, titleColor: NAVY, titleFontFace: F,
    valAxisMinVal: 0, valAxisMaxVal: 1.0, valAxisMajorUnit: 0.2, valAxisLabelFormatCode: "0.0", valAxisLabelFontSize: 11, valAxisLabelColor: "555555", valAxisLabelFontFace: F,
    catAxisLabelFontSize: 11, catAxisLabelColor: "555555", catAxisLabelFontFace: F, catAxisTitle: "pass mark (0.75 used)", showCatAxisTitle: true, catAxisTitleFontSize: 11, catAxisTitleColor: INK,
    valGridLine: { color: "E3E3E3", size: 0.75 }, catGridLine: { style: "none" }, showLegend: true, legendPos: "b", legendFontSize: 12, legendFontFace: F, legendColor: INK });
  table(s, [
    ["Check", "Owners in", "Impostors in"],
    ["Fuzzy + MiniLM only (earlier)", "95.7%", "12.1%"],
    [{ text: "SmartFind (pass mark 0.75)", options: { bold: true } }, { text: "97.8%", options: { bold: true, color: RED } }, { text: "0.6%", options: { bold: true, color: RED } }],
  ], 8.2, 1.6, 4.65, [2.45, 1.05, 1.15], { size: 12.5, rowH: 0.6 });
  box(s, 8.2, 3.75, 4.65, 2.85, { fill: GREY });
  s.addText(bullets([
    ["Half answers: ", "every key word must be said."],
    ["Lists of guesses: ", "each extra guess halves the score."],
    ["Other words: ", "the NLI model accepts the same detail said differently."],
  ], { color: INK }), { x: 8.3, y: 3.85, w: 4.45, h: 2.65, isTextBox: true, fontFace: F, fontSize: 13.5, paraSpaceAfter: 8, valign: "top", margin: 0.05 });
}

// 13 results: classifier + speed --------------------------------------------------------------------
{
  const s = content("Results", "Category labels and speed on a laptop CPU",
    "Both neural networks beat the classic baselines. The flat network is 2 photos better on this small set; the tree-aware one is built for the full campus data.");
  table(s, [
    ["Classifier (86 test photos)", "Accuracy", "Top-level", "hF1"],
    ["Decision tree", "0.337", "0.547", "0.442"],
    ["Naive Bayes", "0.651", "0.767", "0.709"],
    ["Zero-shot SigLIP", "0.872", "0.907", "0.890"],
    ["Flat MLP", "0.930", "0.930", "0.930"],
    [{ text: "Hierarchy-aware MLP (used)", options: { bold: true } }, { text: "0.907", options: { bold: true, color: RED } }, { text: "0.919", options: { bold: true, color: RED } }, { text: "0.913", options: { bold: true, color: RED } }],
  ], 0.5, 1.5, 7.6, [3.4, 1.4, 1.4, 1.4], { size: 13, rowH: 0.55 });
  s.addText(bullets([
    "Input: SigLIP + DINOv2 vectors (1536 numbers); 256 hidden units; 39 categories.",
    "Below 0.35 confidence it falls back to zero-shot SigLIP.",
  ], { color: INK }), { x: 0.5, y: 5.0, w: 7.6, h: 1.4, isTextBox: true, fontFace: F, fontSize: 13.5, paraSpaceAfter: 6, valign: "top", margin: 0.05 });
  const stats = [["≈ 2 s", "text search"], ["≈ 7 s", "search with a photo, top 10 checked"], ["< 5.2 GB", "peak RAM at 150 items and 600 photos"]];
  stats.forEach(([v, l], i) => {
    const y = 1.5 + i * 1.72;
    box(s, 8.55, y, 4.3, 1.52, { fill: GREY, r: 0.08 });
    s.addText([{ text: v, options: { fontSize: 28, bold: true, color: RED, breakLine: true } }, { text: l, options: { fontSize: 12.5, color: INK } }],
      { x: 8.6, y, w: 4.2, h: 1.52, isTextBox: true, fontFace: F, align: "center", valign: "middle", margin: 0.05 });
  });
}

// 14 results: comparison ----------------------------------------------------------------------------
{
  const s = content("Results", "What is new, beside the closest work we found",
    "Close with what is new and the honest limits; then switch to the live demo or questions.");
  table(s, [
    ["Closest work", "What it does", "How ours differs"],
    ["CampusTrace, 2024", "PHP website; users post items, an admin approves every claim", "Matches by meaning and checks the owner automatically"],
    ["Dhanawardhana et al., 2025", "SBERT text + Siamese image similarity on bag reports", "Uses campus and category trees; confirms the same object"],
    ["LostNet, 2024", "Deep network pairs lost and found photos", "Also matches words to photos and verifies the owner"],
    ["UnsratFound, 2026", "Laravel site with keyword search and admin checks", "Ranked by a learned model; tested with R@1, MRR, nDCG"],
  ], 0.5, 1.5, 12.35, [2.85, 4.75, 4.75], { size: 12.5, rowH: 0.55 });
  box(s, 0.5, 4.5, 12.35, 1.05, { fill: NAVY, line: NAVY, r: 0.05 });
  s.addText([B("To our knowledge, the first campus lost-and-found to combine: "), { text: "vision-language search, a geometric same-object check, tree-aware ranking and an NLI-based owner check, on a laptop CPU." }],
    { x: 0.65, y: 4.5, w: 12.05, h: 1.05, isTextBox: true, fontFace: F, fontSize: 15, color: "FFFFFF", valign: "middle", margin: 0.05 });
  box(s, 0.5, 5.75, 12.35, 0.9, { fill: GREY });
  s.addText([B("Limits: "), { text: "99 items from stock photos, simulated places, times and owner answers; shiny and clear objects give few keypoints. Next: a real campus dataset." }],
    { x: 0.65, y: 5.75, w: 12.05, h: 0.9, isTextBox: true, fontFace: F, fontSize: 13.5, color: INK, valign: "middle", margin: 0.05 });
}

// 15 thank you --------------------------------------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "RVCE_TITLE" });
  s.addImage({ path: A("thank_you.jpg"), x: 3.44, y: 1.75, w: 6.44, h: 4.0, altText: "Thank you" });
}

pres.writeFile({ fileName: path.join(HERE, "SmartFind_EL_Phase3.pptx") }).then((f) => console.log("saved", f));
