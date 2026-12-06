from pathlib import Path
from PIL import Image,ImageDraw
from pypdf import PdfReader
import pypdfium2 as pdfium
w=Path('output/training-report/.work/template-2')
pdf=pdfium.PdfDocument(str(w/'redesigned.pdf')); r=PdfReader(w/'redesigned.pdf')
out=w/'final-render';out.mkdir(exist_ok=True)
thumbs=[]
for i,page in enumerate(pdf):
 im=page.render(scale=1.5).to_pil().convert('RGB');im.save(out/f'page-{i+1}.png')
 im.thumbnail((250,355));tile=Image.new('RGB',(270,385),'#ddd');tile.paste(im,((270-im.width)//2,0));ImageDraw.Draw(tile).text((10,360),f'Page {i+1}',fill='black');thumbs.append(tile)
 t=r.pages[i].extract_text(); print(i+1,len(t.split()),t[:110].replace('\n',' | '))
for i in range(0,len(thumbs),8):
 sheet=Image.new('RGB',(1080,770),'white')
 for j,im in enumerate(thumbs[i:i+8]):sheet.paste(im,((j%4)*270,(j//4)*385))
 sheet.save(out/f'contact-{i//8+1}.png')
(w/'final-text.txt').write_text('\n\n'.join(p.extract_text() for p in r.pages),encoding='utf-8')
