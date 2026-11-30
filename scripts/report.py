"""Create the Canvas PDF from the current job's captured output."""

import os
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


pdfmetrics.registerFont(TTFont("ReportSans", "Vera.ttf"))
pdfmetrics.registerFont(TTFont("ReportSansBold", "VeraBd.ttf"))
pdfmetrics.registerFontFamily("ReportSans", normal="ReportSans", bold="ReportSansBold")
BODY = ParagraphStyle("Body", fontName="ReportSans", fontSize=10.5, leading=14.5)
TITLE = ParagraphStyle("Title", parent=BODY, fontName="ReportSansBold", fontSize=25, leading=31)
SUBTITLE = ParagraphStyle("Subtitle", parent=BODY, textColor=colors.HexColor("#3b5d69"), spaceAfter=12)
SECTION = ParagraphStyle("Section", parent=BODY, fontName="ReportSansBold", fontSize=14,
                         leading=17, spaceBefore=14, spaceAfter=4, keepWithNext=True)
LABEL = ParagraphStyle("Label", parent=BODY, fontName="ReportSansBold", fontSize=10,
                       spaceBefore=6, spaceAfter=2, keepWithNext=True)
MONO = ParagraphStyle("Output", fontName="Courier", fontSize=9, leading=12)
FIELD = ParagraphStyle("Field", parent=BODY, fontSize=10.5, leading=14)


def link(url, label):
    return f'<a href="{escape(url, quote=True)}" color="#075c76"><u>{escape(label)}</u></a>'


def evidence_block(label, value):
    content = Paragraph(escape(value).replace("\n", "<br/>"), MONO)
    box = Table([[content]], colWidths=["100%"], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f0f4f5")),
        ("LINEBEFORE", (0, 0), (0, -1), 1.4, colors.HexColor("#87a6b2")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return [Paragraph(label, LABEL), box]


def write_report(path, members, subtitle, fields, body):
    doc = SimpleDocTemplate(str(path), pagesize=letter, title="CI/CD Pipeline Integration",
                            author=members, leftMargin=49, rightMargin=49,
                            topMargin=40, bottomMargin=39)
    rows = [("Group members", escape(members)), *fields]
    metadata = Table([[Paragraph(f"<b>{label}</b>", FIELD), Paragraph(value, FIELD)]
                      for label, value in rows], colWidths=[107, "100%"], style=TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    doc.build([Paragraph("CI/CD Pipeline Integration", TITLE),
               Paragraph(subtitle, SUBTITLE), metadata, *body])


def evidence(name):
    return Path("evidence", name + ".txt").read_text(encoding="utf-8").strip()


def summary(name, prefix):
    return next(line for line in evidence(name).splitlines() if line.startswith(prefix))


def main():
    env = os.environ
    repo = f"{env['GITHUB_SERVER_URL']}/{env['GITHUB_REPOSITORY']}"
    run = f"{repo}/actions/runs/{env['GITHUB_RUN_ID']}/attempts/{env['GITHUB_RUN_ATTEMPT']}"
    run_label = f"Build, deploy, and verify | Run #{env['GITHUB_RUN_NUMBER']}, attempt {env['GITHUB_RUN_ATTEMPT']}"
    sha = env["GITHUB_SHA"]
    fields = [
        ("Repository", link(repo, repo)),
        ("Workflow run", link(run, run_label)),
        ("Trigger", escape(f"{env['GITHUB_EVENT_NAME']} on {env['GITHUB_REF_NAME']}")),
        ("Commit", link(f"{repo}/commit/{sha}", sha)),
    ]
    setup = ("GitHub Actions checked out the commit and built a Python image tagged with its SHA. "
             "On the same Ubuntu runner, Terraform used the kreuzwerker/docker provider and the "
             "local Docker socket to create a bridge network and start the container from that "
             "image ID. The job tested the service at 127.0.0.1:8080 before cleanup.")
    body = [Paragraph("Deployment setup", SECTION), Paragraph(setup, BODY),
            Paragraph("Verification evidence", SECTION)]
    body.extend(evidence_block("Image built and deployed", evidence("image")))
    resources = summary("apply", "Apply complete!") + "\n" + evidence("resources")
    body.extend(evidence_block("Terraform apply and managed resources", resources))
    body.extend(evidence_block("Running container and published port", evidence("docker")))
    body.extend(evidence_block("HTTP responses from the container", evidence("http")))
    body.extend([Spacer(1, 5), Paragraph("For 70 minutes, the service returned two full 25-minute "
                "sessions and 20 minutes left. The health response identified the deployed commit. "
                "A zero-minute request returned HTTP 400.", BODY)])
    body.extend(evidence_block("Cleanup after verification", summary("destroy", "Destroy complete!")))
    write_report("evidence/CICD_Report.pdf", env["GROUP_MEMBERS"],
                 "Study Planner &middot; Option A &middot; Local Docker", fields, body)


if __name__ == "__main__":
    main()
