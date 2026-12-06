from docx import Document
from pathlib import Path
from PIL import Image
import io
d=Document("D:/Downloads/INDUSTRIAL TRAINING report.docx")
for i,shape in enumerate(d.inline_shapes):
 rid=shape._inline.graphic.graphicData.pic.blipFill.blip.embed
 part=d.part.related_parts[rid]
 im=Image.open(io.BytesIO(part.blob))
 print(i,part.partname,im.size,shape.width.inches,shape.height.inches)
 if i==0:
  Path("output/training-report/.work/university-logo"+Path(str(part.partname)).suffix).write_bytes(part.blob)
