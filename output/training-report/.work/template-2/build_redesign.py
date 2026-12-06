from pathlib import Path
import json
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
OUT = WORK.parent
FINAL = OUT / 'Abhishek_Prajapati_Industrial_Training_Report_Redesigned.docx'
data = json.loads((WORK/'report-content.json').read_text(encoding='utf-8'))
prior = Document(OUT/'Abhishek_Prajapati_Industrial_Training_Report_Revised.docx')
doc = Document()
normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(11)
normal.font.color.rgb = RGBColor(0,0,0)
normal.paragraph_format.line_spacing = 1.15
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.widow_control = True
for name,size in [('Title',15),('Heading 1',14),('Heading 2',12),('Heading 3',11),('Caption',10)]:
    st=doc.styles[name]
    st.font.name='Times New Roman';st.font.size=Pt(size);st.font.color.rgb=RGBColor(0,0,0)
    st.font.bold=name!='Caption';st.font.italic=False
    st.font.underline=name in ('Heading 1','Heading 2','Heading 3')
    st.paragraph_format.space_before=Pt(0)
    st.paragraph_format.space_after=Pt(10 if name in ('Title','Heading 1') else 6)
    st.paragraph_format.line_spacing=1.0
    st.paragraph_format.keep_with_next=name!='Caption'

def geometry(sec):
    sec.page_width=Pt(595.3);sec.page_height=Pt(841.89)
    sec.left_margin=Pt(54.1);sec.right_margin=Pt(51.1)
    sec.top_margin=Pt(54);sec.bottom_margin=Pt(54)
    sec.header_distance=Pt(20);sec.footer_distance=Pt(35)

def field(p,instruction):
    r=p.add_run()
    for tag,attrs,text in [('fldChar',{'fldCharType':'begin'},None),('instrText',{},instruction),('fldChar',{'fldCharType':'separate'},None)]:
        x=OxmlElement('w:'+tag)
        for k,v in attrs.items():x.set(qn('w:'+k),v)
        if text:x.text=text;x.set(qn('xml:space'),'preserve')
        r._r.append(x)
    p.add_run('1')
    end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end');p.add_run()._r.append(end)

def bookmark(p,name):
    n=next_id[0];next_id[0]+=1
    start=OxmlElement('w:bookmarkStart');start.set(qn('w:id'),str(n));start.set(qn('w:name'),name)
    end=OxmlElement('w:bookmarkEnd');end.set(qn('w:id'),str(n))
    p._p.insert(0,start);p._p.append(end)

next_id=[1]
entries=[]
def numbering(sec,fmt):
    sec.footer.is_linked_to_previous=False
    el=OxmlElement('w:pgNumType');el.set(qn('w:fmt'),fmt);el.set(qn('w:start'),'0' if fmt=='upperRoman' else '1');sec._sectPr.append(el)
    p=sec.footer.paragraphs[0];p.alignment=A.CENTER
    field(p,' PAGE ')
    for r in p.runs:r.font.size=Pt(10)

def p(text='',bold=False,align=A.JUSTIFY,size=None):
    x=doc.add_paragraph();x.alignment=align
    r=x.add_run(text);r.bold=bold
    if size:r.font.size=Pt(size)
    return x

def centre(text,size=11,bold=False,after=6):
    x=p(text,bold,A.CENTER,size);x.paragraph_format.space_after=Pt(after);return x

def h(text,level=1,mark=None):
    x=doc.add_paragraph(text,'Heading '+str(level));x.alignment=A.CENTER if level==1 else A.LEFT
    if mark:bookmark(x,mark)
    return x

def new(title=None,level=1,mark=None):
    doc.add_page_break()
    if title:h(title,level,mark)

def paras(items):
    for text in items:p(text)

def table(headers,rows,widths=None):
    t=doc.add_table(rows=1,cols=len(headers));t.autofit=False
    widths=widths or ([1.65,5.15] if len(headers)==2 else [6.8/len(headers)]*len(headers))
    for c,w in zip(t.columns,widths):c.width=Inches(w)
    for c,txt in zip(t.rows[0].cells,headers):
        c.text=txt
        sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E7E6E6');c._tc.get_or_add_tcPr().append(sh)
        for r in c.paragraphs[0].runs:r.bold=True
    for values in rows:
        for c,txt in zip(t.add_row().cells,values):c.text=txt
    borders=OxmlElement('w:tblBorders')
    for side in ['top','bottom','left','right','insideH','insideV']:
        b=OxmlElement('w:'+side);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'000000');borders.append(b)
    t._tbl.tblPr.append(borders)
    repeat=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for row in t.rows:
        nr=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(nr)
        for c,w in zip(row.cells,widths):
            c.width=Inches(w)
            for x in c.paragraphs:
                x.alignment=A.LEFT;x.paragraph_format.space_after=Pt(3);x.paragraph_format.space_before=Pt(3);x.paragraph_format.line_spacing=1.0
                for r in x.runs:r.font.size=Pt(10.5)
    return t

def pic(path,width=6.65,height=None):
    x=p(align=A.CENTER);x.paragraph_format.keep_with_next=True
    r=x.add_run()
    if height:r.add_picture(str(path),height=Inches(height))
    else:r.add_picture(str(path),width=Inches(width))
    return x

def cap(text):
    x=doc.add_paragraph(text,'Caption');x.alignment=A.CENTER;x.paragraph_format.space_after=Pt(10)
    return x

def slot(code,title,level=1):
    mark='section_'+code.replace('.','_')
    if code=='1':h(title,level,mark)
    else:new(title,level,mark)
    entries.append((code,title,mark,level==1))

def old_front(title,end):
    vals=[x.text for x in prior.paragraphs]
    return [t for t in vals[vals.index(title)+1:vals.index(end)] if t.strip()]

sec=doc.sections[0];geometry(sec);sec.different_first_page_header_footer=True;numbering(sec,'upperRoman')
# Centred cover follows the PDF hierarchy, with confirmed CSE details.
x=doc.add_paragraph('WEB DEVELOPMENT INDUSTRIAL TRAINING','Title');x.alignment=A.CENTER
x.paragraph_format.space_before=Pt(12)
centre('An industrial training report for the evaluation and partial fulfilment of the\nrequirements for the award of the degree of',11,False,16)
centre('BACHELOR OF TECHNOLOGY\nCOMPUTER SCIENCE AND ENGINEERING',12,True,3)
centre('2026',11,True,18)
pic(WORK/'university-logo.jpg',1.6).paragraph_format.space_after=Pt(32)
centre('Submitted by',12,True,3)
centre('ABHISHEK PRAJAPATI - 235UCS006',12,True,22)
centre('UNDER THE SUPERVISION OF',11,False,4)
centre('DR. RAKESH KUMAR',12,True,22)
centre('Internship and Industrial Training at CONTRIVE SYSTEM',11,False,4)
centre('Company Website Development and Enquiry Automation',11,False,4)
centre('11 September 2026 to 10 November 2026',11,False,22)
centre('SCHOOL OF INFORMATION AND COMMUNICATION TECHNOLOGY',11,False,4)
centre('GAUTAM BUDDHA UNIVERSITY',12,False,4)
centre('GREATER NOIDA, UTTAR PRADESH, INDIA',11,False,0)

new()
pic(WORK/'university-logo.jpg',1.0)
centre('SCHOOL OF INFORMATION AND COMMUNICATION TECHNOLOGY',11,False,3)
centre('GAUTAM BUDDHA UNIVERSITY, GREATER NOIDA',11,False,15)
h('CANDIDATE DECLARATION')
paras(old_front('CANDIDATE DECLARATION','INTERNSHIP COMPLETION CERTIFICATE')[:4])
table(['NAME','ROLL NO.','SIGNATURE'],[['Abhishek Prajapati','235UCS006','']], [2.25,2.2,2.35])
p()
p('Signature of the candidate __________________________')
p('Faculty Guide',True);p('Dr. Rakesh Kumar')
p('Signature of the faculty guide _______________________')
p('Date ____________________     Place ____________________')

new('ACKNOWLEDGEMENT')
paras(old_front('ACKNOWLEDGEMENT','ABSTRACT'))
new('ABSTRACT')
paras(old_front('ABSTRACT','LIST OF ABBREVIATIONS'))
new('COMPLETION LETTER')
pic(WORK/'certificate/page-1.png',6.65)
cap('Internship completion certificate issued by Contrive System on 20 November 2026')
new('OFFER LETTER')
pic(WORK/'offer/page-1.png',height=8.5)
cap('Internship offer letter issued by Contrive System on 06 September 2026')
new('TABLE OF CONTENTS')
toc_anchor=doc.paragraphs[-1]

sec=doc.add_section(WD_SECTION_START.NEW_PAGE);geometry(sec);sec.different_first_page_header_footer=False;numbering(sec,'decimal')
slot('1','INTRODUCTION')
h('1.1 About Web Development',2,'intro_about');entries.append(('1.1','ABOUT WEB DEVELOPMENT','intro_about',False))
paras(data[0]['paragraphs'])
slot('1.2','BACKGROUND')
paras(data[2]['paragraphs'])
slot('1.3','OBJECTIVE')
paras(data[1]['paragraphs'][:3])
p('I used the following objectives to guide the implementation:',True)
for title,detail in [
 ('Present the product range','Create a clear route from the homepage to product descriptions and enquiry checklists.'),
 ('Support different screen sizes','Adapt navigation, grids, spacing and controls for desktop and phone layouts.'),
 ('Connect the enquiry journey','Collect the five required fields and give clear feedback while the form is being sent.'),
 ('Reduce repeated maintenance','Generate pages from shared content, templates and path configuration.'),
 ('Check behaviour after changes','Verify links, menu states, slider controls, search and form response handling.')]:
    p(title,True);p(detail)
slot('1.4','SCOPE')
p(data[1]['paragraphs'][3]);p(data[0]['paragraphs'][2])
p('The implementation scope is grouped into the following areas:',True)
table(['Area','Included work'],[
 ['Interface and identity','Company logo, consistent colours, SVG icons, responsive layouts and button interactions.'],
 ['Product discovery','27 product detail pages, searchable listing, category filters, catalogue and gallery.'],
 ['Navigation and motion','Scroll-aware desktop header, mobile bottom dock and product panel, rotating hero and marquee.'],
 ['Enquiry workflow','Homepage, Contact and Get a Quote forms connected to Formspree, including inline feedback.'],
 ['Maintainability','Node.js page generation, reusable source modules, organised assets and project README.'],
 ['Verification','Generated resource links, menu state, form success/error paths and a live endpoint acceptance check.']])
p('The report describes the implemented website and the learning from its development. Production hosting settings, confirmed inbox delivery and measured performance benchmarks are separate checks and are not presented as verified outcomes.')

slot('2','TASK DESCRIPTION')
h('2.1 Company Website Development at Contrive System',2,'task_main');entries.append(('2.1','CONTRIVE SYSTEM COMPANY WEBSITE','task_main',False))
p('My main project was the Contrive_System website, a public-facing information and enquiry platform for electrical control panels. I worked on the interface, repeated page generation, product information and the connection to the form service.')
table(['Detail','Information'],[
 ['Organisation','Contrive System'],['Role','Full Stack Web Development Intern'],['Training period','11 September 2026 to 10 November 2026'],['Duration','60 days'],
 ['Project','Company Website Development and Enquiry Automation'],['Academic guide','Dr. Rakesh Kumar'],['Implemented architecture','Static HTML, CSS and JavaScript with a Node.js build and hosted Formspree integration.']])
paras(data[5]['paragraphs'][:2])
p('The following sections explain the tools, design, implementation steps and observed output of this project.')

slot('2.1.1','2.1.1 Software Requirements',2)
paras(data[3]['paragraphs'])
table(['Tool or technology','Purpose'],[
 ['HTML','Semantic page structure, headings, links, forms and catalogue information.'],
 ['CSS','Layouts, typography, responsive breakpoints, colour system and animations.'],
 ['JavaScript','Slider controls, menu state, product search, gallery and submission feedback.'],
 ['Node.js','Read source modules and templates, generate HTML and calculate relative paths.'],
 ['Formspree','Receive enquiry submissions through a configured POST endpoint.'],
 ['SVG and Tabler Icons','Consistent scalable interface icons.'],
 ['Browser and developer tools','Review page layout and inspect navigation, links and request behaviour.']])

slot('2.1.2','2.1.2 Tools and Features',2)
paras(data[4]['paragraphs'])
p('The core product families include Motor Control Center (MCC), Power Control Centre (PCC), Automatic Power Factor Correction (APFC), Variable Frequency Drive (VFD), Programmable Logic Controller (PLC) and Heating, Ventilation and Air Conditioning (HVAC) panels.')

slot('2.1.3','2.1.3 Objective and System Design',2)
paras(data[7]['paragraphs'])
pic(WORK/'architecture.png',6.65)
cap('Figure 1 Website build and enquiry flow')

slot('2.1.4','2.1.4 Process and Implementation',2)
paras(data[5]['paragraphs'][2:])
h('Verification during development',3)
paras(data[6]['paragraphs'])

slot('2.1.5','2.1.5 Interface and Responsive Behaviour',2)
h('Homepage and visual identity',3);paras(data[8]['paragraphs'])
h('Navigation and phone layout',3);paras(data[9]['paragraphs'])

slot('2.1.6','2.1.6 Product Content and Source Organisation',2)
paras(data[10]['paragraphs'])
tree='''Contrive_System/
  index.html                 Generated homepage
  pages/products/            Product detail pages
  pages/blog/                Blog pages
  assets/css/                Styles
  assets/js/                 Browser interactions
  assets/images/             Visual assets
  assets/icons/              SVG icons and licence
  src/content/               Product and company content
  src/config/                Page and path configuration
  src/templates/             Shared and page layouts
  scripts/build.mjs          Build entry point
  README.md                  Project guide'''
x=p(tree,align=A.LEFT);x.paragraph_format.line_spacing=1.0
for r in x.runs:r.font.name='Consolas';r.font.size=Pt(9)
cap('Figure 2 Project source and generated output folders')

slot('2.1.7','2.1.7 Project Output and Analysis',2)
paras(data[11]['paragraphs'])
table(data[11]['table']['headers'],data[11]['table']['rows'])

shots=[('home','Desktop homepage and hero slider'),('about','About Us page'),('products','Product listing and search'),('product-detail','Motor Control Center product page'),('gallery','Equipment gallery'),('catalogue','Printable product catalogue'),('blog','Blog and planning articles'),('contact','Contact Us page'),('quote','Get a Quote enquiry form'),('mobile-home','Mobile homepage and bottom navigation'),('mobile-menu','Mobile product navigation panel')]
for i,indices in enumerate([(0,1),(2,3),(4,5),(6,7),(8,),(9,10)]):
    new('2.1.8 Website Screenshots' if i==0 else 'Website Screenshots Continued',2,'screens' if i==0 else None)
    if i==0:
        entries.append(('2.1.8','WEBSITE SCREENSHOTS','screens',False))
        p('The following pages show the implemented website, captured from www.contrivesystem.com on 27 November 2026.')
    if i==5:
        p('The mobile layout uses a bottom navigation dock and a scrollable product menu.')
        t=doc.add_table(rows=1,cols=2);t.autofit=False
        for col,k in enumerate(indices):
            slug,label=shots[k];c=t.cell(0,col);c.width=Inches(3.4)
            x=c.paragraphs[0];x.alignment=A.CENTER
            x.add_run().add_picture(str(WORK/'screenshots'/f'{slug}.jpg'),height=Inches(6.3))
            x=c.add_paragraph(f'Figure {k+3} {label}','Caption');x.alignment=A.CENTER
    else:
        for k in indices:
            slug,label=shots[k];pic(WORK/'screenshots'/f'{slug}.jpg',6.65);cap(f'Figure {k+3} {label}')

slot('3','LIMITATIONS AND CHALLENGES')
for title,text in [
 ('Managing changes across many pages',data[12]['paragraphs'][1]),
 ('Refining the interface through feedback',data[12]['paragraphs'][2]),
 ('Checking service and browser behaviour','The endpoint accepted the live test request, but inbox delivery still requires confirmation by the receiving account owner. Some later changes were checked structurally and through interaction logic; a complete review on real devices remains useful.'),
 ('Keeping company content accurate','Illustrative equipment images should be supplemented with approved company photographs and specifications. Hosting, domain settings and measured performance need to be checked in their final environment.')]:
    p(title,True);p(text)
h('OUTCOME',1,'outcome');entries.append(('4','OUTCOME','outcome',True))
paras([data[12]['paragraphs'][0],data[12]['paragraphs'][3],data[12]['paragraphs'][4],data[12]['paragraphs'][5]])

slot('5','CONCLUSION')
p('The Contrive_System project resulted in a responsive company website with a structured product range and a connected enquiry workflow. It brought together interface design, reusable page generation, browser interactions and an external form service in one practical application.')
p('The main lesson for me was that the visible page is only one part of a useful website. Clear content, consistent navigation, maintained file paths and understandable feedback all contribute to the visitor experience. The development work also gave me more confidence in reviewing changes and checking their effects across multiple pages.')
h('Future improvements',2)
paras(data[13]['paragraphs'])

slot('6','REFERENCES')
p('The following training records and technical resources support the project and this report.')
vals=[x.text for x in prior.paragraphs]
start=vals.index('References')+1;end=vals.index('Appendix A Internship Offer Letter')
for text in vals[start:end]:
    if text.strip():p(text,align=A.LEFT)

# Reference-style three-column contents with live page references.
t=table(['S.NO','HEADING','PAGE NO.'],[[n,re.sub(r'^\d+(?:\.\d+)*\s+', '', title).upper(),''] for n,title,mark,bold in entries],[0.65,5.25,0.9])
for row,(_,title,mark,bold) in zip(t.rows[1:],entries):
    field(row.cells[2].paragraphs[0],' PAGEREF '+mark+' \\h ')
    if bold:
        for c in row.cells:
            for x in c.paragraphs:
                for r in x.runs:r.bold=True
toc_anchor._p.addnext(t._tbl)
update=OxmlElement('w:updateFields');update.set(qn('w:val'),'true');doc.settings._element.append(update)
doc.core_properties.title='Web Development Industrial Training'
doc.core_properties.subject='Company Website Development and Enquiry Automation at Contrive System'
doc.core_properties.author='Abhishek Prajapati'
doc.core_properties.last_modified_by='Abhishek Prajapati'
for el in [doc._element,doc.styles.element]:
    for borders in list(el.iter(qn('w:pBdr'))):borders.getparent().remove(borders)
for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Caption']:
    rf=doc.styles[name].element.get_or_add_rPr().find(qn('w:rFonts'))
    for attr in list(rf.attrib):
        if 'theme' in attr.lower():del rf.attrib[attr]
    for attr in ['ascii','hAnsi','eastAsia','cs']:rf.set(qn('w:'+attr),'Times New Roman')
doc.save(FINAL)
print(FINAL)
print('Contents entries',len(entries),'screenshots',len(shots))
