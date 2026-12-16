#!/usr/bin/env python3
"""Document-source page renderer (obs-ghostscript pattern, clean-room).

Renders PDF pages to PNG at a chosen DPI with pdftoppm (poppler) - the
tooling present on this box. Ghostscript/PyMuPDF are absent; PS/EPS input
therefore fails loud with instructions instead of silently substituting.

Password: read ONLY from the environment variable named by
--password-env (default DOC_SOURCE_PDF_PASSWORD). The value is never
printed, logged, or written to disk by this script. Note pdftoppm takes
it as a CLI argument, so it is briefly visible in the process list -
prefer rendering protected docs on a private box.

Usage:
  python3 pages.py --demo                 # generate demo brief PDF + render
  python3 pages.py brief.pdf --dpi 200    # render pages/ page-1.png ...
  python3 pages.py brief.pdf --dpi 300 --password-env MY_PDF_PW
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------- demo PDF (raw PDF 1.4, no dependencies) ----------
def esc(s): return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

PAGES = [
    ("NOU GEN NEWS - MORNING BRIEF", "Monday, December 14, 2026 | Extended G20 Edition",
     [("LEAD", "G20 leaders gather at Trump National Doral for day one of the summit,"),
      ("", "the first hosted in the United States since 2009. Roughly thirty-five"),
      ("", "countries are represented, with the leaders' dinner tonight at Mar-a-Lago."),
      ("GRAVE", "A magnitude 5.8 earthquake in Gansu province has killed at least"),
      ("", "sixty-one people. David files the full report in the world block."),
      ("WATCH", "Britain says it is almost certain Russia's FSB Centre 16 ran the"),
      ("", "June cyberattack on UK energy infrastructure. London names Moscow.")],
     "highlight: the Gansu toll line - grave, told straight."),
    ("CHAIR FILINGS - FOUND SET", "Boxes first | living rundown | own voice only",
     [("KAEDRA", "Mock G20 venue politics (52.7s) and Jensen blank-signature (54.5s),"),
      ("", "both caught passes, filed before the T-60 deadline."),
      ("DAVID", "G20 weather, traffic and flights (105.9s) plus a chair-originated"),
      ("", "BP North Sea exit piece (137.4s) slotted after the UK-Russia story."),
      ("RHEA", "Inbox verified empty on both offered beats. Reminder posted to her"),
      ("", "folder; no substitute renders in her voice. The gap is named, not filled."),
      ("NOTE", "Every filing airs same edition or gets a named same-day slot.")],
     "highlight: Rhea verified-empty line - no substitute, ever."),
    ("RECEIPTS - WHAT TO WATCH", "Verification before delivery, every time",
     [("OUTAGE", "Meta services fell over late Sunday. Instagram drew 32,900+ US"),
      ("", "reports at peak. No root cause published yet - we do not invent one."),
      ("DESK", "Muse is back up. But for how long? The 90-second cut ends on the"),
      ("", "question, and the Morning Edition carries the update if Meta explains."),
      ("NEXT", "Midday carries Kaedra's Meta recovery update. Evening watches the"),
      ("", "summit close and the Trump-Xi bilateral dinner format."),
      ("RULE", "Show the brief on screen honestly - this page is the receipt.")],
     "highlight: no root cause invented - the honesty line."),
]

def page_stream(title, sub, rows, note):
    c = []
    c.append("0.043 0.32 0.16 rg 0 712 612 80 re f")            # green header band
    c.append("1 0.69 0.13 rg 0 706 612 6 re f")                 # gold rule
    c.append(f"BT /F2 19 Tf 1 1 1 rg 48 748 Td ({esc(title)}) Tj ET")
    c.append(f"BT /F1 11 Tf 0.85 0.95 0.88 rg 48 728 Td ({esc(sub)}) Tj ET")
    y = 662
    for tag, line in rows:
        if tag and y < 662:
            y -= 20
        if tag:
            c.append(f"BT /F2 10 Tf 0.043 0.32 0.16 rg 48 {y} Td ({esc(tag)}) Tj ET")
        c.append(f"BT /F1 12.5 Tf 0.08 0.08 0.08 rg 118 {y} Td ({esc(line)}) Tj ET")
        y -= 28
    c.append("0.95 0.97 0.95 rg 40 96 532 44 re f")
    c.append("1 0.69 0.13 rg 40 96 6 44 re f")
    c.append(f"BT /F1 10.5 Tf 0.25 0.25 0.25 rg 60 122 Td (DEMO DOCUMENT - generated locally for the document-source instrument.) Tj ET")
    c.append(f"BT /F1 10.5 Tf 0.25 0.25 0.25 rg 60 106 Td ({esc(note)}) Tj ET")
    return "\n".join(c).encode()

def make_demo_pdf(path):
    objs = []
    def add(body): objs.append(body if isinstance(body, bytes) else body.encode()); return len(objs)
    font1 = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font2 = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    page_ids = []
    for title, sub, rows, note in PAGES:
        stream = page_stream(title, sub, rows, note)
        cid = add(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        pid = add(f"<< /Type /Page /Parent 0 0 R /MediaBox [0 0 612 792] "
                  f"/Resources << /Font << /F1 {font1} 0 R /F2 {font2} 0 R >> >> "
                  f"/Contents {cid} 0 R >>")
        page_ids.append(pid)
    pages_id = add("<< /Type /Pages /Kids [%s] /Count %d >>" %
                   (" ".join(f"{p} 0 R" for p in page_ids), len(page_ids)))
    catalog = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        body = body.replace(b"/Parent 0 0 R", f"/Parent {pages_id} 0 R".encode())
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {len(objs)+1} /Root {catalog} 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n").encode()
    path.write_bytes(bytes(out))
    return path

# ---------- rendering ----------
def render(pdf, dpi, outdir, password_env):
    if pdf.suffix.lower() in (".ps", ".eps"):
        sys.exit("PS/EPS input needs Ghostscript, which is not installed on this "
                 "box. Convert to PDF first, or install ghostscript and extend "
                 "pages.py - refusing to substitute silently.")
    if not shutil.which("pdftoppm"):
        sys.exit("pdftoppm (poppler-utils) not found - cannot render pages.")
    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("page-*.png"):
        old.unlink()
    cmd = ["pdftoppm", "-png", "-r", str(dpi)]
    pw = os.environ.get(password_env) if password_env else None
    if pw:
        cmd += ["-upw", pw]
    cmd += [str(pdf), str(outdir / "page")]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        # never echo the command (it may carry the password)
        sys.exit(f"pdftoppm failed (exit {r.returncode}): {r.stderr.strip()[:400]}")
    pages = sorted(outdir.glob("page-*.png"))
    # normalize names page-1.png (pdftoppm zero-pads by page count)
    norm = []
    for i, p in enumerate(pages, 1):
        target = outdir / f"page-{i}.png"
        if p != target:
            p.rename(target)
        norm.append(target)
    manifest = {"source": pdf.name, "dpi": dpi, "tool": "pdftoppm (poppler)",
                "pages": [p.name for p in norm]}
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps(manifest))
    return norm

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", nargs="?")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--outdir", default=str(HERE / "pages"))
    ap.add_argument("--password-env", default="DOC_SOURCE_PDF_PASSWORD")
    a = ap.parse_args()
    if a.demo:
        pdf = make_demo_pdf(HERE / "demo-brief.pdf")
        print("demo PDF:", pdf)
    elif a.pdf:
        pdf = Path(a.pdf)
        if not pdf.exists():
            sys.exit(f"no such file: {pdf}")
    else:
        sys.exit("give a PDF path or --demo")
    render(pdf, a.dpi, Path(a.outdir), a.password_env)

if __name__ == "__main__":
    main()
