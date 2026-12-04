"""Make a blinded judging sheet for expert-written queries.

Runs the frozen headline system and the pre-registered alternatives (src/legal_search/judging.py) on the
queries, pools each system's top 10 per query, hides which system found which document (neutral codes,
shuffled rows) and writes:

  <out>/for_lawyer/degerlendirme_formu.xlsx   – grade sheet (Excel; 0/1/2 dropdown)
  <out>/for_lawyer/degerlendirme_formu.docx   – the same sheet as Word tables (alternative to Excel)
  <out>/for_lawyer/belgeler.docx              – full text of every pooled document, by code
  <out>/key/key.json                          – NOT for the lawyer: code → document, system rankings, config
  <out>/README.txt                            – which files to send and which to keep

Usage:
  python scripts/make_judging_sheet.py --queries queries/expert_queries.jsonl
         [--corpus data/synthetic/v2/corpus.jsonl] [--out data/judging/<name>] [--seed 0]

Output goes under data/ (git-ignored): the sheet will later contain real-data judgments.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("HF_HOME", str(ROOT / "models"))
if (ROOT / "models" / "hub" / "models--intfloat--multilingual-e5-small").exists():
    os.environ.setdefault("HF_HUB_OFFLINE", "1")

from legal_search import judging as J  # noqa: E402
from legal_search.docmeta import AUTHOR, patch_docx_core, set_core  # noqa: E402
from legal_search.embedding import MODELS, Encoder  # noqa: E402
from legal_search.schema import Document, load_documents, load_queries  # noqa: E402

SNIPPET_WORDS = 120


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def rel(p: Path) -> str:
    """Path relative to the repo root when inside it (keeps user names out of saved keys)."""
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def best_chunks(S: J.Systems, texts: list[str]) -> dict[tuple[int, str], str]:
    """For (query index, doc id): the document's chunk with the highest dense score (shown as a hint)."""
    Q = J.l2_normalize(S.encoder.encode_queries(texts))
    cs = Q @ S.P.T
    out: dict[tuple[int, str], str] = {}
    ids = [c.doc_id for c in S.chunks]
    bounds: dict[str, tuple[int, int]] = {}
    for i, d in enumerate(ids):
        lo, hi = bounds.get(d, (i, i))
        bounds[d] = (min(lo, i), i + 1)
    for qi in range(len(texts)):
        for d, (lo, hi) in bounds.items():
            j = lo + int(np.argmax(cs[qi, lo:hi]))
            words = S.chunks[j].text.split()
            out[(qi, d)] = " ".join(words[:SNIPPET_WORDS]) + (" …" if len(words) > SNIPPET_WORDS else "")
    return out


INSTRUCTIONS = [
    "Bu formda her satır bir sorgu ile bir karar arasındaki eşleşmedir.",
    "Her satır için 'Puan (0/1/2)' sütununa bir puan yazın:",
    "  2 = Tam ilgili: bu karar, sorgudaki hukuki soruyu doğrudan cevaplıyor; emsal olarak kullanırdım.",
    "  1 = Kısmen ilgili: konuya değiyor, yararlı olabilir ama asıl soruyu cevaplamıyor.",
    "  0 = İlgisiz: kelimeler benzese bile başka bir hukuki mesele.",
    "Kararları hangi arama yönteminin bulduğu gizlidir ve satırlar karışık sıradadır; bu bilerek yapıldı.",
    "'İlgili Parça' kararın yalnızca bir parçasıdır. Emin olmadığınızda kararın tamamını 'belgeler.docx'"
    " dosyasında aynı Belge Kodu ile bulup okuyun.",
    "Aynı karar birden çok sorguda görünebilir; her sorgu için ayrı puan verin.",
    "Boş satır bırakmayın. Emin değilseniz düşük puanı seçip 'Not' sütununa kısa bir not yazın.",
    "Sorguları yazdıktan sonra bu formu doldururken sorgu metnini değiştirmeyin.",
]


def write_xlsx(path: Path, rows: list[J.PoolRow], qtext: dict[str, str], docs: dict[str, Document],
               snippets: dict[tuple[str, str], str], synthetic: bool) -> None:
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = openpyxl.Workbook()
    ti = wb.active
    ti.title = "Talimat"
    ti.column_dimensions["A"].width = 110
    ti["A1"] = "Karar ilgililik değerlendirme formu"
    ti["A1"].font = Font(bold=True, size=14)
    r = 3
    if synthetic:
        ti.cell(r, 1, "UYARI: Bu formdaki kararlar SENTETİKTİR (gerçek Yargıtay kararı değildir).").font = \
            Font(bold=True, color="B00000")
        r += 2
    for line in INSTRUCTIONS:
        c = ti.cell(r, 1, line)
        c.alignment = Alignment(wrap_text=True)
        r += 1
    ws = wb.create_sheet("Değerlendirme")
    ws.append(J.COLUMNS)
    widths = [11, 40, 11, 20, 12, 80, 13, 30]
    for i, w in enumerate(widths):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E79")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for row in rows:
        d = docs[row.doc_id]
        ws.append([row.qid, qtext[row.qid], row.code, d.court, d.decision_date,
                   snippets[(row.qid, row.doc_id)], None, None])
    for line in ws.iter_rows(min_row=2):
        for c in line:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        line[6].fill = PatternFill("solid", fgColor="FFF4CC")
    dv = DataValidation(type="list", formula1='"0,1,2"', allow_blank=True, showErrorMessage=True,
                        errorTitle="Geçersiz puan", error="Lütfen 0, 1 veya 2 girin.")
    ws.add_data_validation(dv)
    dv.add(f"G2:G{len(rows) + 1}")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:H{len(rows) + 1}"
    wb.active = 1
    wb.properties.creator = AUTHOR
    wb.properties.lastModifiedBy = AUTHOR
    wb.properties.title = "Karar ilgililik değerlendirme formu"
    wb.save(path)


def _docx_base(synthetic: bool, title: str):
    import docx
    from docx.enum.section import WD_ORIENT
    from docx.shared import Cm, Pt, RGBColor

    doc = docx.Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, m, Cm(1.8))
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Calibri", Pt(10.5)
    doc.add_heading(title, level=1)
    if synthetic:
        p = doc.add_paragraph()
        run = p.add_run("UYARI: Bu dosyadaki kararlar SENTETİKTİR (gerçek Yargıtay kararı değildir).")
        run.bold, run.font.color.rgb = True, RGBColor(0xB0, 0, 0)
    return doc


def write_docx_sheet(path: Path, rows: list[J.PoolRow], qtext: dict[str, str], docs: dict[str, Document],
                     snippets: dict[tuple[str, str], str], synthetic: bool) -> None:
    from docx.shared import Cm

    doc = _docx_base(synthetic, "Karar ilgililik değerlendirme formu")
    for line in INSTRUCTIONS:
        doc.add_paragraph(line)
    cols = ["Sorgu No", "Belge Kodu", "Daire", "Karar Tarihi", "İlgili Parça", J.GRADE_HEADER, "Not"]
    widths = [Cm(2.2), Cm(2.2), Cm(3.2), Cm(2.3), Cm(11.5), Cm(2.0), Cm(2.7)]
    by_q: dict[str, list[J.PoolRow]] = {}
    for r in rows:
        by_q.setdefault(r.qid, []).append(r)
    for qid, qrows in by_q.items():
        doc.add_page_break()
        doc.add_heading(f"Sorgu {qid}", level=2)
        doc.add_paragraph(qtext[qid]).runs[0].italic = True
        t = doc.add_table(rows=1, cols=len(cols))
        t.style = "Table Grid"
        for i, c in enumerate(cols):
            t.rows[0].cells[i].text = c
            t.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        for r in qrows:
            d = docs[r.doc_id]
            cells = t.add_row().cells
            for i, v in enumerate([r.qid, r.code, d.court, d.decision_date, snippets[(r.qid, r.doc_id)], "", ""]):
                cells[i].text = v
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = w
    set_core(doc, title=path.stem.replace("_", " "))
    doc.save(str(path))


def write_documents(path: Path, codes: dict[str, str], docs: dict[str, Document], synthetic: bool) -> None:
    doc = _docx_base(synthetic, "Değerlendirilecek kararların tam metinleri")
    doc.add_paragraph("Kararlar Belge Kodu sırasıyla verilmiştir. Kodlar rastgeledir; sıra bir anlam taşımaz.")
    for d_id, code in sorted(codes.items(), key=lambda x: x[1]):
        d = docs[d_id]
        doc.add_page_break()
        doc.add_heading(code, level=2)
        doc.add_paragraph(f"{d.court} · {d.esas_no} E. · {d.karar_no} K. · {d.decision_date}")
        for para in d.text.split("\n"):
            if para.strip():
                doc.add_paragraph(para.strip())
    set_core(doc, title=path.stem.replace("_", " "))
    doc.save(str(path))


README = """Blinded judging run – created {created}

SEND TO THE LAWYER (folder for_lawyer/):
  degerlendirme_formu.xlsx  (or degerlendirme_formu.docx, if Word is preferred – fill only one of them)
  belgeler.docx             (full texts, looked up by Belge Kodu)

DO NOT SEND: key/key.json – it says which system found which document and would unblind the judging.

After the sheet comes back, save it next to this file and run:
  .\\.venv\\Scripts\\python.exe scripts\\score_judgments.py --run {run} --sheet <filled .xlsx or .docx>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--queries", type=Path, default=ROOT / "queries" / "expert_queries.jsonl")
    ap.add_argument("--corpus", type=Path, default=ROOT / "data" / "synthetic" / "v2" / "corpus.jsonl")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    queries = load_queries(args.queries)
    if not queries:
        sys.exit(f"no queries in {args.queries}")
    ids = [q.query_id for q in queries]
    if len(set(ids)) != len(ids):
        sys.exit("duplicate query_id values")
    docs_list = load_documents(args.corpus)
    docs = {d.doc_id: d for d in docs_list}
    synthetic = all(d.synthetic for d in docs_list)
    out = args.out or ROOT / "data" / "judging" / f"{args.queries.stem}__{args.corpus.parent.name}"
    if (out / "key" / "key.json").exists():
        sys.exit(f"{out} already contains a judging run; choose another --out (runs are never overwritten)")
    (out / "for_lawyer").mkdir(parents=True, exist_ok=True)
    (out / "key").mkdir(parents=True, exist_ok=True)

    print(f"corpus: {len(docs_list)} documents ({'SYNTHETIC' if synthetic else 'not marked synthetic'}); "
          f"queries: {len(queries)}", flush=True)
    S = J.Systems(docs_list, Encoder(MODELS[J.DENSE_MODEL]))
    texts = [q.text for q in queries]
    runs = S.run(texts)
    rankings = {s: {q.query_id: runs[s][i] for i, q in enumerate(queries)} for s in J.SYSTEMS}
    rows, codes = J.build_pool(rankings, ids, J.POOL_DEPTH, args.seed)
    snip_i = best_chunks(S, texts)
    qidx = {q.query_id: i for i, q in enumerate(queries)}
    snippets = {(r.qid, r.doc_id): snip_i[(qidx[r.qid], r.doc_id)] for r in rows}
    qtext = {q.query_id: q.text for q in queries}

    write_xlsx(out / "for_lawyer" / "degerlendirme_formu.xlsx", rows, qtext, docs, snippets, synthetic)
    write_docx_sheet(out / "for_lawyer" / "degerlendirme_formu.docx", rows, qtext, docs, snippets, synthetic)
    write_documents(out / "for_lawyer" / "belgeler.docx", codes, docs, synthetic)
    created = dt.datetime.now().isoformat(timespec="seconds")
    key = {
        "created": created, "git_commit": git_commit(), "seed": args.seed,
        "corpus": {"path": rel(args.corpus), "sha256": sha256(args.corpus), "n_docs": len(docs_list),
                   "synthetic": synthetic},
        "queries_file": {"path": rel(args.queries), "sha256": sha256(args.queries)},
        "queries": [vars(q) for q in queries],
        "config": {"bm25": J.BM25_PARAMS, "dense_model": J.DENSE_MODEL, "dense_chunking": J.DENSE_CHUNKING,
                   "rrf_k": J.RRF_K, "w_dense": J.W_DENSE, "prf_bm25": J.PRF_BM25, "prf_dense": J.PRF_DENSE,
                   "pool_depth": J.POOL_DEPTH, "rank_depth": J.RANK_DEPTH},
        "systems": J.SYSTEM_DESCRIPTIONS,
        "rankings": rankings,
        "pool": [vars(r) for r in rows],
        "codes": codes,
    }
    (out / "key" / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "README.txt").write_text(README.format(created=created, run=out), encoding="utf-8")
    per_q = {q: sum(r.qid == q for r in rows) for q in ids}
    print(f"pool: {len(rows)} rows ({min(per_q.values())}–{max(per_q.values())} per query), "
          f"{len(codes)} unique documents\nwritten to {out}")


if __name__ == "__main__":
    main()
