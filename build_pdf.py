"""Build boomi-interview-prep.pdf (questions, then SE guide). Run: python3 build_pdf.py"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, PageBreak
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


GUIDE_TITLE = "How a Boomi Presales SE Works"
GUIDE_SUB = "In the interview, treat the interviewer like a customer: clarify first, answer second, end on a next step."

GUIDE = [
    ("The deal team", [
        "<b>AE (Account Executive):</b> owns the deal, the relationship, price and the close. Runs the deal on MEDDPICC.",
        "<b>SE (you):</b> owns the technical win. Technical discovery, solution design, demos, POC or POV, technical RFP answers, handoff.",
        "<b>Specialists (\"Majors\"):</b> iPaaS, API Management, Data Management, Platform Engineering and AI, plus SAP/ERP specialists. You pull them in.",
        "<b>Field Engineering:</b> presales escalation: playbooks, reference architectures, help on top deals.",
        "<b>Others on the win team:</b> the security team (SOC 2, questionnaires), partners, and after the close, Professional Services and Customer Success.",
    ]),
    ("The deal, step by step", [
        "<b>Qualify:</b> the SE joins after one or two AE calls and decides with the AE if there is a technical fit. No fit, no demo.",
        "<b>Discovery:</b> set the agenda and outcome first. Then current state (systems, data flows), pain, future state, impact, decision criteria, and a dated next step.",
        "<b>Recap:</b> send a written summary after discovery and after every demo: their situation in their words, success criteria, open questions, next step. Ask them to correct it. The champion forwards it internally.",
        "<b>Demo:</b> tailored to discovery, never generic. Open with their situation, show the end result first, then how it works. Tell, show, tell: about 5 minutes per Show.",
        "<b>Prove:</b> POC (can it work?) or POV (is it worth it?) only for a qualified deal. One use case, success criteria the buyer signs first, then a readout.",
        "<b>RFP and security review:</b> on RFPs, the SE answers the technical sections. On security questionnaires, the SE triages and routes; security and legal own the answers. Offer trust documents early. SOC 2 reports usually go out under NDA.",
        "<b>Technical win, then handoff:</b> technical stakeholders agree Boomi is the right solution. The AE closes the business win. The SE hands requirements, architecture and criteria to delivery.",
    ]),
    ("Conventions: how SEs act", [
        "<b>When you don't know:</b> say so. Repeat the question back. Commit to who will answer, by when and in what form. Follow up in writing within 24 hours, even if the answer is no. Never improvise. In the interview: \"I haven't done that yet. Here is how I would approach it and who I would bring in.\"",
        "<b>Discover before you solve:</b> ask clarifying questions before you design or demo. Ask more than you tell. Ask \"why\" until you reach the business issue behind the request.",
        "<b>Every call ends with a next step and a date.</b> Agree it before you hang up.",
        "<b>Bring in specialists early.</b> Building the win team is part of the job, not a sign of weakness.",
        "<b>Speak in value, not features:</b> time, people or money. Users care about ease, managers about efficiency and risk, executives about revenue, profit and compliance.",
        "<b>Be the trusted advisor:</b> be honest about limits and gaps. The AE owns price; you own technical truth.",
        "<b>Using AI:</b> some Boomi SEs build demos with AI; one built a conference demo with Boomi Companion. Say what the AI built and what you reviewed; Boomi's Field CTO says to review AI-generated configurations before production.",
    ]),
    ("Frameworks", [
        "<b>MEDDPICC</b> (named in Boomi sales postings): Metrics, Economic buyer, Decision criteria, Decision process, Paper process, Identify pain, Champion, Competition. In general SE practice, the SE shapes the technical decision criteria, proves the metrics, builds a technical champion and gives a view on whether the deal is worth pursuing.",
        "<b>Command of the Message and Value Selling</b> (named in a Boomi SE manager posting): frame each conversation around the customer's problem, the business value and how Boomi is different.",
        "<b>General SE practice</b> (not confirmed at Boomi): <b>Great Demo!</b> (show the result first), <b>Tell-Show-Tell</b>, and the <b>mutual action plan</b> (a shared buyer-and-seller plan with steps, owners and dates through go-live).",
    ]),
    ("Tools", [
        "<b>Sales stack:</b> Gong (call recording and coaching) and Consensus (automated demos), both named in a Boomi SE manager posting. Salesforce (CRM), Salesloft, ZoomInfo and LinkedIn Sales Navigator per RepVue.",
        "<b>Boomi platform:</b> Integration, API Management, Data Hub, Event Streams, B2B/EDI, Flow and Agentstudio (Agent Designer, Agent Garden, Agent Control Tower), plus Boomi GPT, DesignGen and Companion for AI-assisted builds.",
    ]),
    ("Terms to know", [
        "<b>RFI / RFP / RFQ (RFx):</b> request for information (early research), proposal (full response to requirements) and quote (pricing and terms).",
        "<b>POC / POV:</b> proof of concept (technical feasibility) and proof of value (business value).",
        "<b>Technical win:</b> technical stakeholders formally agree the solution fits. <b>Business win:</b> budget, signer and contract done.",
        "<b>Economic buyer:</b> the person with final say and budget authority. <b>Champion:</b> the insider who sells for you. <b>Paper process:</b> procurement, legal and security steps to sign.",
        "<b>SOW:</b> statement of work. <b>DPA:</b> data processing agreement. <b>SOC 2:</b> audit report on security controls. <b>SIG / CAIQ:</b> standard security questionnaires. <b>TCO / ROI:</b> total cost of ownership and return on investment.",
        "<b>Runtimes:</b> Atom, Molecule and Atom Cloud are now basic runtime, runtime cluster and runtime cloud. <b>iPaaS:</b> integration platform as a service. <b>Connector:</b> a component that connects Boomi to an app, protocol or data source (connection = where, operation = how). <b>Golden record:</b> the single trusted version of a data record (Data Hub).",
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


def build(path="boomi-interview-prep.pdf"):
    doc = SimpleDocTemplate(path, pagesize=letter, leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                            topMargin=0.7 * inch, bottomMargin=0.7 * inch,
                            title="Boomi Presales SE: Hiring-Manager Round Prep", author="John Callahan")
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
    story += [PageBreak(), Paragraph(GUIDE_TITLE, title), Spacer(1, 3), Paragraph(GUIDE_SUB, sub), Spacer(1, 2)]
    for name, items in GUIDE:
        story.append(Paragraph(name, head))
        story.append(HRFlowable(width="100%", thickness=0.6, color=RULE, spaceBefore=0, spaceAfter=4))
        story.append(bulleted(items, q, num, w))
    doc.build(story)
    return n - 1


if __name__ == "__main__":
    print(build(), "questions")
