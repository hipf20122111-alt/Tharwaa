"""
Extracts figures from the Tharwa report PDF for use in the investor deck.
Run BEFORE build_deck.py.
"""

import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    print("ERROR: PyMuPDF not installed. Run: pip install pymupdf")
    sys.exit(1)

ROOT = Path(__file__).parent
PDF_PATH = Path(r"C:\Users\rayan.alahmadi\Desktop\Tharwa_Report_v14.pdf")
OUT_DIR = ROOT / "extracted_images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Pages that contain the figures we want (per spec).
# These are 1-indexed PDF page numbers.
TARGET_PAGES = {
    7: "bmc",                  # slide 8  : Business Model Canvas
    13: "revenue_chart",       # slide 12 : Three-year revenue plan
    14: "financial_dashboard", # slide 13 : Financial analysis
    17: "tam_sam_som",         # slide 14 : Market sizing funnel
    18: "vision_2030",         # slide 15 : Vision 2030 chart
    20: "capability_heatmap",  # slide 17 : Capability comparison
    23: "marketing_funnel",    # slide 18 : Laudon 5-stage funnel
    24: "marketing_budget",    # slide 18 : Year-1 budget pie
}


def main() -> None:
    if not PDF_PATH.exists():
        print(f"ERROR: PDF not found at: {PDF_PATH}")
        print("Save the Tharwa report PDF to that path and re-run.")
        sys.exit(1)

    doc = fitz.open(PDF_PATH)
    print(f"Opened {PDF_PATH.name} ({len(doc)} pages)")

    # Strategy A: render each target page as a high-DPI PNG.
    # Reliable, retains layout. We rely on slide construction to crop visually
    # via height-constrained insertion.
    for pno_1based, label in TARGET_PAGES.items():
        if pno_1based > len(doc):
            print(f"  ! page {pno_1based} out of range")
            continue
        page = doc[pno_1based - 1]
        # Render at 200 DPI for crisp output
        zoom = 200 / 72.0
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        out = OUT_DIR / f"{label}.png"
        pix.save(str(out))
        print(f"  page {pno_1based} -> {out.name} ({pix.width}x{pix.height})")

    # Strategy B (extra): also dump every embedded image, in case we want
    # higher-fidelity raster pieces of the BMC etc.
    print("\nExtracting embedded images (raw):")
    for pno, page in enumerate(doc, start=1):
        for ix, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            info = doc.extract_image(xref)
            if info["width"] < 600:
                continue  # skip small icons
            ext = info["ext"]
            out = OUT_DIR / f"raw_p{pno:02d}_i{ix:02d}.{ext}"
            with open(out, "wb") as f:
                f.write(info["image"])
            print(f"  p{pno:02d} i{ix:02d}: {info['width']}x{info['height']} -> {out.name}")

    doc.close()
    print(f"\nDone. Images in: {OUT_DIR}")


if __name__ == "__main__":
    main()
