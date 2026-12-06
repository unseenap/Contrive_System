from pathlib import Path
from docx import Document
from collections import Counter
from PIL import Image,ImageOps,ImageDraw
import pypdfium2 as pdfium
import json,hashlib
out=Path("output/training-report/.work")
doc=Document("D:/Downloads/INDUSTRIAL TRAINING report.docx")
print("Direct fonts",Counter((r.font.name,r.font.size.pt if r.font.size else None) for p in doc.paragraphs for r in p.runs).most_common(8))
print("images",len(doc.inline_shapes))
for i,p in enumerate(doc.paragraphs[:21]):
 print(i,repr(p.text),p.alignment)
def render(file,folder):
 folder.mkdir(parents=True,exist_ok=True)
 pdf=pdfium.PdfDocument(str(file))
 print(file,len(pdf),"pages")
 thumbs=[]
 for i,page in enumerate(pdf):
  image=page.render(scale=1.25).to_pil().convert("RGB")
  image.save(folder/f"page-{i+1}.png")
  image.thumbnail((224,320))
  tile=Image.new("RGB",(244,348),"#dedede")
  tile.paste(image,((244-image.width)//2,8))
  ImageDraw.Draw(tile).text((10,330),str(i+1),fill="black")
  thumbs.append(tile)
 for start in range(0,len(thumbs),12):
  sheet=Image.new("RGB",(244*4,348*3),"white")
  for j,tile in enumerate(thumbs[start:start+12]):sheet.paste(tile,((j%4)*244,(j//4)*348))
  sheet.save(folder/f"contact-{start//12+1}.png")
 return len(pdf)
count=render(out/"reference.pdf",out/"reference-render")
for file,folder in [("Internship_letter_Abhishek_Prajapati.pdf","offer"),("Internship certificate.pdf","certificate")]:
 render(Path("D:/Downloads")/file,out/folder)
meta={"reference":str(Path("D:/Downloads/INDUSTRIAL TRAINING report.docx")),"sha256":hashlib.sha256(Path("D:/Downloads/INDUSTRIAL TRAINING report.docx").read_bytes()).hexdigest(),"pages":count}
(out/"reference-metadata.json").write_text(json.dumps(meta,indent=2))
