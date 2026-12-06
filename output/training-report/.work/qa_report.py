from pathlib import Path
from pypdf import PdfReader
from PIL import Image,ImageDraw
import pypdfium2 as pdfium
import re
root=Path("output/training-report/.work")
pdf=pdfium.PdfDocument(str(root/"final-report.pdf"))
out=root/"final-render"
out.mkdir(exist_ok=True)
thumbs=[]
reader=PdfReader(root/"final-report.pdf")
for i,page in enumerate(pdf):
 image=page.render(scale=1.5).to_pil().convert("RGB")
 image.save(out/f"page-{i+1}.png")
 thumb=image.copy()
 thumb.thumbnail((250,355))
 tile=Image.new("RGB",(270,385),"#e5e5e5")
 tile.paste(thumb,((270-thumb.width)//2,5))
 ImageDraw.Draw(tile).text((10,365),f"Page {i+1}",fill="black")
 thumbs.append(tile)
 text=reader.pages[i].extract_text()
 print(f"PAGE {i+1}: {len(text.split())} words | "+text[:90].replace("\n"," "))
 if "\\n" in text:
  print("LITERAL BACKSLASH NEWLINE ON PAGE",i+1)
for i in range(0,len(thumbs),8):
 sheet=Image.new("RGB",(270*4,385*2),"white")
 for j,tile in enumerate(thumbs[i:i+8]): sheet.paste(tile,((j%4)*270,(j//4)*385))
 sheet.save(out/f"contact-{i//8+1}.png")
(root/"final-text.txt").write_text("\n\n".join(p.extract_text() for p in reader.pages),encoding="utf-8")
print("Rendered",len(pdf),"pages")
