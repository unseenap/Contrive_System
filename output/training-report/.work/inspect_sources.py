from pathlib import Path
from docx import Document
from pypdf import PdfReader
import json
out=Path("output/training-report/.work")
reference=Path("D:/Downloads/INDUSTRIAL TRAINING report.docx")
doc=Document(reference)
lines=[]
for i,p in enumerate(doc.paragraphs):
    if p.text.strip():
        lines.append(f"P{i} [{p.style.name}] {p.text}")
for i,table in enumerate(doc.tables):
    lines.append(f"\nTABLE {i}")
    for row in table.rows:
        lines.append(" | ".join(c.text for c in row.cells))
for i,s in enumerate(doc.sections):
    lines.append(f"SECTION {i}: page {s.page_width.inches:.2f} x {s.page_height.inches:.2f}; margins L{s.left_margin.inches:.2f} R{s.right_margin.inches:.2f} T{s.top_margin.inches:.2f} B{s.bottom_margin.inches:.2f}")
(out/"reference-text.txt").write_text("\n".join(lines),encoding="utf-8")
print("\n".join(lines[:95]))
for name in ["Internship_letter_Abhishek_Prajapati.pdf","Internship certificate.pdf"]:
    pdf=PdfReader(Path("D:/Downloads")/name)
    text="\n".join(f"PAGE {i+1}\n{page.extract_text()}" for i,page in enumerate(pdf.pages))
    (out/(name+".txt")).write_text(text,encoding="utf-8")
    print("\n"+name+"\n"+text)
