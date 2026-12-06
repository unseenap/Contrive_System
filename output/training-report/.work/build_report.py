from pathlib import Path
from copy import deepcopy
import hashlib
import json
import re
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION_START
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "output/training-report"
WORK = OUT / ".work"
REFERENCE = Path("D:/Downloads/INDUSTRIAL TRAINING report.docx")
FINAL = OUT / "Abhishek_Prajapati_Industrial_Training_Report_Revised.docx"
source = Document(REFERENCE)
first_section = deepcopy(source.sections[0]._sectPr)
body_section = deepcopy(source.sections[1]._sectPr)
content = json.loads((WORK / "report-content.json").read_text(encoding="utf-8"))
doc = source
for child in list(doc._element.body):
    doc._element.body.remove(child)
doc._element.body.append(first_section)

# Retain the source university report's page frame and academic type system.
for name in ["Title", "Subtitle", "Caption"]:
    if name not in doc.styles:
        doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
for style in doc.styles:
    if style.type == WD_STYLE_TYPE.PARAGRAPH:
        style.font.name = "Calibri"
        style.font.color.rgb = RGBColor(0, 0, 0)
normal = doc.styles["Normal"]
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.15
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(9)
normal.paragraph_format.widow_control = True
for name, size in [("Title", 18), ("Heading 1", 15), ("Heading 2", 13), ("Heading 3", 12)]:
    s = doc.styles[name]
    s.font.size = Pt(size)
    s.font.bold = True
    s.font.underline = False
    s.paragraph_format.space_before = Pt(0 if name == "Title" else 12)
    s.paragraph_format.space_after = Pt(12)
    s.paragraph_format.keep_with_next = True
doc.styles["Caption"].font.size = Pt(10.5)
doc.styles["Caption"].font.italic = True
doc.styles["Caption"].paragraph_format.space_after = Pt(8)
doc.styles["Caption"].paragraph_format.keep_with_next = False

for name in ["TOC 1", "TOC 2"]:
    if name not in doc.styles:
        doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    doc.styles[name].font.name = "Calibri"
    doc.styles[name].font.size = Pt(12)
    doc.styles[name].font.color.rgb = RGBColor(0, 0, 0)

def clear_story(story):
    for p in list(story.paragraphs):
        p._element.getparent().remove(p._element)
    story.add_paragraph()

def field(paragraph, instruction, text=""):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    code = OxmlElement("w:instrText")
    code.set(qn("xml:space"), "preserve")
    code.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, code, separate])
    paragraph.add_run(text)
    paragraph.add_run()._r.append(end)

def number_section(section, fmt, start=1):
    pg = section._sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        section._sectPr.append(pg)
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), str(start))
    section.footer.is_linked_to_previous = False
    clear_story(section.footer)
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field(p, " PAGE ")
    for run in p.runs:
        run.font.size = Pt(10)

section = doc.sections[0]
section.different_first_page_header_footer = True
clear_story(section.header)
clear_story(section.first_page_header)
clear_story(section.first_page_footer)
number_section(section, "lowerRoman")

def para(text="", bold=False, align=None, style=None):
    p = doc.add_paragraph(style=style)
    p.add_run(text).bold = bold
    p.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    return p

def center(text, size=12, bold=False, after=10):
    p = para(text, bold, WD_ALIGN_PARAGRAPH.CENTER)
    p.paragraph_format.space_after = Pt(after)
    for run in p.runs:
        run.font.size = Pt(size)
    return p

def new_page(title=None):
    doc.add_page_break()
    if title:
        p = doc.add_paragraph(title, "Title")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

def small(text):
    p = para(text)
    for run in p.runs:
        run.font.size = Pt(10.5)
    return p

def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    width = doc.sections[-1].page_width - doc.sections[-1].left_margin - doc.sections[-1].right_margin
    widths = [int(width * .29), int(width * .71)] if len(headers) == 2 else [int(width / len(headers))] * len(headers)
    for cell, value, cell_width in zip(t.rows[0].cells, headers, widths):
        cell.width = cell_width
        cell.text = value
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "E7EDF4")
        cell._tc.get_or_add_tcPr().append(shading)
        for run in cell.paragraphs[0].runs:
            run.bold = True
    repeat = OxmlElement("w:tblHeader")
    t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for row in rows:
        cells = t.add_row().cells
        for cell, value, cell_width in zip(cells, row, widths):
            cell.width = cell_width
            cell.text = value
    for row in t.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pr = cell._tc.get_or_add_tcPr()
            margins = OxmlElement("w:tcMar")
            for side in ["top", "left", "bottom", "right"]:
                item = OxmlElement("w:" + side)
                item.set(qn("w:w"), "85")
                item.set(qn("w:type"), "dxa")
                margins.append(item)
            pr.append(margins)
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.05
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.space_before = Pt(3)
                for run in p.runs:
                    run.font.size = Pt(10.5)
    borders = OxmlElement("w:tblBorders")
    for side in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        item = OxmlElement("w:" + side)
        item.set(qn("w:val"), "single")
        item.set(qn("w:sz"), "5")
        item.set(qn("w:color"), "D9D9D9")
        borders.append(item)
    t._tbl.tblPr.append(borders)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t

def bookmark(paragraph, name, value):
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(value))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(value))
    paragraph._p.insert(0, start)
    paragraph._p.append(end)

def make_architecture():
    im = Image.new("RGB", (1500, 720), "white")
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype("C:/Windows/Fonts/calibri.ttf", 31)
    smallfont = ImageFont.truetype("C:/Windows/Fonts/calibri.ttf", 26)
    boxes = [
        (45, 70, 430, 205, "Content and templates", "Product data and layouts"),
        (555, 70, 940, 205, "Node.js build", "Paths and shared components"),
        (1065, 70, 1450, 205, "38 HTML pages", "Homepage and inner pages"),
        (1065, 415, 1450, 550, "Browser interface", "Search navigation and forms"),
        (555, 415, 940, 550, "Formspree endpoint", "Receives enquiry data"),
        (45, 415, 430, 550, "Submission feedback", "Success or error message"),
    ]
    for left, top, right, bottom, title, detail in boxes:
        draw.rounded_rectangle((left, top, right, bottom), 8, fill="#F2F4F7", outline="#8A939D", width=3)
        draw.text(((left+right)/2, top+36), title, anchor="mm", fill="black", font=font)
        draw.text(((left+right)/2, top+86), detail, anchor="mm", fill="#333333", font=smallfont)
    def arrow(x1,y1,x2,y2):
        draw.line((x1,y1,x2,y2),fill="#333333",width=4)
        if x2>x1: pts=[(x2,y2),(x2-17,y2-11),(x2-17,y2+11)]
        elif x2<x1: pts=[(x2,y2),(x2+17,y2-11),(x2+17,y2+11)]
        else: pts=[(x2,y2),(x2-11,y2-17),(x2+11,y2-17)]
        draw.polygon(pts,fill="#333333")
    for values in [(430,137,555,137),(940,137,1065,137),(1257,205,1257,415),(1065,482,940,482),(555,482,430,482)]:
        arrow(*values)
    im.save(WORK / "architecture.png")

make_architecture()

# Cover follows the reference's centered university cover and student block.
p = doc.add_paragraph("INDUSTRIAL TRAINING REPORT", "Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
center("Company Website Development and Enquiry Automation", 15, True, 15)
center("A report submitted for the academic evaluation of Industrial Training", 12, False, 8)
center("Bachelor of Technology in Computer Science and Engineering", 12, True, 16)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(str(WORK / "university-logo.jpg"), width=Inches(1.9))
center("GAUTAM BUDDHA UNIVERSITY", 14, True, 4)
center("Greater Noida Uttar Pradesh India", 11, False, 22)
center("Submitted by", 11, True, 3)
center("Abhishek Prajapati", 14, True, 3)
center("Roll Number 235UCS006", 12, False, 18)
center("Faculty Guide", 11, True, 3)
center("Dr. Rakesh Kumar", 12, True, 18)
center("Training Organisation", 11, True, 3)
center("Contrive System", 13, True, 4)
center("Full Stack Web Development Intern", 12, False, 4)
center("11 September 2026 to 10 November 2026", 12, False, 4)
center("2026", 12, True, 0)

new_page("CANDIDATE DECLARATION")
para("I, Abhishek Prajapati, Roll Number 235UCS006, a student of B.Tech Computer Science and Engineering at Gautam Buddha University, submit this industrial training report on Company Website Development and Enquiry Automation at Contrive System.")
para("The report describes the website project I worked on, the development decisions made, the checks carried out and the learning I gained. The internship period recorded in my offer letter and completion certificate is 11 September 2026 to 10 November 2026.")
para("I have acknowledged the use of documentation, external interface components, icons, generated visual assets and AI-assisted development tools where relevant. I have made an effort to distinguish implemented project features, verified results and future improvements.")
para("The attached internship certificate and offer letter are included as supporting records of the training.")
para("Abhishek Prajapati", True)
para("Roll Number 235UCS006")
para("Signature __________________________")
para("Date ______________________________")
para("Place _____________________________")

new_page("INTERNSHIP COMPLETION CERTIFICATE")
center("Contrive System", 13, True, 4)
center("Full Stack Web Development Internship", 12, False, 8)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(str(WORK / "certificate/page-1.png"), width=Inches(6.35))
para("Training period", True)
para("11 September 2026 to 10 November 2026")
para("Duration", True)
para("60 days")
para("Certificate issued on 20 November 2026 by Suraj, Owner, Contrive System.")

new_page("ACKNOWLEDGEMENT")
para("I would like to thank Contrive System for the opportunity to undertake industrial training as a Full Stack Web Development Intern. Working on a company website gave me a practical setting in which to apply the development concepts I had learned during my course.")
para("I am grateful to Suraj, Owner of Contrive System, for the training opportunity and for providing the business context for the website project. The requirement to present the company's panel range helped me understand how technical development decisions connect to the needs of a business.")
para("I would also like to thank my faculty guide, Dr. Rakesh Kumar, and the Department of Computer Science and Engineering at Gautam Buddha University for their academic support.")
para("I appreciate the documentation and open-source resources that helped me work through implementation questions. I used AI-assisted tools for coding and drafting support and reviewed their output against the project requirements.")
para("Finally, I thank my family and friends for their encouragement. Preparing this report gave me a chance to look back at the work, recognise what I had learned and identify the areas in which I still need more practice.")
para("Abhishek Prajapati", True)

new_page("ABSTRACT")
para("This report describes my work on the Contrive_System company website as part of my industrial training in Full Stack Web Development. My internship with Contrive System was recorded for 60 days, from 11 September 2026 to 10 November 2026.")
para("The project focuses on presenting an electrical control panel range through a responsive and maintainable website. The implemented site contains 38 pages, including 27 distinct product detail pages, a searchable product listing, a gallery, a printable catalogue, three articles and contact and quote destinations.")
para("The frontend uses HTML, CSS and JavaScript. A Node.js build process combines content, configuration and shared templates to generate the pages and calculate relative paths. The homepage includes a four-slide hero with synchronised text and images, category filters and motion controls. Desktop navigation responds to scrolling, while the phone layout uses a bottom navigation dock.")
para("The enquiry form sends five fields to a Formspree endpoint. It provides validation, loading, success and error feedback and guards against duplicate clicks while a request is in progress. A live integration test returned HTTP 200 with an accepted response. Confirmation of notification delivery remains an account-level check.")
para("The report explains the project architecture, design iterations, implementation work and verification methods. It also reflects on the use of AI-assisted tools and external components. The main learning was the importance of treating content, navigation, responsive behaviour and maintenance as connected parts of a website.")

new_page("LIST OF ABBREVIATIONS")
table(["Abbreviation", "Meaning"], [
    ["API", "Application Programming Interface"],
    ["CSS", "Cascading Style Sheets"],
    ["DNS", "Domain Name System"],
    ["DOM", "Document Object Model"],
    ["HTML", "Hypertext Markup Language"],
    ["HTTP", "Hypertext Transfer Protocol"],
    ["HTTPS", "Hypertext Transfer Protocol Secure"],
    ["JSON", "JavaScript Object Notation"],
    ["SEO", "Search Engine Optimisation"],
    ["SSL", "Secure Sockets Layer"],
    ["SVG", "Scalable Vector Graphics"],
    ["UI", "User Interface"],
    ["UX", "User Experience"],
    ["MCC", "Motor Control Center"],
    ["PCC", "Power Control Centre"],
    ["APFC", "Automatic Power Factor Correction"],
    ["VFD", "Variable Frequency Drive"],
    ["PLC", "Programmable Logic Controller"],
    ["HVAC", "Heating Ventilation and Air Conditioning"],
])

screenshot_figures = [
    ("home", "Desktop homepage and hero slider"),
    ("about", "About Us page"),
    ("products", "Product listing and search"),
    ("product-detail", "Motor Control Center product page"),
    ("gallery", "Equipment gallery"),
    ("catalogue", "Printable product catalogue"),
    ("blog", "Blog and planning articles"),
    ("contact", "Contact Us page"),
    ("quote", "Get a Quote enquiry form"),
    ("mobile-home", "Mobile homepage and bottom navigation"),
    ("mobile-menu", "Mobile product navigation panel"),
]
new_page("LIST OF FIGURES")
figure_entries = [("Figure 1 Website build and enquiry flow", "fig_architecture"), ("Figure 2 Project source and generated output folders", "fig_folders")]
figure_entries += [(f"Figure {i} {label}", "shot_" + slug.replace("-", "_")) for i, (slug, label) in enumerate(screenshot_figures, 3)]
for text, name in figure_entries:
    p = para(text + "    ")
    p.paragraph_format.space_after = Pt(7)
    field(p, " PAGEREF " + name + " \\h ", " ")
para("Supporting documents", True)
para("The internship completion certificate is reproduced in the preliminary pages. The internship offer letter is included in Appendix A.")

new_page("TABLE OF CONTENTS")
p = doc.add_paragraph()
field(p, ' TOC \\o "1-1" \\h \\z \\u ', "Contents")

# Start the report body with Arabic page numbering, matching the sample.
sec = doc.add_section(WD_SECTION_START.NEW_PAGE)
for attr in ["page_width", "page_height", "left_margin", "right_margin", "top_margin", "bottom_margin", "header_distance", "footer_distance"]:
    value = getattr(Document(REFERENCE).sections[1], attr)
    setattr(sec, attr, value)
sec.different_first_page_header_footer = False
sec.header.is_linked_to_previous = False
clear_story(sec.header)
number_section(sec, "decimal")
figure_id = 100
for i, page in enumerate(content):
    if i:
        doc.add_page_break()
    if page.get("chapter"):
        doc.add_paragraph(page["chapter"], "Heading 1")
    doc.add_paragraph(page["heading"], "Heading 2")
    for text in page["paragraphs"]:
        para(text)
    if "table" in page:
        table(page["table"]["headers"], page["table"]["rows"])
    if page.get("figure") == "architecture":
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(WORK / "architecture.png"), width=Inches(6.4))
        caption = doc.add_paragraph(page["caption"], "Caption")
        bookmark(caption, "fig_architecture", figure_id)
        figure_id += 1
    if page.get("figure") == "folders":
        tree = [
            "Contrive_System/",
            "  index.html                 Generated homepage",
            "  pages/products/            Product pages",
            "  pages/blog/                Blog pages",
            "  assets/css/                Styles",
            "  assets/js/                 Browser interactions",
            "  assets/images/             Visual assets",
            "  assets/icons/              SVG icons and licence",
            "  src/content/               Product and company content",
            "  src/config/                Page and path configuration",
            "  src/templates/             Shared and page layouts",
            "  scripts/build.mjs          Build entry point",
            "  README.md                  Project guide",
        ]
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run("\n".join(tree))
        r.font.name = "Consolas"
        r.font.size = Pt(9.5)
        caption = doc.add_paragraph(page["caption"], "Caption")
        bookmark(caption, "fig_folders", figure_id)
        figure_id += 1

    if i == 11:
        for group_index, ids in enumerate([(0, 1), (2, 3), (4, 5), (6, 7), (8,), (9, 10)]):
            doc.add_page_break()
            doc.add_paragraph("Website screenshots" if group_index == 0 else "Website screenshots continued", "Heading 2")
            descriptions = [
                "The homepage introduces the panel range through an image-led slider. The About Us page explains the company focus and the applications served.",
                "The product listing helps visitors find a panel by name. The detail page then explains its application and provides a route to an enquiry.",
                "The gallery presents equipment images, while the catalogue brings the product range into a printable reference.",
                "The blog offers introductory planning articles. The Contact page directs visitors towards a discussion of their panel requirements.",
                "The quote page collects contact details and project requirements through the Formspree integration. The screenshot shows the form before submission.",
                "On a phone, the main shortcuts move to the bottom dock. Products opens a scrollable panel so the full range remains accessible on the smaller screen.",
            ]
            para(descriptions[group_index])
            if group_index == 0:
                p = para("Captured from www.contrivesystem.com on 27 November 2026.")
                for r in p.runs: r.font.size = Pt(10)
            if group_index == 5:
                t = doc.add_table(rows=1, cols=2)
                t.autofit = False
                for col, idx in enumerate(ids):
                    slug, label = screenshot_figures[idx]
                    cell = t.cell(0, col)
                    p = cell.paragraphs[0]
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.add_run().add_picture(str(WORK / "screenshots" / (slug + ".jpg")), height=Inches(5.7))
                    p = cell.add_paragraph(f"Figure {idx+3} {label}", "Caption")
                    bookmark(p, "shot_" + slug.replace("-", "_"), 200 + idx)
            else:
                for idx in ids:
                    slug, label = screenshot_figures[idx]
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.keep_with_next = True
                    p.add_run().add_picture(str(WORK / "screenshots" / (slug + ".jpg")), width=Inches(6.55))
                    p = doc.add_paragraph(f"Figure {idx+3} {label}", "Caption")
                    bookmark(p, "shot_" + slug.replace("-", "_"), 200 + idx)
                    p.paragraph_format.space_after = Pt(15)

doc.add_page_break()
doc.add_paragraph("References", "Heading 1")
references = [
    ("Contrive System. Internship Offer Letter. Reference CS/HR/INT/2026/001. Issued 06 September 2026.", ""),
    ("Contrive System. Certificate of Internship for Abhishek Prajapati. Issued 20 November 2026.", ""),
    ("Contrive_System project repository. Content modules, templates, browser scripts, styles and README.", ""),
    ("MDN Web Docs. Structuring content with HTML.", "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content"),
    ("MDN Web Docs. Responsive web design.", "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design"),
    ("Node.js documentation. File system.", "https://nodejs.org/api/fs.html"),
    ("Formspree documentation. Submit forms with JavaScript AJAX.", "https://help.formspree.io/articles/building-your-form/submit-forms-with-javascript-ajax/"),
    ("Tabler Icons. SVG icon collection and MIT licence.", "https://github.com/tabler/tabler-icons"),
    ("Uiverse. Interface components adapted for navigation and buttons. Contributors include SelfMadeSystem, eslam-hany and doniaskima.", "https://uiverse.io/"),
]
for i, (text, url) in enumerate(references, 1):
    p = para(str(i) + ". " + text, align=WD_ALIGN_PARAGRAPH.LEFT)
    if url:
        r = p.add_run("\n" + url)
        r.font.size = Pt(9.5)

doc.add_page_break()
doc.add_paragraph("Appendix A Internship Offer Letter", "Heading 1")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(str(WORK / "offer/page-1.png"), width=Inches(5.65))

settings = doc.settings._element
update = settings.find(qn("w:updateFields"))
if update is None:
    update = OxmlElement("w:updateFields")
    settings.append(update)
update.set(qn("w:val"), "true")
doc.core_properties.title = "Industrial Training Report on Company Website Development and Enquiry Automation"
doc.core_properties.subject = "Full Stack Web Development Internship at Contrive System"
doc.core_properties.author = "Abhishek Prajapati"
doc.core_properties.last_modified_by = "Abhishek Prajapati"
doc.core_properties.keywords = "industrial training, web development, Contrive System"
doc.core_properties.comments = ""
# Remove source screenshots and images no longer referenced by the rewritten report.
document_xml = doc._element.xml
for rid, relationship in list(doc.part.rels.items()):
    if relationship.reltype.endswith("/image") and rid not in document_xml:
        doc.part.drop_rel(rid)
doc.save(FINAL)
print(FINAL)
print("Body pages", len(content), "words", sum(len(p.split()) for page in content for p in page["paragraphs"]))

meta = json.loads((WORK / "reference-metadata.json").read_text())
contract = f"""# Training report reference contract

Reference {meta['reference']}
SHA256 {meta['sha256']}
Reference render {WORK / 'reference-render'}
Reference length {meta['pages']} pages with two A4 sections.

The new report follows the source university cover, preliminary pages, seven-chapter structure, Calibri type system, academic page frame, Roman preliminary numbering and Arabic body numbering. The retained reference is unchanged. Its university emblem is retained because the user confirmed the same institution.

All student, supervisor, internship and project content is an editable slot. Replace the sample student's identity and Python project subject throughout the body, tables, headings, contents and figure list. Remove the sample's project screenshots and sample-specific signatures. Use the supplied internship certificate and offer letter as intact supporting images. Do not manufacture a faculty certificate or signature.

Front matter uses the reference's first section geometry. Body margins follow its second section. Body text uses 12 point Calibri with 1.15 spacing. Titles and headings are black. Source formatting is regularised for readable paragraph flow, deliberate page breaks, accessible heading styles and legible tables. No unrelated sample project content is retained.

User details are Abhishek Prajapati, 235UCS006, B.Tech CSE, Gautam Buddha University, faculty guide Dr. Rakesh Kumar. Internship title and dates follow the supplied records. Current project implementation is described without inventing deployment account details, measured performance, meetings or a daily log. AI assistance is acknowledged.

The final file must render without clipping or unwanted blank pages. Update contents and page references through Word. Verify every rendered page, all identity fields and the absence of the sample student's name and projects.
"""
(WORK / "artifact.md").write_text(contract, encoding="utf-8")

