"""Render the deck PDF as one PNG per slide for visual QA."""
import fitz
from pathlib import Path

PDF = Path(r"C:\Users\rayan.alahmadi\Desktop\Tharwa_Deck\Tharwa_Investor_Presentation.pdf")
OUT = Path(r"C:\Users\rayan.alahmadi\Desktop\Tharwa_Deck\qa_slides")
OUT.mkdir(exist_ok=True)

doc = fitz.open(PDF)
for i, page in enumerate(doc, start=1):
    pix = page.get_pixmap(matrix=fitz.Matrix(110 / 72, 110 / 72), alpha=False)
    pix.save(str(OUT / f"slide_{i:02d}.png"))
    print(f"  slide_{i:02d}.png  {pix.width}x{pix.height}")
doc.close()
print(f"\nDone: {OUT}")
