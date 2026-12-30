"""Builds SmartFind_Report.docx and .pdf by filling the department's Word template through Word (COM).

Run with a Python that has pywin32 (Windows + Microsoft Word needed):
    python report/build_report.py
Inputs: report_content.py, figures/*.png, screens/*.jpg, and the two templates (paths below).
"""
import os, re, shutil, sys, importlib.util
import win32com.client as win32

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.environ.get("REPORT_TEMPLATE", r"C:\Users\siddh\Downloads\Report Format New.docx")
CH_TEMPLATE = os.environ.get("CHAPTER_TEMPLATE", r"C:\Users\siddh\Downloads\Chapters Template.doc")
OUT_DOCX = os.path.join(HERE, "SmartFind_Report.docx")
OUT_PDF = os.path.join(HERE, "SmartFind_Report.pdf")

spec = importlib.util.spec_from_file_location("rc", os.path.join(HERE, "report_content.py"))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)

FONT = "Times New Roman"
J_LEFT, J_CENTER, J_RIGHT, J_JUST = 0, 1, 2, 3
GRAY_HEAD = 0xE6E6E6          # Word colours are BGR ints; grey is the same either way
GRAY_CODE = 0xF4F4F4
AUTO = -16777216

# ------------------------------------------------------------------ numbering pre-pass
labels, cite_order = {}, []


def _scan_cites(text):
    for grp in re.findall(r"\[@([^\]]+)\]", str(text)):
        for k in grp.split(","):
            k = k.strip()
            if k not in cite_order:
                cite_order.append(k)


for ci, (title, blocks) in enumerate(C.CHAPTERS, 1):
    n = dict(fig=0, tab=0, eq=0, lst=0)
    for b in blocks:
        kind = b[0]
        if kind == "fig":
            n["fig"] += 1; labels[b[3]] = f"{ci}.{n['fig']}"
        elif kind == "tab":
            n["tab"] += 1; labels[b[2]] = f"{ci}.{n['tab']}"
        elif kind == "eq":
            n["eq"] += 1; labels[b[2]] = f"({ci}.{n['eq']})"
        elif kind == "code":
            n["lst"] += 1; labels[b[2]] = f"{ci}.{n['lst']}"
    for b in blocks:
        if b[0] in ("p", "fig"):
            _scan_cites(b[1] if b[0] == "p" else b[2])
        elif b[0] in ("bul", "num"):
            for it in b[1]: _scan_cites(it)
        elif b[0] == "tab":
            _scan_cites(b[1]); [_scan_cites(c) for r in b[4] for c in r]
labels[C.APPENDIX1_TABLE[1]] = "A.1"
missing = [k for k in cite_order if k not in C.REFS]
assert not missing, f"unknown citation keys: {missing}"
uncited = [k for k in C.REFS if k not in cite_order]
cite_order += uncited          # listed at the end if never cited
if uncited:
    print("warning: never cited:", uncited)
cite_num = {k: i + 1 for i, k in enumerate(cite_order)}


def resolve(text):
    text = re.sub(r"\[@([^\]]+)\]", lambda m: ", ".join(f"[{cite_num[k.strip()]}]" for k in m.group(1).split(",")), str(text))
    def lab(m):
        assert m.group(1) in labels, m.group(1)
        return labels[m.group(1)]
    return re.sub(r"\[#([^\]]+)\]", lab, text)


def segments(text, math=True):
    """'**b** *i* x_i e^(2)' -> [(text, bold, italic, sub, sup)]"""
    out = []
    for piece in re.split(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*)", text):
        if not piece:
            continue
        b = i = False
        if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
            piece, b = piece[2:-2], True
        elif piece.startswith("*") and piece.endswith("*") and len(piece) > 2:
            piece, i = piece[1:-1], True
        if not math:
            out.append((piece, b, i, False, False)); continue
        pos = 0
        for m in re.finditer(r"_(\([^)]*\)|[A-Za-z0-9]+)|\^(\([^)]*\)|[A-Za-z0-9−]+)", piece):
            if m.start() > pos:
                out.append((piece[pos:m.start()], b, i, False, False))
            g = m.group(1) if m.group(1) is not None else m.group(2)
            if g.startswith("(") and g.endswith(")"):
                g = g[1:-1]
            out.append((g, b, i, m.group(1) is not None, m.group(2) is not None))
            pos = m.end()
        if pos < len(piece):
            out.append((piece[pos:], b, i, False, False))
    return out


def roman(n):
    vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    s = ""
    for v, r in vals:
        while n >= v:
            s += r; n -= v
    return s


# ------------------------------------------------------------------ Word helpers
word = win32.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
shutil.copyfile(TEMPLATE, OUT_DOCX)
d = word.Documents.Open(OUT_DOCX)
sel = word.Selection
bm_count = [0]


def new_bm(start, end):
    bm_count[0] += 1
    name = f"bk{bm_count[0]}"
    d.Bookmarks.Add(name, d.Range(start, max(end, start + 1)))
    return name


def fmt(align=J_JUST, size=12, before=0, after=8, line="1.5", left=0, first=0, keep=False, pbb=False, shade=None):
    pf = sel.ParagraphFormat
    pf.Alignment = align
    pf.SpaceBefore = before
    pf.SpaceAfter = after
    if line == "1.5":
        pf.LineSpacingRule = 1
    elif line == "1.15":
        pf.LineSpacingRule = 5; pf.LineSpacing = 13.8
    else:
        pf.LineSpacingRule = 0
    pf.LeftIndent = left
    pf.FirstLineIndent = first
    pf.RightIndent = 0
    pf.KeepWithNext = keep
    pf.KeepTogether = False
    pf.PageBreakBefore = pbb
    pf.WidowControl = True
    pf.Shading.BackgroundPatternColor = shade if shade is not None else AUTO
    pf.Borders.Enable = False
    f = sel.Font
    f.Name = FONT; f.Size = size; f.Bold = False; f.Italic = False
    f.Subscript = False; f.Superscript = False; f.Color = AUTO; f.Underline = 0


def type_segs(segs, size=None):
    f = sel.Font
    for t, b, i, sub, sup in segs:
        f.Bold = b; f.Italic = i; f.Subscript = sub; f.Superscript = sup
        sel.TypeText(t)
    f.Bold = False; f.Italic = False; f.Subscript = False; f.Superscript = False


def para(text, math=True, end=True, **kw):
    fmt(**kw)
    st = sel.Start
    type_segs(segments(resolve(text), math))
    en = sel.Start
    if end:
        sel.TypeParagraph()
    return st, en


def plain(text, bold=False, italic=False, **kw):
    fmt(**kw)
    st = sel.Start
    sel.Font.Bold = bold; sel.Font.Italic = italic
    sel.TypeText(text)
    en = sel.Start
    sel.TypeParagraph()
    return st, en


def make_table(header, rows, widths, size=10.5, borders=True, head_bold=True, shade_head=True):
    """Type rows as tab-separated text and convert; returns the Table."""
    fmt(align=J_LEFT, size=size, after=0, line="single")
    st = sel.Start
    bold_cells = []
    all_rows = ([header] if header else []) + rows
    for ri, r in enumerate(all_rows):
        cells = []
        for cj, c in enumerate(r):
            c = resolve(c)
            if c.startswith("**") and c.endswith("**"):
                c = c[2:-2]; bold_cells.append((ri + 1, cj + 1))
            cells.append(c.replace("\t", " "))
        sel.TypeText("\t".join(cells))
        sel.TypeParagraph()
    rng = d.Range(st, sel.Start - 1)
    t = rng.ConvertToTable(1, len(all_rows), len(all_rows[0]))
    t.AllowAutoFit = False
    t.Borders.Enable = borders
    t.Range.Font.Name = FONT
    t.Range.Font.Size = size
    t.Range.ParagraphFormat.SpaceAfter = 0
    t.Range.ParagraphFormat.SpaceBefore = 0
    t.Range.ParagraphFormat.LineSpacingRule = 0
    t.Range.ParagraphFormat.Alignment = J_LEFT
    t.TopPadding = 1.5; t.BottomPadding = 1.5
    t.Rows.Alignment = 1
    if widths:
        for i, w in enumerate(widths, 1):
            t.Columns(i).Width = w * 72
    if header and head_bold:
        t.Rows(1).Range.Font.Bold = True
        t.Rows(1).HeadingFormat = True
        if shade_head:
            t.Rows(1).Shading.BackgroundPatternColor = GRAY_HEAD
    for r, c in bold_cells:
        t.Cell(r, c).Range.Font.Bold = True
    d.Range(t.Range.End, t.Range.End).Select()
    return t


figs, tabs = [], []      # (number, caption, bookmark)


def figure(path, caption, number, width):
    fmt(align=J_CENTER, before=6, after=2, line="single", keep=True)
    st = sel.Start
    shp = sel.InlineShapes.AddPicture(path, False, True)
    shp.LockAspectRatio = -1
    shp.Width = width * 72
    if shp.Height > 8.3 * 72:
        shp.Height = 8.3 * 72
    sel.TypeParagraph()
    cst, _ = plain(f"Fig. {number}: {caption}", bold=True, align=J_CENTER, size=10, before=2, after=10, line="single")
    figs.append((number, caption, new_bm(st, st + 1)))


def table_block(caption, label, header, rows, widths):
    st, _ = plain(f"Table {labels[label]}: {resolve(caption)}", bold=True, align=J_CENTER, size=10, before=8, after=4, line="single", keep=True)
    tabs.append((labels[label], resolve(caption), new_bm(st, st + 1)))
    make_table(header, rows, widths)
    fmt(after=0, line="single", size=6)       # small gap after the table
    sel.TypeParagraph()


def equation(lin, number):
    fmt(align=J_LEFT, before=4, after=8, line="single")
    st = sel.Start
    sel.TypeText(lin + "#" + number)
    r = d.OMaths.Add(d.Range(st, sel.Start))
    r.OMaths(1).BuildUp()
    sel.EndKey(6)
    sel.TypeParagraph()


def code_block(caption, number, text):
    plain(f"Listing {number}: {caption}", bold=True, align=J_CENTER, size=10, before=8, after=4, line="single", keep=True)
    lines = text.split("\n")
    for k, ln in enumerate(lines):
        fmt(align=J_LEFT, size=8.5, after=0, line="single", left=4, shade=GRAY_CODE, keep=k < len(lines) - 1)
        sel.Font.Name = "Consolas"
        if ln:
            sel.TypeText(ln)
        sel.TypeParagraph()
    fmt(after=4, line="single", size=6)
    sel.TypeParagraph()


def bullets(items, numbered=False):
    for k, it in enumerate(items, 1):
        fmt(align=J_JUST, after=4, left=21.6, first=-21.6)
        sel.ParagraphFormat.TabStops.ClearAll()
        sel.ParagraphFormat.TabStops.Add(21.6)
        sel.TypeText(f"{k}.\t" if numbered else "\u2022\t")
        type_segs(segments(resolve(it)))
        sel.TypeParagraph()
    fmt()


# ------------------------------------------------------------------ 1. front pages (title, certificate, declaration, acknowledgement)
def replace_all(find, repl, rng=None, bold=None):
    """Replace every match inside rng (default: whole document). Positional Find.Execute, since keywords are ignored."""
    base = rng or d.Content
    if base.StoryType != 1:      # header/footer story: one Find with Replace All
        return base.Find.Execute(find, True, False, False, False, False, True, 0, False, repl, 2)
    start, end, n = base.Start, base.End, 0
    while True:
        r = d.Range(start, end)
        f = r.Find
        f.ClearFormatting()
        if not f.Execute(find, True, False, False, False, False, True, 0):
            break
        if r.Start < start or r.End > end:
            break
        r.Text = repl
        if bold is not None:
            r.Font.Bold = bold
        end += len(repl) - len(find)
        start = r.End
        n += 1
    return n


names_usn = ", ".join(f"{n} ({u})" for n, u in C.STUDENTS[:-1]) + f" and {C.STUDENTS[-1][0]} ({C.STUDENTS[-1][1]})"

# title page
p = d.Paragraphs(5).Range
p.MoveEnd(1, -1)
p.Text = C.TITLE
p.Font.Name = FONT; p.Font.Size = 18; p.Font.Bold = True; p.Font.Color = 0x6B2A1F  # dark navy (BGR)
# names: replace the floating name boxes (and the shapes drawn around them) by plain lines
for k in range(d.Shapes.Count, 0, -1):
    sh = d.Shapes(k)
    if sh.Anchor.Start < d.Sections(1).Range.End and (sh.Name.startswith("Textbox") or sh.Name.startswith("Graphic")):
        sh.Delete()
sb = next(i for i in range(1, 30) if d.Paragraphs(i).Range.Text.strip() == "Submitted by")
for k, (nm, usn) in enumerate(C.STUDENTS):
    r = d.Paragraphs(sb + 1 + k).Range
    r.MoveEnd(1, -1)
    r.Text = f"{nm}\t{usn}"
    pr = d.Paragraphs(sb + 1 + k)
    pr.Alignment = J_LEFT; pr.LeftIndent = 0; pr.FirstLineIndent = 0
    pr.TabStops.ClearAll(); pr.TabStops.Add(245, 2); pr.TabStops.Add(268, 0); pr.SpaceAfter = 4
    pr.Range.Font.Name = FONT; pr.Range.Font.Size = 12; pr.Range.Font.Bold = True; pr.Range.Font.Italic = False
    pr.Range.HighlightColorIndex = 0
    r = pr.Range; r.MoveEnd(1, -1); r.InsertBefore("\t")
gi = next(i for i in range(1, 30) if d.Paragraphs(i).Range.Text.startswith("Prof. Mekhala"))
r = d.Paragraphs(gi).Range; r.MoveEnd(1, -1)
r.Text = f"{C.GUIDE[0]}\v{C.GUIDE[1]}\v{C.GUIDE[2]}"
r.Font.Bold = False
d.Range(r.Start, r.Start + len(C.GUIDE[0])).Font.Bold = True

# certificate
replace_all('_____________________', C.TITLE)
replace_all("Student name (USN) and Student name (USN)", names_usn)
replace_all("student/s", "students")
replace_all("Guide Name:", C.GUIDE[0])

# declaration
pt = None
for i in range(40, 70):
    tx = d.Paragraphs(i).Range.Text
    if tx.startswith("We, <Student"):
        pt = i; break
assert pt, "declaration paragraph not found"
dr = d.Paragraphs(pt).Range
replace_all("<Student/s Name (USN) >", names_usn + ",", dr)
dr = d.Paragraphs(pt).Range
dash = re.search(r"-{10,}", dr.Text).group(0)
replace_all(dash, C.TITLE, dr)
replace_all("Fifth  Semester", "Fifth Semester", d.Paragraphs(pt).Range)
for i in range(pt, pt + 25):
    r = d.Paragraphs(i).Range
    for (old, (nm, usn)) in zip(["Yashaswini KC (1RV23CS298)", "Yug Jain (1RV23CS300)", "Zeenat Khan (1RV23CS302)"], C.STUDENTS):
        if r.Text.strip().endswith(old):
            r.MoveEnd(1, -1)
            r2 = d.Range(r.End - len(old), r.End)
            r2.Text = f"{nm} ({usn})"

# acknowledgement
for i in range(60, 100):
    r = d.Paragraphs(i).Range
    if r.Text.startswith("We are indebted to our Faculty"):
        r.MoveEnd(1, -1)
        r.Text = (f"We are indebted to our lab faculty and guide, {C.GUIDE[0]}, {C.GUIDE[1]}, Department of Computer Science and "
                  "Engineering, RV College of Engineering, for the wholehearted support, suggestions and invaluable advice "
                  "given throughout our project work and in the preparation of this report.")
        r.Font.Bold = False; r.Font.Italic = False
        replace_all(C.GUIDE[0], C.GUIDE[0], d.Paragraphs(i).Range, bold=True)
        replace_all("RV College of Engineering", "RV College of Engineering", d.Paragraphs(i).Range, bold=True)
        break
for i in range(60, 100):
    r = d.Paragraphs(i).Range
    if r.Text.startswith("We also express our gratitude to our theory Faculty(Lab)"):
        nxt = d.Paragraphs(i + 1).Range
        d.Range(r.Start, nxt.End if not nxt.Text.strip() else r.End).Delete()
        break
replace_all("We deeply grateful", "We are deeply grateful")

# drop the blank watermark page between the acknowledgement and the abstract (it sits at the end of section 3)
s3 = d.Sections(3).Range
for k in range(d.Shapes.Count, 0, -1):
    sh = d.Shapes(k)
    a = sh.Anchor.Start
    if s3.Start <= a < s3.End and sh.Type == 13 and d.Range(a, a).Information(3) > d.Range(s3.Start, s3.Start).Information(3) + 1:
        sh.Delete()
s3 = d.Sections(3).Range
txt = d.Range(s3.Start, s3.End - 1).Text
pb = txt.rfind("\x0c")
if pb > 0:
    d.Range(s3.Start + pb, s3.End - 1).Delete()

# ------------------------------------------------------------------ 2. body section (section 6): page setup, header, footer
ct = word.Documents.Open(CH_TEMPLATE, ReadOnly=True)
s6 = d.Sections(d.Sections.Count)
ps = s6.PageSetup
ps.TopMargin = 72; ps.BottomMargin = 80; ps.LeftMargin = 72; ps.RightMargin = 72
ps.HeaderDistance = 30; ps.FooterDistance = 26
for hf in (s6.Headers(1), s6.Footers(1)):
    hf.LinkToPrevious = False
    while hf.Range.ShapeRange.Count:
        hf.Range.ShapeRange.Item(1).Delete()
s6.Headers(1).Range.FormattedText = ct.Sections(1).Headers(1).Range.FormattedText
s6.Footers(1).Range.FormattedText = ct.Sections(1).Footers(1).Range.FormattedText
ct.Close(False)
hr = s6.Headers(1).Range
replace_all("Title of the Project", C.SHORT_TITLE, hr)
for prg in s6.Footers(1).Range.Paragraphs:
    prg.TabStops.ClearAll()
    prg.TabStops.Add(468, 2)
pn = s6.Footers(1).PageNumbers
pn.NumberStyle = 0; pn.RestartNumberingAtSection = True; pn.StartingNumber = 1

# ------------------------------------------------------------------ 3. body
toc = []      # (kind, text, bookmark or None)
sel.EndKey(6)
for ci, (title, blocks) in enumerate(C.CHAPTERS, 1):
    # divider page, as in the chapter template
    fmt(size=18, line="single", after=0, pbb=(ci > 1))
    st = sel.Start
    for _ in range(12):
        sel.TypeParagraph()
        fmt(size=18, line="single", after=0)
    plain(f"CHAPTER-{ci}", bold=True, italic=True, align=J_RIGHT, size=18, after=10, line="single")
    plain(title.upper(), bold=True, italic=True, align=J_RIGHT, size=18, after=10, line="single")
    toc.append(("chap_label", f"Chapter {ci}", None))
    toc.append(("chap", title, new_bm(st, st + 1)))
    # chapter page
    plain(f"CHAPTER {ci}", align=J_LEFT, size=18, after=0, line="single", pbb=True)
    plain(title, bold=True, align=J_CENTER, size=18, after=14, line="single")
    h2 = h3 = 0
    for b in blocks:
        kind = b[0]
        if kind == "h2":
            h2 += 1; h3 = 0
            st, _ = plain(f"{ci}.{h2} {b[1]}", bold=True, align=J_LEFT, size=16, before=12, after=6, line="single", keep=True)
            toc.append(("h2", f"{ci}.{h2} {b[1]}", new_bm(st, st + 1)))
        elif kind == "h3":
            h3 += 1
            st, _ = plain(f"{ci}.{h2}.{h3} {b[1]}", bold=True, align=J_LEFT, size=14, before=10, after=4, line="single", keep=True)
            if ci == 4:
                toc.append(("h3", f"{ci}.{h2}.{h3} {b[1]}", new_bm(st, st + 1)))
        elif kind == "p":
            para(b[1])
        elif kind in ("bul", "num"):
            bullets(b[1], numbered=(kind == "num"))
        elif kind == "fig":
            figure(os.path.join(HERE, "figures", b[1]), resolve(b[2]), labels[b[3]], b[4])
        elif kind == "tab":
            table_block(b[1], b[2], b[3], b[4], b[5] if len(b) > 5 else None)
        elif kind == "eq":
            equation(b[1], labels[b[2]])
        elif kind == "code":
            code_block(b[1], labels[b[2]], b[3])
        else:
            raise ValueError(kind)

# references
st, _ = plain("References", bold=True, align=J_CENTER, size=16, after=12, line="single", pbb=True)
toc.append(("top", "References", new_bm(st, st + 1)))
for k in cite_order:
    fmt(align=J_JUST, size=12, after=6, line="single", left=30, first=-30)
    sel.ParagraphFormat.TabStops.ClearAll(); sel.ParagraphFormat.TabStops.Add(30)
    sel.TypeText(f"[{cite_num[k]}]\t")
    type_segs(segments(C.REFS[k], math=False))
    sel.TypeParagraph()

# appendix 1
st, _ = plain("Appendix 1: Screenshots", bold=True, align=J_CENTER, size=16, after=12, line="single", pbb=True)
bm_app1 = new_bm(st, st + 1)
toc.append(("top", "Appendices", bm_app1))
toc.append(("app", "Appendix 1: Screenshots", bm_app1))
for b in C.APPENDIX1:
    para(b[1])
for k, (fn, cap) in enumerate(C.SCREENSHOTS, 1):
    figure(os.path.join(HERE, "screens", fn), cap, f"A.{k}", 5.9)
para("Table A.1 lists the look-alike groups of the demonstration set used in Chapter 6.")
tc, tl, th, tr_, tw = C.APPENDIX1_TABLE
table_block(tc, tl, th, tr_, tw)

# appendix 2
st, _ = plain("Appendix 2: Publication Details", bold=True, align=J_CENTER, size=16, after=12, line="single", pbb=True)
toc.append(("app", "Appendix 2: Publication details", new_bm(st, st + 1)))
for b in C.APPENDIX2:
    para(b[1])

# ------------------------------------------------------------------ 4. front lists (sections 4 and 5)
s4 = d.Sections(4).Range
d.Range(s4.Start, s4.End - 1).Delete()
s5 = d.Sections(5).Range
d.Range(s5.Start, s5.End - 1).Delete()
for si in (4, 5):
    ps = d.Sections(si).PageSetup
    ps.TopMargin = 60

d.Range(d.Sections(4).Range.Start, d.Sections(4).Range.Start).Select()
st, _ = plain("Abstract", bold=True, align=J_CENTER, size=16, after=14, line="single")
bm_abs = new_bm(st, st + 1)
for ptxt in C.ABSTRACT:
    para(ptxt, math=False, line="1.15", after=10)
st, _ = plain("Acronyms", bold=True, align=J_CENTER, size=16, after=12, line="single", pbb=True)
make_table(["Acronym", "Expansion"], [list(a) for a in C.ACRONYMS], [1.4, 4.6], size=11)
fmt(after=0, line="single", size=6); sel.TypeParagraph()

plain("Table of Contents", bold=True, align=J_CENTER, size=16, after=12, line="single", pbb=True)
front = [("top", "Abstract", bm_abs), ("top", "List of Tables", "LOT"), ("top", "List of Figures", "LOF")]
rows = front + toc
toc_t = make_table(["", "Page No."], [[r[1], ""] for r in rows], [5.7, 0.8], size=12, borders=False, shade_head=False)
toc_t.Rows(1).Cells(2).Range.ParagraphFormat.Alignment = J_RIGHT
for ri, (kind, text, bm) in enumerate(rows, 2):
    row = toc_t.Rows(ri)
    c1 = row.Cells(1).Range
    c1.ParagraphFormat.LeftIndent = {"h2": 18, "h3": 36}.get(kind, 0)
    c1.Font.Bold = kind in ("chap_label", "chap", "top", "app")
    row.Cells(2).Range.ParagraphFormat.Alignment = J_RIGHT
    row.Cells(2).Range.Font.Bold = kind in ("chap", "top", "app")
    if kind == "chap_label":
        c1.ParagraphFormat.SpaceBefore = 8
toc_t.TopPadding = 2; toc_t.BottomPadding = 2
fmt(after=0, line="single", size=6); sel.TypeParagraph()

st, _ = plain("List of Tables", bold=True, align=J_CENTER, size=16, after=12, line="single", pbb=True)
bm_lot = new_bm(st, st + 1)
lot_t = make_table(["TABLE NO.", "TITLE", "PAGE NO."], [[n, c, ""] for n, c, _ in tabs], [0.95, 4.7, 0.85], size=11)
for ri in range(1, len(tabs) + 2):
    lot_t.Cell(ri, 1).Range.ParagraphFormat.Alignment = J_CENTER
    lot_t.Cell(ri, 3).Range.ParagraphFormat.Alignment = J_CENTER

d.Range(d.Sections(5).Range.Start, d.Sections(5).Range.Start).Select()
st, _ = plain("List of Figures", bold=True, align=J_CENTER, size=16, after=12, line="single")
bm_lof = new_bm(st, st + 1)
lof_t = make_table(["FIGURE NO.", "TITLE", "PAGE NO."], [[n, c, ""] for n, c, _ in figs], [0.95, 4.7, 0.85], size=11)
for ri in range(1, len(figs) + 2):
    lof_t.Cell(ri, 1).Range.ParagraphFormat.Alignment = J_CENTER
    lof_t.Cell(ri, 3).Range.ParagraphFormat.Alignment = J_CENTER

# ------------------------------------------------------------------ 5. roman page numbers from the certificate
d.Sections(5).Footers(1).LinkToPrevious = True     # its own footer strip lived in the deleted body; reuse section 4's
for si in (2, 3, 4, 5):
    s = d.Sections(si)
    if si in (2, 3):
        f = s.Footers(1)
        f.LinkToPrevious = False
        fr = f.Range
        fr.Collapse(1)
        d.Fields.Add(fr, 33)
        pr = f.Range.Paragraphs(1)
        pr.Alignment = J_CENTER
        pr.Range.Font.Name = FONT; pr.Range.Font.Size = 11
    pn = s.Footers(1).PageNumbers
    pn.NumberStyle = 2
    pn.RestartNumberingAtSection = (si == 2)
    pn.StartingNumber = 1

# ------------------------------------------------------------------ 6. page numbers into the lists
d.Repaginate()


def page_of(bm, roman_ok=True):
    r = d.Bookmarks(bm).Range
    n = r.Information(1)
    sec = r.Sections(1).Index
    return roman(n) if sec < d.Sections.Count else str(n)


numbers = {"LOT": page_of(bm_lot), "LOF": page_of(bm_lof)}
toc_vals = [numbers.get(bm) if bm in numbers else (page_of(bm) if bm else "") for _, _, bm in rows]
lot_vals = [page_of(bm) for _, _, bm in tabs]
lof_vals = [page_of(bm) for _, _, bm in figs]
for ri, v in enumerate(toc_vals, 2):
    toc_t.Cell(ri, 2).Range.Text = v
for ri, v in enumerate(lot_vals, 2):
    lot_t.Cell(ri, 3).Range.Text = v
for ri, v in enumerate(lof_vals, 2):
    lof_t.Cell(ri, 3).Range.Text = v
d.Repaginate()
# check the numbers did not move
again = [page_of(bm) for _, _, bm in figs]
if again != lof_vals:
    print("warning: figure pages moved after filling the lists")

d.Fields.Update()
d.SaveAs2(OUT_DOCX, 16)
d.ExportAsFixedFormat(OUT_PDF, 17)
pages = d.ComputeStatistics(2)
d.Close(False)
word.Quit()
print(f"saved {OUT_DOCX} and {OUT_PDF}: {pages} pages, {len(figs)} figures, {len(tabs)} tables, {len(cite_order)} references")
