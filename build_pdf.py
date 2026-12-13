"""Build question-bank.pdf. Run: python3 build_pdf.py"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.platypus.flowables import HRFlowable

INK, RULE = HexColor("#1a1a1a"), HexColor("#c9ccd1")

SECTIONS = [
    ("Opening", [
        "Walk me through your background and how you got here.",
        "Why presales solutions engineering, why Boomi, and why leave Varonis now?",
        "What are your strongest traits, and where are you still growing?",
    ]),
    ("Your work", [
        "Walk me through your Boomi presales build, from account pick to readout. What does it prove you can do?",
        "Tell me about a design decision in one of your builds. What were the options, and why did you choose that one?",
        "Tell me about a time you built an integration between two systems from start to finish.",
    ]),
    ("Technical experience", [
        "Tell me about your experience with APIs and web services. Walk me through one you built or called.",
        "Tell me about a time you secured, published or managed an API.",
        "Tell me about your experience with enterprise messaging or event-driven integration. When would you use it instead of a direct API call?",
        "Tell me about your hands-on iPaaS experience. How did you decide on the integration architecture?",
        "Tell me about a time you used an LLM in a project. How did you improve its output with prompt engineering?",
        "Which LLM platform APIs have you worked with, and how would you choose one for a customer?",
    ]),
    ("Behavioral", [
        "Tell me about a time you solved a hard technical problem, or found out why something you built broke.",
        "Tell me about a time you had a conflict with a colleague, client or manager.",
        "Tell me about a time you made a mistake. What changed after it?",
        "Tell me about a time you had to learn something fast.",
        "Tell me about a time you persuaded someone who disagreed with you.",
        "Tell me about a time you used AI to solve a problem.",
        "Tell me about a time you found in discovery that a customer's real need was different from what they first asked for.",
        "Tell me about a time you turned a vague request into clear requirements.",
        "Tell me about a time you explained a technical idea to a non-technical person.",
        "Tell me about a time you worked with other people or specialists to reach a result.",
    ]),
    ("Situations you may not have faced", [
        "A customer brings you a problem you have never seen, or asks a question you cannot answer. What do you do?",
    ]),
    ("Close", [
        "What questions do you have for me? Prepare 3 to 5, then ask for feedback.",
    ]),
]

HOW = [
    "Use STAR: Situation, Task, Action, Result. End on what you learned.",
    "Keep each answer to about 2 minutes.",
    "If you have not faced the situation, say so. Then say what you would do and why.",
    "Ask a clarifying question before you answer a scenario.",
]

title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=INK)
sub = ParagraphStyle("s", fontName="Helvetica", fontSize=10.5, leading=14, textColor=INK)
head = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=11.5, leading=14, textColor=INK, spaceBefore=11, spaceAfter=3)
q = ParagraphStyle("q", fontName="Helvetica", fontSize=10.5, leading=14, textColor=INK)
num = ParagraphStyle("n", parent=q, fontName="Helvetica-Bold", alignment=2)


def numbered(items, start, style, num_style, width):
    rows = [[Paragraph(f"{start + i}.", num_style), Paragraph(t, style)] for i, t in enumerate(items)]
    t = Table(rows, colWidths=[0.32 * inch, width - 0.32 * inch])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return t


def bulleted(items, style, mark_style, width):
    rows = [[Paragraph("•", mark_style), Paragraph(t, style)] for t in items]
    t = Table(rows, colWidths=[0.32 * inch, width - 0.32 * inch])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return t


def build(path="question-bank.pdf"):
    doc = SimpleDocTemplate(path, pagesize=letter, leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                            topMargin=0.7 * inch, bottomMargin=0.7 * inch,
                            title="Boomi Presales SE: Hiring-Manager Round Questions", author="John Callahan")
    w = doc.width
    story = [
        Paragraph("Boomi Presales SE: Hiring-Manager Round Questions", title),
        Spacer(1, 3),
        Paragraph("Round 2, 45 minutes. Expect 12 to 15 of these questions, with follow-ups.", sub),
        Spacer(1, 2),
    ]
    story.append(KeepTogether([
        Paragraph("How to answer", head),
        HRFlowable(width="100%", thickness=0.6, color=RULE, spaceBefore=0, spaceAfter=4),
        bulleted(HOW, q, num, w),
    ]))
    n = 1
    for name, items in SECTIONS:
        story.append(KeepTogether([
            Paragraph(name, head),
            HRFlowable(width="100%", thickness=0.6, color=RULE, spaceBefore=0, spaceAfter=4),
            numbered(items, n, q, num, w),
        ]))
        n += len(items)
    doc.build(story)
    return n - 1


if __name__ == "__main__":
    print(build(), "questions")
