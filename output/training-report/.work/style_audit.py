from docx import Document
from pathlib import Path
from collections import Counter
import hashlib,json,zipfile
doc=Document("D:/Downloads/INDUSTRIAL TRAINING report.docx")
print("Paragraph count",len(doc.paragraphs),"tables",len(doc.tables))
for name in ["Normal","Heading 1","Heading 2","Heading 3","Title"]:
 s=doc.styles[name]
 print(name,s.font.name,s.font.size.pt if s.font.size else None,s.paragraph_format.line_spacing)
print("Direct fonts",Counter((r.font.name,r.font.size.pt if r.font.size else None) for p in doc.paragraphs for r in p.runs).most_common(8))
print("images",len(doc.inline_shapes))
for i,p in enumerate(doc.paragraphs[:21]):
 print(i,repr(p.text),p.alignment)
with zipfile.ZipFile("D:/Downloads/INDUSTRIAL TRAINING report.docx") as z:
 for name in z.namelist():
  if name.startswith("word/media/"):
   print(name,len(z.read(name)))
print("Bundled PDFium")
import pypdfium2
