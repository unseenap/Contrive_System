from pathlib import Path
import json,hashlib
from collections import Counter
import pdfplumber,pypdfium2 as pdfium
from PIL import Image,ImageDraw
p=Path('D:/Downloads/Sanjana_Chatterjee_Industrial_Training_Report (1).pdf')
w=Path('output/training-report/.work/template-2')
r=pdfium.PdfDocument(str(p))
thumbs=[]
with pdfplumber.open(p) as pdf:
 text=[]
 for i,page in enumerate(pdf.pages):
  t=page.extract_text() or ''
  text.append(f'PAGE {i+1}\n'+t)
  print(i+1, page.width,page.height, t[:130].replace('\n',' | '))
  im=r[i].render(scale=1.3).to_pil().convert('RGB');im.save(w/f'page-{i+1}.png')
  im.thumbnail((240,335)); tile=Image.new('RGB',(260,365),'#e5e5e5');tile.paste(im,((260-im.width)//2,0));ImageDraw.Draw(tile).text((10,343),f'Page {i+1}',fill='black');thumbs.append(tile)
  fonts=Counter((c['fontname'],round(c['size'],1)) for c in page.chars)
  (w/f'metrics-{i+1}.json').write_text(json.dumps({'fonts':[(k,v) for k,v in fonts.most_common(12)],'lines':page.lines,'rects':page.rects,'chars':page.chars[:10]},default=str),encoding='utf-8')
 (w/'text.txt').write_text('\n\n'.join(text),encoding='utf-8')
for i in range(0,len(thumbs),8):
 sheet=Image.new('RGB',(1040,730),'white')
 for j,im in enumerate(thumbs[i:i+8]):sheet.paste(im,((j%4)*260,(j//4)*365))
 sheet.save(w/f'contact-{i//8+1}.png')
(w/'reference.json').write_text(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'pages':len(r)},indent=2))
