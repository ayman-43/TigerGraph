import os

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether, NextPageTemplate, PageTemplate, Paragraph, Spacer, Table, TableStyle
)

PAGE_WIDTH, PAGE_HEIGHT = A4

PDF_FILENAME = 'GraphSentinel_Synopsis.pdf'
LOGO_PATH = 'sgbit_logo.jpeg'

MARGIN_X = 54
CONTENT_W = PAGE_WIDTH - 2 * MARGIN_X
MARGIN_B = 54

INK = colors.HexColor("#111111")
NAVY = colors.HexColor("#1F3864")
RULE = colors.HexColor("#7F7F7F")
GRID = colors.HexColor("#A6A6A6")
HEAD_FILL = colors.HexColor("#D9E2F3")
ZEBRA = colors.HexColor("#F5F7FB")


def register_fonts():
    """Use Times New Roman from Windows when present; fall back to the built-in Times."""
    font_dir = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')
    files = {'TNR': 'times.ttf', 'TNR-Bold': 'timesbd.ttf', 'TNR-Italic': 'timesi.ttf', 'TNR-BoldItalic': 'timesbi.ttf'}
    if all(os.path.exists(os.path.join(font_dir, f)) for f in files.values()):
        for name, f in files.items():
            pdfmetrics.registerFont(TTFont(name, os.path.join(font_dir, f)))
        pdfmetrics.registerFontFamily('TNR', normal='TNR', bold='TNR-Bold', italic='TNR-Italic', boldItalic='TNR-BoldItalic')
        return 'TNR', 'TNR-Bold', 'TNR-Italic', 'TNR-BoldItalic'
    return 'Times-Roman', 'Times-Bold', 'Times-Italic', 'Times-BoldItalic'


SERIF, SERIF_B, SERIF_I, SERIF_BI = register_fonts()


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_letterhead(self):
        if os.path.exists(LOGO_PATH):
            self.drawImage(LOGO_PATH, 30, PAGE_HEIGHT - 82, width=80, height=80, preserveAspectRatio=True, mask='auto')

        self.setFillColor(colors.black)
        self.setFont(SERIF_BI, 7.5)
        self.drawString(30, PAGE_HEIGHT - 92, "An ISO 21001:2018")
        self.drawString(30, PAGE_HEIGHT - 101, "certified institution")

        self.setFont("Helvetica-Bold", 8.5)
        self.drawString(125, PAGE_HEIGHT - 22, "S. S. Education Trust’s CET Code: E-175 (UG)/T-942 (PG)")
        self.setFont("Helvetica-Bold", 14)
        self.drawString(125, PAGE_HEIGHT - 39, "S. G. BALEKUNDRI INSTITUTE OF TECHNOLOGY")
        self.setFont("Helvetica-Bold", 9.5)
        self.drawString(125, PAGE_HEIGHT - 52, "Shivabasavanagar, Belagavi- 590 010, Karnataka- India")
        self.setFont("Helvetica", 8.5)
        self.drawString(125, PAGE_HEIGHT - 64, "Office: 0831-2407172, 2554559    Fax: 0831-2407152    Website: www.sgbit.edu.in")
        self.setFont("Helvetica", 7.5)
        self.drawString(125, PAGE_HEIGHT - 75, "• Approved by AICTE New Delhi      • Recognised by Govt. of Karnataka      • Affiliated to V T U, Belagavi")

        self.setStrokeColor(colors.black)
        self.setLineWidth(0.8)
        self.line(30, PAGE_HEIGHT - 82, PAGE_WIDTH - 30, PAGE_HEIGHT - 82)

        self.setFont(SERIF_B, 11)
        self.drawString(125, PAGE_HEIGHT - 97, "Department of Artificial Intelligence and Data Science")
        self.setLineWidth(0.6)
        self.line(418, PAGE_HEIGHT - 82, 418, PAGE_HEIGHT - 106)
        self.setFont(SERIF, 8.5)
        self.drawString(424, PAGE_HEIGHT - 92, "Email : ")
        self.setFillColor(colors.HexColor("#0000FF"))
        self.drawString(455, PAGE_HEIGHT - 92, "hod-aids@sgbit.edu.in")
        self.setFillColor(colors.black)
        self.drawString(424, PAGE_HEIGHT - 102, "Dept. Extn.:518")

        # Double rule closes the letterhead
        self.setLineWidth(1.2)
        self.line(30, PAGE_HEIGHT - 106, PAGE_WIDTH - 30, PAGE_HEIGHT - 106)
        self.setLineWidth(0.4)
        self.line(30, PAGE_HEIGHT - 109, PAGE_WIDTH - 30, PAGE_HEIGHT - 109)

    def draw_page_decorations(self, page_count):
        self.saveState()

        if self._pageNumber == 1:
            self.draw_letterhead()
        else:
            self.setFont(SERIF_I, 9)
            self.setFillColor(colors.HexColor("#404040"))
            self.drawString(MARGIN_X, PAGE_HEIGHT - 36, "GraphSentinel: AI-Powered Fraud Investigation System")
            self.drawRightString(PAGE_WIDTH - MARGIN_X, PAGE_HEIGHT - 36, "Project Synopsis")
            self.setStrokeColor(RULE)
            self.setLineWidth(0.5)
            self.line(MARGIN_X, PAGE_HEIGHT - 41, PAGE_WIDTH - MARGIN_X, PAGE_HEIGHT - 41)

        self.setStrokeColor(RULE)
        self.setLineWidth(0.5)
        self.line(MARGIN_X, 40, PAGE_WIDTH - MARGIN_X, 40)
        self.setFont(SERIF, 9)
        self.setFillColor(colors.HexColor("#404040"))
        self.drawString(MARGIN_X, 28, "Dept. of AI & DS, SGBIT, Belagavi")
        self.drawRightString(PAGE_WIDTH - MARGIN_X, 28, f"Page {self._pageNumber} of {page_count}")

        self.restoreState()


def make_styles():
    s = {}
    s['doc_title'] = ParagraphStyle('DocTitle', fontName=SERIF_B, fontSize=16, leading=20, alignment=TA_CENTER,
                                    textColor=INK, spaceBefore=4, spaceAfter=2)
    s['doc_sub'] = ParagraphStyle('DocSub', fontName=SERIF_I, fontSize=10.5, leading=13, alignment=TA_CENTER,
                                  textColor=colors.HexColor("#404040"), spaceAfter=8)
    s['proj_title'] = ParagraphStyle('ProjTitle', fontName=SERIF_B, fontSize=14, leading=18, alignment=TA_CENTER,
                                     textColor=NAVY)
    s['h2'] = ParagraphStyle('H2', fontName=SERIF_B, fontSize=12.5, leading=15, textColor=NAVY,
                             spaceBefore=12, spaceAfter=2, keepWithNext=True)
    s['h3'] = ParagraphStyle('H3', fontName=SERIF_B, fontSize=11, leading=14, textColor=INK,
                             spaceBefore=8, spaceAfter=4, keepWithNext=True)
    s['body'] = ParagraphStyle('Body', fontName=SERIF, fontSize=11, leading=15, alignment=TA_JUSTIFY,
                               textColor=INK, spaceAfter=6)
    s['lead'] = ParagraphStyle('Lead', parent=s['body'], fontName=SERIF_B, spaceBefore=2, spaceAfter=3, keepWithNext=True)
    s['bullet'] = ParagraphStyle('Bullet', parent=s['body'], leftIndent=18, bulletIndent=2, bulletFontName=SERIF,
                                 bulletFontSize=11, spaceAfter=3)
    s['sub_bullet'] = ParagraphStyle('SubBullet', parent=s['bullet'], leftIndent=36, bulletIndent=22, spaceAfter=2)
    s['caption'] = ParagraphStyle('Caption', fontName=SERIF_B, fontSize=9.5, leading=12, alignment=TA_CENTER,
                                  textColor=INK, spaceBefore=4, spaceAfter=4, keepWithNext=True)
    s['fig_caption'] = ParagraphStyle('FigCaption', parent=s['caption'], spaceBefore=2, spaceAfter=8, keepWithNext=False)
    s['th'] = ParagraphStyle('TH', fontName=SERIF_B, fontSize=10, leading=12, textColor=INK)
    s['td'] = ParagraphStyle('TD', fontName=SERIF, fontSize=10, leading=12.5, textColor=INK)
    s['td_b'] = ParagraphStyle('TDB', parent=s['td'], fontName=SERIF_B)
    s['td_c'] = ParagraphStyle('TDC', parent=s['td'], alignment=TA_CENTER)
    s['td_code'] = ParagraphStyle('TDCode', parent=s['td'], fontName='Courier-Bold', fontSize=9, leading=12)
    return s


def h2(text, s):
    """Section heading with a thin rule beneath it."""
    rule = Table([['']], colWidths=[CONTENT_W], rowHeights=[1])
    rule.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, -1), 0.8, NAVY),
                              ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
    return KeepTogether([Paragraph(text, s['h2']), rule, Spacer(1, 6)])


def data_table(rows, col_widths, s, bold_first_col=True, center_cols=(), code_first_col=False, caption=None):
    """Formal grid table: tinted header row, light zebra body. The caption rides in an unruled first row so it
    stays with the table, and caption + header repeat when the table splits across pages."""
    body = [[Paragraph(caption or '', s['caption'])] + [''] * (len(rows[0]) - 1),
            [Paragraph(c, s['th']) for c in rows[0]]]
    for row in rows[1:]:
        cells = []
        for i, c in enumerate(row):
            if i in center_cols:
                style = s['td_c']
            elif i == 0 and code_first_col:
                style = s['td_code']
            elif i == 0 and bold_first_col:
                style = s['td_b']
            else:
                style = s['td']
            cells.append(Paragraph(c, style))
        body.append(cells)
    t = Table(body, colWidths=col_widths, repeatRows=2, hAlign='CENTER')
    t.setStyle(TableStyle([
        ('SPAN', (0, 0), (-1, 0)),
        ('BACKGROUND', (0, 1), (-1, 1), HEAD_FILL),
        ('ROWBACKGROUNDS', (0, 2), (-1, -1), [colors.white, ZEBRA]),
        ('BOX', (0, 1), (-1, -1), 0.8, INK),
        ('LINEBELOW', (0, 1), (-1, 1), 0.8, INK),
        ('INNERGRID', (0, 1), (-1, -1), 0.4, GRID),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 1), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 0),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 2),
    ]))
    return t


def captioned_table(caption, table, s):
    table._cellvalues[0][0] = Paragraph(caption, s['caption'])
    return [table, Spacer(1, 8)]


def pipeline_figure():
    """Fig. 1 — the seven-stage investigation pipeline drawn as connected boxes."""
    stages = [("Trigger", ""), ("Graph", "Retrieval"), ("Evidence", "Ledger"), ("Risk &", "Confidence"),
              ("Policy", "Engine"), ("Human", "Approval"), ("Case", "Writeback")]
    n = len(stages)
    gap = 14
    box_w = (CONTENT_W - gap * (n - 1)) / n
    box_h = 40
    height = box_h + 22
    d = Drawing(CONTENT_W, height)
    y = 14
    for i, (l1, l2) in enumerate(stages):
        x = i * (box_w + gap)
        highlight = i in (4, 5)  # policy and human gate are the control points
        d.add(Rect(x, y, box_w, box_h, rx=4, ry=4, strokeColor=NAVY, strokeWidth=0.9,
                   fillColor=HEAD_FILL if highlight else colors.white))
        cx = x + box_w / 2
        if l2:
            d.add(String(cx, y + box_h / 2 + 2, l1, fontName=SERIF_B, fontSize=9, textAnchor='middle', fillColor=INK))
            d.add(String(cx, y + box_h / 2 - 9, l2, fontName=SERIF_B, fontSize=9, textAnchor='middle', fillColor=INK))
        else:
            d.add(String(cx, y + box_h / 2 - 3, l1, fontName=SERIF_B, fontSize=9, textAnchor='middle', fillColor=INK))
        d.add(String(cx, y + box_h + 4, f"{i + 1}", fontName=SERIF_I, fontSize=8, textAnchor='middle',
                     fillColor=colors.HexColor("#595959")))
        if i < n - 1:
            ax0, ax1, ay = x + box_w + 1.5, x + box_w + gap - 1.5, y + box_h / 2
            d.add(Line(ax0, ay, ax1 - 3, ay, strokeColor=NAVY, strokeWidth=0.9))
            d.add(Polygon([ax1, ay, ax1 - 4, ay + 2.5, ax1 - 4, ay - 2.5], fillColor=NAVY, strokeColor=NAVY, strokeWidth=0.1))
    d.add(String(CONTENT_W / 2, 1, "Shaded stages are the deterministic control points; no LLM executes a banking action.",
                 fontName=SERIF_I, fontSize=8.5, textAnchor='middle', fillColor=colors.HexColor("#404040")))
    return d


def build_pdf():
    frame_p1 = Frame(MARGIN_X, MARGIN_B, CONTENT_W, PAGE_HEIGHT - 122 - MARGIN_B, id='p1_frame',
                     topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0)
    frame_later = Frame(MARGIN_X, MARGIN_B, CONTENT_W, PAGE_HEIGHT - 56 - MARGIN_B, id='later_frame',
                        topPadding=0, bottomPadding=0, leftPadding=0, rightPadding=0)

    doc = BaseDocTemplate(PDF_FILENAME, pagesize=A4,
                          title="GraphSentinel: AI-Powered Fraud Investigation System — Project Synopsis",
                          author="Ayman Dehalvi, Hamdan Khan Pathan, Izhar Bagewadi, Mohammed Asif",
                          subject="Project Synopsis — Dept. of Artificial Intelligence and Data Science, SGBIT",
                          creator="GraphSentinel")
    doc.addPageTemplates([PageTemplate(id='FirstPage', frames=[frame_p1]),
                          PageTemplate(id='LaterPage', frames=[frame_later])])

    s = make_styles()
    story = [NextPageTemplate('LaterPage')]

    # Title block
    story.append(Paragraph("PROJECT SYNOPSIS", s['doc_title']))
    story.append(Paragraph("Department of Artificial Intelligence and Data Science", s['doc_sub']))

    title_box = Table([[Paragraph("GraphSentinel: AI-Powered Fraud Investigation System", s['proj_title'])]],
                      colWidths=[CONTENT_W])
    title_box.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 1, NAVY),
                                   ('BACKGROUND', (0, 0), (-1, -1), ZEBRA),
                                   ('TOPPADDING', (0, 0), (-1, -1), 9), ('BOTTOMPADDING', (0, 0), (-1, -1), 10)]))

    # 1. Title
    story.append(h2("1. Title of the Project", s))
    story.append(title_box)
    story.append(Spacer(1, 4))

    # 2. Team
    story.append(h2("2. Team Members", s))
    team = [
        ["Sl. No.", "Name of the Student", "USN"],
        ["1", "Ayman Dehalvi", "2BU24AD020"],
        ["2", "Hamdan Khan Pathan", "2BU24AD031"],
        ["3", "Izhar Bagewadi", "2BU24AD035"],
        ["4", "Mohammed Asif", "2BU25AD405"],
    ]
    team_table = data_table(team, [60, 260, CONTENT_W - 320], s, bold_first_col=False, center_cols=(0, 2))
    story += captioned_table("Table 1: Project team", team_table, s)

    # 3. Problem statement
    story.append(h2("3. Problem Statement and Objectives", s))
    story.append(Paragraph(
        "Financial fraud is one of the most significant and fastest-growing challenges in the banking and digital "
        "payments ecosystem. Traditional rule-based fraud detection systems generate large volumes of false positives "
        "and fail to detect sophisticated, coordinated fraud patterns that span multiple accounts, devices, and "
        "geographic regions.", s['body']))
    story.append(Paragraph("3.1 Problem Statement", s['h3']))
    story.append(Paragraph(
        "A machine learning model can flag a suspicious transaction, but it cannot explain <i>why</i> it is suspicious, "
        "<i>who else</i> might be involved, or <i>what action</i> should be taken &mdash; especially when fraud rings span "
        "multiple customers sharing device fingerprints, email domains, or billing regions.", s['body']))
    story.append(Paragraph("3.2 Objectives", s['h3']))
    objectives = [
        "To build an evidence-driven fraud investigation system that goes beyond a single model score and uncovers "
        "connected fraud patterns using graph relationships.",
        "To use TigerGraph as the graph database to model and traverse relationships between customers, cards, "
        "transactions, devices, and email domains.",
        "To implement a bounded, agentic investigation pipeline that gathers structured evidence, records uncertainty, "
        "and proposes policy-compliant next actions.",
        "To provide a deterministic policy engine that routes investigative actions (e.g., Block Card, File SAR Report) "
        "to the appropriate human approval tier, without allowing an LLM to execute banking actions autonomously.",
        "To develop an analyst-facing interface that enables human oversight, evidence review, and case-based "
        "decision making.",
    ]
    for i, o in enumerate(objectives, 1):
        story.append(Paragraph(o, s['bullet'], bulletText=f"{i}."))

    # 4. Methodology
    story.append(h2("4. Methodology and Technology", s))
    story.append(Paragraph("4.1 System Architecture", s['h3']))
    story.append(Paragraph(
        "GraphSentinel follows a bounded state-machine investigation pipeline. A flagged transaction moves through "
        "seven sequential stages, shown in Fig. 1, before any action is taken.", s['body']))
    story.append(KeepTogether([Spacer(1, 4), pipeline_figure(),
                               Paragraph("Fig. 1: GraphSentinel investigation pipeline", s['fig_caption'])]))
    stages = [
        ("Trigger", "A flagged transaction ID is received as input to begin the investigation."),
        ("Graph Retrieval", "Installed GSQL queries are executed on TigerGraph to fetch transaction context, customer "
                            "history, device neighbours, and prior cases."),
        ("Evidence Ledger", "All retrieved facts are recorded as structured evidence items with their source, query "
                            "reference, and real entity IDs."),
        ("Risk and Uncertainty Assessment", "Risk probability (suspiciousness) and evidence confidence (completeness) "
                                            "are computed as transparent heuristics."),
        ("Deterministic Policy Engine", "Proposed actions are classified and routed to an approval tier:"),
        ("Human Approval Gate", "An analyst reviews the evidence and approves or rejects the proposed action."),
        ("Case Writeback", "The complete investigation (case vertex, evidence vertices, entity links) is persisted back "
                           "to TigerGraph and SQLite for future reference."),
    ]
    tiers = [
        "<b>Auto</b> &mdash; low-risk actions",
        "<b>L1 (human review)</b> &mdash; transaction declines and card blocks up to $2,500",
        "<b>L2 (senior analyst)</b> &mdash; large blocks, all-card blocks, and SAR filing",
    ]
    for i, (name, desc) in enumerate(stages, 1):
        story.append(Paragraph(f"<b>{name}</b> &mdash; {desc}", s['bullet'], bulletText=f"{i}."))
        if name == "Deterministic Policy Engine":
            for t in tiers:
                story.append(Paragraph(t, s['sub_bullet'], bulletText="–"))

    story.append(Paragraph("4.2 Technology Stack", s['h3']))
    tech = [
        ["Category", "Technology / Tool", "Purpose"],
        ["Graph Database", "TigerGraph (Savanna / Community Edition)", "Core graph storage and traversal"],
        ["Query Language", "GSQL", "Bounded multi-hop graph queries"],
        ["Backend Framework", "Python 3.11+, FastAPI", "Investigation engine and REST API"],
        ["AI / LLM (Optional)", "OpenAI GPT", "Cited evidence summarisation only"],
        ["Offline Index", "DuckDB", "Local CSV-based reproducible benchmark"],
        ["Case Persistence", "SQLite", "Investigation case history and progression"],
        ["Data Validation", "Pydantic", "Input models and contract enforcement"],
        ["Frontend / UI", "HTML, CSS, JavaScript", "Analyst investigation dashboard"],
        ["Containerisation", "Docker", "Portable deployment environment"],
        ["Deployment", "Render.com, GitHub Pages", "Cloud hosting and benchmark preview"],
        ["Testing", "pytest", "Contract, policy, and API test suite"],
    ]
    story += captioned_table("Table 2: Technology stack", data_table(tech, [115, 185, CONTENT_W - 300], s), s)

    story.append(Paragraph("4.3 Graph Schema", s['h3']))
    story.append(Paragraph(
        "The fraud domain is modelled as a property graph of nine vertex types (Table 3) connected by twelve directed "
        "edge types (Table 4).", s['body']))
    vertices = [
        ["Vertex Type", "Description"],
        ["Customer", "Bank customer with identity attributes"],
        ["Card", "Payment card owned by a customer"],
        ["Transaction", "Financial transaction record"],
        ["DeviceProfile", "Stable hash of device fingerprint attributes"],
        ["EmailDomain", "Email domain used in a transaction"],
        ["BillingRegion", "Geographic billing region of a transaction"],
        ["ClosedCase", "Historical closed fraud case from past records"],
        ["InvestigationCase", "Active or completed investigation case"],
        ["CaseEvidence", "Structured evidence item linked to an investigation"],
    ]
    story += captioned_table("Table 3: Vertex types", data_table(vertices, [140, CONTENT_W - 140], s), s)

    edges = [
        ["Edge", "From", "To", "Meaning"],
        ["OWNS", "Customer", "Card", "Customer owns a payment card"],
        ["MADE", "Customer", "Transaction", "Customer made a transaction"],
        ["CARD_TX", "Card", "Transaction", "Card was used in a transaction"],
        ["FROM_DEVICE", "Transaction", "DeviceProfile", "Transaction originated from a device"],
        ["PURCHASER_EMAIL", "Transaction", "EmailDomain", "Purchaser email domain used"],
        ["RECIPIENT_EMAIL", "Transaction", "EmailDomain", "Recipient email domain used"],
        ["BILLED_IN", "Transaction", "BillingRegion", "Transaction billed in a region"],
        ["CLOSED_CUSTOMER", "ClosedCase", "Customer", "Closed case linked to a customer"],
        ["CLOSED_CARD", "ClosedCase", "Card", "Closed case linked to a card"],
        ["CLOSED_TX", "ClosedCase", "Transaction", "Closed case linked to a transaction"],
        ["CASE_TX", "InvestigationCase", "Transaction", "Investigation triggered by a transaction"],
        ["CASE_EVIDENCE", "InvestigationCase", "CaseEvidence", "Evidence item recorded for an investigation"],
    ]
    story += captioned_table("Table 4: Edge types (relationships)",
                             data_table(edges, [120, 100, 90, CONTENT_W - 310], s, code_first_col=True), s)

    story.append(Paragraph("4.4 Investigation State Machine", s['h3']))
    states = [
        ["Step", "State", "Description"],
        ["1", "Trigger", "Receive flagged transaction ID"],
        ["2", "TransactionContext", "Fetch customer, device profile, and peer transactions"],
        ["3", "CustomerWindow", "Retrieve velocity, amount patterns, and regional baseline"],
        ["4", "ProfileNeighbors", "Identify customers sharing the same device fingerprint"],
        ["5", "CaseMemory", "Retrieve prior closed cases for the customer or card"],
        ["6", "PatternEvidence", "Aggregate fraud motifs: velocity, shared device, cross-region"],
        ["7", "RiskAndConfidence", "Compute risk probability and evidence confidence heuristics"],
        ["8", "EvidenceRequest", "Request external confirmation when confidence is insufficient"],
        ["9", "Reassessment", "Update risk and action proposal after new evidence arrives"],
        ["10", "PolicyGate", "Route action to auto, L1 (human), or L2 (senior analyst)"],
        ["11", "CaseWrite", "Persist investigation case, evidence, and entity links to graph and DB"],
    ]
    states = states[:1] + [[n, f"<b>{name}</b>", desc] for n, name, desc in states[1:]]
    state_table = data_table(states, [40, 130, CONTENT_W - 170], s, bold_first_col=False, center_cols=(0,))
    story += captioned_table("Table 5: Investigation states", state_table, s)

    story.append(Paragraph("4.5 Installed GSQL Queries", s['h3']))
    story.append(Paragraph(
        "Five bounded graph-traversal queries are installed on TigerGraph to power the investigation.", s['body']))
    gsql = [
        ["Query Name", "Graph Operation", "Purpose"],
        ["hh_transaction_context", "Transaction → Customer → prior transactions;<br/>Transaction → DeviceProfile → peer "
                                   "transactions", "Separates isolated alerts from neighbourhood evidence"],
        ["hh_customer_window", "Customer → transactions within time bounds", "Detects velocity, amount repetition, and "
                                                                            "region baseline"],
        ["hh_profile_neighbors", "DeviceProfile → transactions → customer groups", "Identifies shared-origin motifs and "
                                                                                  "fraud rings"],
        ["hh_prior_cases", "Customer → closed cases and written investigations", "Retrieves historical outcomes before "
                                                                                "the current trigger"],
        ["hh_case_transactions", "ClosedCase → involved transactions", "Makes historical case evidence inspectable"],
    ]
    story += captioned_table("Table 6: Installed GSQL queries",
                             data_table(gsql, [140, 185, CONTENT_W - 325], s, code_first_col=True), s)

    story.append(Paragraph("4.6 Dataset", s['h3']))
    dataset = [
        ["Attribute", "Details"],
        ["Source", "HHGOA IEEE Dataset"],
        ["Transactions", "590,742 transaction records"],
        ["Identity Rows", "144,432 customer identity records"],
        ["Closed Cases", "5,565 historical closed fraud cases"],
        ["Benchmark Cases", "20 trigger cases (HHG-001 to HHG-020)"],
    ]
    story += captioned_table("Table 7: Dataset summary", data_table(dataset, [140, CONTENT_W - 140], s), s)

    story.append(Paragraph("4.7 Key Design Principles", s['h3']))
    principles = [
        ("No hallucinated graph edges", "The LLM cannot invent relationships; every graph edge comes from verified "
                                        "source data."),
        ("Evidence-first decisions", "Every proposed action is backed by cited entity IDs and specific query references."),
        ("Human-in-the-loop", "All high-risk actions require explicit analyst approval before execution."),
        ("Reproducibility", "All 20 benchmark answers are fully reproducible from the supplied CSV dataset."),
        ("Transparency", "Risk scores and confidence values are clearly labelled as heuristics, not statistically "
                         "calibrated ground truth."),
    ]
    for name, desc in principles:
        story.append(Paragraph(f"<b>{name}</b> &mdash; {desc}", s['bullet'], bulletText="•"))


    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated {PDF_FILENAME}")


if __name__ == '__main__':
    build_pdf()
