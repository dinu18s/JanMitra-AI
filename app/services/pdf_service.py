import io
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.config import PDF_DIR
from app.models import GovernmentScheme, ServiceCase, UserChecklist


TEAL = colors.HexColor("#103B40")
GREEN = colors.HexColor("#087653")
ACCENT = colors.HexColor("#F5C542")
LIGHT_BG = colors.HexColor("#F4F7F8")


def _styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BrandTitle", fontSize=18, leading=22, textColor=TEAL, spaceAfter=6, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle(name="BrandSub", fontSize=10, leading=14, textColor=GREEN, spaceAfter=12, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle(name="SectionHdr", fontSize=12, leading=16, textColor=TEAL, spaceBefore=10, spaceAfter=6, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle(name="BodySmall", fontSize=9.5, leading=13, textColor=colors.HexColor("#1B2A4A"), spaceAfter=4))
    styles.add(ParagraphStyle(name="DisclaimerBox", fontSize=8.5, leading=12, textColor=colors.HexColor("#5C2018"), backColor=colors.HexColor("#FFF8E1"), borderPadding=6))
    return styles


def _save_and_bytes(story: list, filename: str) -> tuple[bytes, str]:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    doc.build(story)
    pdf_bytes = buf.getvalue()
    out_path: Path = PDF_DIR / filename
    out_path.write_bytes(pdf_bytes)
    return pdf_bytes, str(out_path)


def build_checklist_pdf(scheme: GovernmentScheme, items: list[UserChecklist]) -> tuple[bytes, str]:
    st = _styles()
    story = [
        Paragraph("JANMITRA AI — PERSONALIZED DOCUMENT CHECKLIST", st["BrandTitle"]),
        Paragraph(f"Scheme: {scheme.title} ({scheme.scheme_code})", st["BrandSub"]),
        Paragraph(f"Generated on: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} | Last Verified: {scheme.last_verified_date}", st["BodySmall"]),
        Spacer(1, 8),
    ]

    rows = [["#", "Document Name", "Mandatory", "Status", "Preparation Guidance"]]
    for idx, item in enumerate(items, 1):
        doc = item.document
        mand = "Yes" if (doc and doc.is_mandatory) else "Optional"
        tip = doc.preparation_tip if doc else (item.notes or "Keep scanned copy ready.")
        rows.append([
            str(idx),
            Paragraph(item.document_name, st["BodySmall"]),
            mand,
            item.status.replace("_", " ").title(),
            Paragraph(tip, st["BodySmall"]),
        ])

    tbl = Table(rows, colWidths=[24, 145, 58, 82, 210])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CFD8DC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Official Portal: {scheme.official_url}", st["BodySmall"]))
    story.append(Paragraph(f"Approved Source: {scheme.source.title if scheme.source else 'Approved Reference'}", st["BodySmall"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "IMPORTANT NOTICE: This checklist is informational guidance generated from approved reference data. "
        "It does not constitute an official government application or eligibility decision.",
        st["DisclaimerBox"],
    ))
    fname = f"checklist_{scheme.scheme_code}_{int(datetime.now().timestamp())}.pdf"
    return _save_and_bytes(story, fname)


def build_application_guidance_pdf(scheme: GovernmentScheme) -> tuple[bytes, str]:
    st = _styles()
    story = [
        Paragraph("JANMITRA AI — STEP-BY-STEP APPLICATION GUIDE", st["BrandTitle"]),
        Paragraph(f"{scheme.title} ({scheme.scheme_code})", st["BrandSub"]),
        Paragraph("1. Scheme Introduction", st["SectionHdr"]),
        Paragraph(scheme.description, st["BodySmall"]),
        Paragraph("2. Published Benefits & Target Beneficiaries", st["SectionHdr"]),
        Paragraph(f"<b>Target Beneficiaries:</b> {scheme.target_audience}", st["BodySmall"]),
        Paragraph(f"<b>Benefits:</b> {scheme.benefits}", st["BodySmall"]),
        Paragraph("3. Published Requirements", st["SectionHdr"]),
    ]
    for c in scheme.criteria:
        story.append(Paragraph(f"• <b>{c.label}:</b> {c.explanation}", st["BodySmall"]))

    story.append(Paragraph("4. Required Documents", st["SectionHdr"]))
    for d in scheme.required_documents:
        req = "Mandatory" if d.is_mandatory else "Optional"
        story.append(Paragraph(f"• <b>{d.document_name}</b> ({req}) — {d.why_required}", st["BodySmall"]))

    story.append(Paragraph("5. Preparation Instructions", st["SectionHdr"]))
    story.append(Paragraph(scheme.preparation_instructions, st["BodySmall"]))
    story.append(Paragraph("6. Official Application Portal & Procedure", st["SectionHdr"]))
    story.append(Paragraph(f"<b>Portal URL:</b> {scheme.official_url}", st["BodySmall"]))
    for line in (scheme.application_procedure or "").splitlines():
        if line.strip():
            story.append(Paragraph(line.strip(), st["BodySmall"]))
    story.append(Paragraph("7. Important Instructions & Deadlines", st["SectionHdr"]))
    story.append(Paragraph(f"<b>Deadlines:</b> {scheme.deadline_info}", st["BodySmall"]))
    story.append(Paragraph(scheme.important_instructions, st["BodySmall"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "DISCLAIMER: This guide is for citizen preparation only. Submitting details here does NOT submit an official "
        "government application. Complete your submission exclusively on the official portal listed above.",
        st["DisclaimerBox"],
    ))
    fname = f"guidance_{scheme.scheme_code}_{int(datetime.now().timestamp())}.pdf"
    return _save_and_bytes(story, fname)


def build_case_file_pdf(
    case: ServiceCase,
    scheme: GovernmentScheme,
    profile: dict[str, Any],
    matched: list[dict[str, Any]],
    missing: list[dict[str, Any]],
    checklist: list[UserChecklist],
) -> tuple[bytes, str]:
    st = _styles()
    ref_code = case.case_reference or f"JM-CASE-{case.id:04d}"
    story = [
        Paragraph("JANMITRA AI — SERVICE-READINESS CASE FILE", st["BrandTitle"]),
        Paragraph(f"Case Reference: {ref_code} | Pathway: {scheme.title} ({scheme.scheme_code})", st["BrandSub"]),
        Paragraph(f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} | Guidance Status: {case.eligibility_status.replace('_', ' ').title()}", st["BodySmall"]),
        Spacer(1, 6),
        Paragraph("1. Citizen-Provided Information (Relevant to Journey)", st["SectionHdr"]),
    ]

    if profile:
        prof_rows = [["Field", "Provided Value"]] + [[k.replace("_", " ").title(), str(v)] for k, v in profile.items() if v]
        pt = Table(prof_rows, colWidths=[180, 330])
        pt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), GREEN),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CFD8DC")),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(pt)
    else:
        story.append(Paragraph("No profile fields recorded yet.", st["BodySmall"]))

    story.append(Paragraph("2. Potential Scheme Match & Published Eligibility Criteria", st["SectionHdr"]))
    story.append(Paragraph(f"<b>Selected / Potential Match:</b> {scheme.title} ({scheme.official_url})", st["BodySmall"]))
    for c in scheme.criteria:
        story.append(Paragraph(f"• <b>{c.label}:</b> {c.explanation}", st["BodySmall"]))
    for m in matched:
        story.append(Paragraph(f"✓ <b>Matched ({m.get('label')}):</b> {m.get('provided_value')}", st["BodySmall"]))

    if missing:
        story.append(Paragraph("3. Missing / Unverified Information", st["SectionHdr"]))
        for ms in missing:
            story.append(Paragraph(f"• <b>{ms.get('label')}:</b> {ms.get('prompt')}", st["BodySmall"]))

    story.append(Paragraph("4. Required Documents & Checklist Status", st["SectionHdr"]))
    if checklist:
        chk_rows = [["Document", "Status"]] + [[c.document_name, c.status.replace("_", " ").title()] for c in checklist]
        ct = Table(chk_rows, colWidths=[330, 180])
        ct.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), TEAL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CFD8DC")),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(ct)
    else:
        for d in scheme.required_documents:
            story.append(Paragraph(f"• {d.document_name}", st["BodySmall"]))

    story.append(Paragraph("5. Supporting Approved Sources & Recommended Next Actions", st["SectionHdr"]))
    story.append(Paragraph(f"<b>Source:</b> {scheme.source.title if scheme.source else 'Approved Reference'} ({scheme.official_url})", st["BodySmall"]))
    story.append(Paragraph(f"<b>Last Verified:</b> {scheme.last_verified_date}", st["BodySmall"]))
    story.append(Paragraph(f"<b>Recommended Next Step:</b> {case.recommended_action}", st["BodySmall"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "OFFICIAL DISCLAIMER: This Service-Readiness Case File is an informational preparation report only. "
        "JanMitra AI does not make official government eligibility decisions or submit official applications on your behalf.",
        st["DisclaimerBox"],
    ))
    fname = f"case_file_{ref_code}_{scheme.scheme_code}.pdf"
    return _save_and_bytes(story, fname)
