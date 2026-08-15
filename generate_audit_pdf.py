import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

pdf_filename = r"c:\Users\akhilpb\Downloads\FY20205-26\Ace_Divino_Financial_Audit_FY2025-26_Report.pdf"

doc = SimpleDocTemplate(
    pdf_filename,
    pagesize=A4,
    rightMargin=36,
    leftMargin=36,
    topMargin=36,
    bottomMargin=36
)

styles = getSampleStyleSheet()

# Custom styles
primary_color = colors.HexColor("#1e293b")
accent_indigo = colors.HexColor("#4f46e5")
accent_blue = colors.HexColor("#0284c7")
accent_emerald = colors.HexColor("#059669")
accent_amber = colors.HexColor("#d97706")
accent_red = colors.HexColor("#dc2626")
light_bg = colors.HexColor("#f8fafc")

title_style = ParagraphStyle(
    'DocTitle',
    parent=styles['Heading1'],
    fontName='Helvetica-Bold',
    fontSize=22,
    leading=26,
    textColor=primary_color,
    spaceAfter=4
)

subtitle_style = ParagraphStyle(
    'DocSubTitle',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=11,
    leading=14,
    textColor=colors.HexColor("#64748b"),
    spaceAfter=15
)

section_heading = ParagraphStyle(
    'SectionHead',
    parent=styles['Heading2'],
    fontName='Helvetica-Bold',
    fontSize=14,
    leading=18,
    textColor=accent_indigo,
    spaceBefore=14,
    spaceAfter=8
)

body_style = ParagraphStyle(
    'BodyTextCustom',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=9,
    leading=12,
    textColor=colors.HexColor("#334155")
)

bold_style = ParagraphStyle(
    'BoldCustom',
    parent=body_style,
    fontName='Helvetica-Bold'
)

right_align = ParagraphStyle(
    'RightAlign',
    parent=body_style,
    alignment=2
)

right_align_bold = ParagraphStyle(
    'RightAlignBold',
    parent=bold_style,
    alignment=2
)

story = []

# Title Header
story.append(Paragraph("ACE DIVINO APARTMENT OWNERS ASSOCIATION", title_style))
story.append(Paragraph("<b>Audited Financial Report • FY 2025-26</b> (Ended 31st March 2026)<br/><font color='#64748b'>Audited by Ajay Sawhney & Co., CAs • UDIN: 26538658GSXADT2414 • All Amounts in INR (₹)</font>", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=accent_indigo, spaceAfter=15))

# Executive KPI Summary Cards Table
kpi_data = [
    [
        Paragraph("<b>Total Revenue Realized</b><br/><font size=12 color='#059669'><b>₹ 3,11,91,639</b></font><br/><font size=7 color='#64748b'>Maintenance + Services</font>", body_style),
        Paragraph("<b>Operating Expenses</b><br/><font size=12 color='#dc2626'><b>₹ 2,86,49,243</b></font><br/><font size=7 color='#64748b'>71.5% Facility Mgmt</font>", body_style),
        Paragraph("<b>Net Surplus (After Tax)</b><br/><font size=12 color='#0284c7'><b>₹ 23,11,643</b></font><br/><font size=7 color='#64748b'>Transferred to Fund</font>", body_style)
    ],
    [
        Paragraph("<b>Cash & Bank Reserves</b><br/><font size=12 color='#4f46e5'><b>₹ 2,67,55,909</b></font><br/><font size=7 color='#64748b'>Bank Accounts + FDs</font>", body_style),
        Paragraph("<b>Resident Dues Unpaid</b><br/><font size=12 color='#d97706'><b>₹ 1,22,15,316</b></font><br/><font size=7 color='#64748b'>Pending Collections</font>", body_style),
        Paragraph("<b>IFMS Builder Pending</b><br/><font size=12 color='#dc2626'><b>₹ 5,43,76,803</b></font><br/><font size=7 color='#64748b'>Due from Developer</font>", body_style)
    ]
]

kpi_table = Table(kpi_data, colWidths=[175, 175, 175])
kpi_table.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), light_bg),
    ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
    ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
    ('TOPPADDING', (0,0), (-1,-1), 8),
    ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ('LEFTPADDING', (0,0), (-1,-1), 10),
    ('RIGHTPADDING', (0,0), (-1,-1), 10),
]))
story.append(kpi_table)
story.append(Spacer(1, 15))

# Balance Sheet Section
story.append(Paragraph("1. BALANCE SHEET AS AT 31ST MARCH 2026", section_heading))

bs_data = [
    [Paragraph("<b>Particulars</b>", bold_style), Paragraph("<b>Schedule</b>", bold_style), Paragraph("<b>Amount (₹)</b>", right_align_bold)],
    [Paragraph("<b>I. FUNDS AND LIABILITIES</b>", bold_style), "", ""],
    [Paragraph("1. General Fund (Capital Fees + Net Surplus)", body_style), Paragraph("Schedule 1", body_style), Paragraph("25,92,642.79", right_align)],
    [Paragraph("2. Earmarked / Restricted Funds (Sinking Reserve Fund)", body_style), Paragraph("Schedule 2", body_style), Paragraph("9,66,685.50", right_align)],
    [Paragraph("3. Funds Held on Behalf of Members & Others (IFMS + Deposits)", body_style), Paragraph("Schedule 3", body_style), Paragraph("6,53,85,861.68", right_align)],
    [Paragraph("4. Current Liabilities & Provisions (Creditors & Tax)", body_style), Paragraph("Schedule 4", body_style), Paragraph("2,52,26,247.07", right_align)],
    [Paragraph("<b>TOTAL FUNDS AND LIABILITIES (I + II + III + IV)</b>", bold_style), Paragraph("<b>Total</b>", bold_style), Paragraph("<b>9,41,71,437.04</b>", right_align_bold)],
    [Paragraph("<b>II. PROPERTY AND ASSETS</b>", bold_style), "", ""],
    [Paragraph("5. Fixed Assets (Net WDV Block)", body_style), Paragraph("Schedule 5", body_style), Paragraph("7,22,105.06", right_align)],
    [Paragraph("6. Current Assets, Loans & Advances", body_style), Paragraph("Schedule 6", body_style), Paragraph("9,34,49,331.98", right_align)],
    [Paragraph("   • Cash & Liquid Bank Balances", body_style), "Schedule 6", Paragraph("2,15,06,707.36", right_align)],
    [Paragraph("   • Fixed Deposits with Banks (FDs)", body_style), "Schedule 6", Paragraph("52,13,000.00", right_align)],
    [Paragraph("   • IFMS Receivable from Builder (Star City)", body_style), "Schedule 6", Paragraph("5,43,76,803.00", right_align)],
    [Paragraph("   • Sundry Debtors (Resident Dues Outstanding)", body_style), "Schedule 6", Paragraph("1,22,15,315.62", right_align)],
    [Paragraph("   • Advances to Vendors & Statutory TDS Receivable", body_style), "Schedule 6", Paragraph("1,37,504.00", right_align)],
    [Paragraph("<b>TOTAL PROPERTY AND ASSETS (V + VI)</b>", bold_style), Paragraph("<b>Total</b>", bold_style), Paragraph("<b>9,41,71,437.04</b>", right_align_bold)],
]

bs_table = Table(bs_data, colWidths=[310, 85, 130])
bs_table.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
    ('LINEBELOW', (0,0), (-1,0), 1, primary_color),
    ('BACKGROUND', (0,1), (-1,1), colors.HexColor("#e0e7ff")),
    ('BACKGROUND', (0,6), (-1,6), colors.HexColor("#fef3c7")),
    ('LINEABOVE', (0,6), (-1,6), 1, primary_color),
    ('LINEBELOW', (0,6), (-1,6), 1, primary_color),
    ('BACKGROUND', (0,7), (-1,7), colors.HexColor("#e0e7ff")),
    ('BACKGROUND', (0,15), (-1,15), colors.HexColor("#fef3c7")),
    ('LINEABOVE', (0,15), (-1,15), 1, primary_color),
    ('LINEBELOW', (0,15), (-1,15), 1, primary_color),
    ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
    ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#94a3b8")),
    ('TOPPADDING', (0,0), (-1,-1), 4),
    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
]))
story.append(bs_table)
story.append(Spacer(1, 15))

# Income & Expenditure Section
story.append(Paragraph("2. INCOME AND EXPENDITURE ACCOUNT (FY 2025-26)", section_heading))

ie_data = [
    [Paragraph("<b>Particulars</b>", bold_style), Paragraph("<b>Schedule</b>", bold_style), Paragraph("<b>Amount (₹)</b>", right_align_bold)],
    [Paragraph("<b>I. INCOME</b>", bold_style), "", ""],
    [Paragraph("Maintenance Charges (Members - GST Exempted Mutuality)", body_style), Paragraph("Schedule 7(A)", body_style), Paragraph("2,68,43,280.61", right_align)],
    [Paragraph("Income from GST Applicable Services (Club, Hall, Move-in)", body_style), Paragraph("Schedule 7(B)", body_style), Paragraph("22,18,447.43", right_align)],
    [Paragraph("Direct Income from Non-Members (Dan Petti)", body_style), Paragraph("Schedule 7(C)", body_style), Paragraph("1,31,104.00", right_align)],
    [Paragraph("Indirect Income from Members (DG Recharge, Events, Late Fees)", body_style), Paragraph("Schedule 7(D)", body_style), Paragraph("18,63,315.63", right_align)],
    [Paragraph("Indirect Income from Non-Members (Bank FD Interest, Ads)", body_style), Paragraph("Schedule 7(E)", body_style), Paragraph("1,35,490.86", right_align)],
    [Paragraph("<b>TOTAL INCOME (I)</b>", bold_style), Paragraph("<b>Schedule 7</b>", bold_style), Paragraph("<b>3,11,91,638.53</b>", right_align_bold)],
    [Paragraph("<b>II. EXPENDITURE</b>", bold_style), "", ""],
    [Paragraph("Facility Management & CAM Charges (Security, FM, AMCs)", body_style), Paragraph("Schedule 8(A)", body_style), Paragraph("2,04,98,393.91", right_align)],
    [Paragraph("Electricity Charges (Common Area NPCL Bills & Consumables)", body_style), Paragraph("Schedule 8(B)", body_style), Paragraph("42,64,018.17", right_align)],
    [Paragraph("Depreciation on Fixed Assets", body_style), Paragraph("Schedule 8(C)", body_style), Paragraph("93,425.00", right_align)],
    [Paragraph("Legal & Professional Fees", body_style), Paragraph("Schedule 8(D)", body_style), Paragraph("45,000.00", right_align)],
    [Paragraph("Salary Expenses", body_style), Paragraph("Schedule 8(E)", body_style), Paragraph("45,000.00", right_align)],
    [Paragraph("Water Charges", body_style), Paragraph("Schedule 8(F)", body_style), Paragraph("5,93,169.00", right_align)],
    [Paragraph("Mandir / Religious & Festival Expenses", body_style), Paragraph("Schedule 8(G)", body_style), Paragraph("6,00,485.11", right_align)],
    [Paragraph("Repairs & Maintenance - Civil Works", body_style), Paragraph("Schedule 8(H)", body_style), Paragraph("3,90,422.44", right_align)],
    [Paragraph("Diesel Generator (DG) Servicing Charges (B-Check)", body_style), Paragraph("Schedule 8(I)", body_style), Paragraph("8,33,947.32", right_align)],
    [Paragraph("Interiors & Renovation Works", body_style), Paragraph("Schedule 8(J)", body_style), Paragraph("3,20,250.87", right_align)],
    [Paragraph("Other Establishment Expenses (net)", body_style), Paragraph("Schedule 8(K)", body_style), Paragraph("9,63,785.42", right_align)],
    [Paragraph("Expenses relating to Non-Members (Bank Charges)", body_style), Paragraph("Schedule 8(L)", body_style), Paragraph("1,345.50", right_align)],
    [Paragraph("<b>TOTAL EXPENDITURE (II)</b>", bold_style), Paragraph("<b>Schedule 8</b>", bold_style), Paragraph("<b>2,86,49,242.74</b>", right_align_bold)],
    [Paragraph("<b>Gross Operating Surplus (I - II)</b>", bold_style), "", Paragraph("25,42,395.79", right_align_bold)],
    [Paragraph("Less: Provision for Income Tax (FY 2025-26 on Non-Mutual Income)", body_style), Paragraph("Note 12", body_style), Paragraph("2,30,753.00", right_align)],
    [Paragraph("<b>NET SURPLUS TRANSFERRED TO GENERAL FUND</b>", bold_style), Paragraph("<b>General Fund</b>", bold_style), Paragraph("<b>23,11,642.79</b>", right_align_bold)],
]

ie_table = Table(ie_data, colWidths=[310, 85, 130])
ie_table.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
    ('LINEBELOW', (0,0), (-1,0), 1, primary_color),
    ('BACKGROUND', (0,1), (-1,1), colors.HexColor("#d1fae5")),
    ('BACKGROUND', (0,7), (-1,7), colors.HexColor("#a7f3d0")),
    ('LINEABOVE', (0,7), (-1,7), 1, primary_color),
    ('LINEBELOW', (0,7), (-1,7), 1, primary_color),
    ('BACKGROUND', (0,8), (-1,8), colors.HexColor("#ffe4e6")),
    ('BACKGROUND', (0,21), (-1,21), colors.HexColor("#fecdd3")),
    ('LINEABOVE', (0,21), (-1,21), 1, primary_color),
    ('LINEBELOW', (0,21), (-1,21), 1, primary_color),
    ('BACKGROUND', (0,24), (-1,24), colors.HexColor("#bae6fd")),
    ('LINEABOVE', (0,24), (-1,24), 1.5, accent_blue),
    ('LINEBELOW', (0,24), (-1,24), 1.5, accent_blue),
    ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
    ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#94a3b8")),
    ('TOPPADDING', (0,0), (-1,-1), 4),
    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
]))
story.append(ie_table)
story.append(Spacer(1, 15))

# Auditor Notes & Important Key Disclosures
story.append(Paragraph("3. KEY AUDITOR DISCLOSURES & AUDIT OBSERVATIONS", section_heading))

notes_data = [
    [Paragraph("<b>Key Audit Disclosure / Note</b>", bold_style), Paragraph("<b>Auditor Explanation & Impact</b>", bold_style)],
    [
        Paragraph("<b>1. IFMS Held by Builder (Star City Real Estate)</b>", bold_style),
        Paragraph("Per Note 4(c), IFMS liability of ₹ 5,43,76,803.00 is owed to members and shown correspondingly as <i>IFMS Receivable</i> from developer <b>Star City Real Estate</b> (not yet handed over).", body_style)
    ],
    [
        Paragraph("<b>2. Principle of Mutuality & Income Tax</b>", bold_style),
        Paragraph("Per Note 4(a), member maintenance is exempt from Income Tax under Mutuality. Income from non-members (lift ads, interest) is taxed at MMR. Tax provision: ₹ 2,30,753.00.", body_style)
    ],
    [
        Paragraph("<b>3. Resident Dues Outstanding</b>", bold_style),
        Paragraph("Unpaid maintenance dues from apartment owners stand at ₹ 1,22,15,315.62 as of 31st March 2026. Recovery will boost liquidity.", body_style)
    ],
    [
        Paragraph("<b>4. Auditor Certification</b>", bold_style),
        Paragraph("Audited by <b>Ajay Sawhney & Co., CAs</b> (FRN: 009833N, Partner: CA Monika Mishra, MRN: 538658, UDIN: <code>26538658GSXADT2414</code>, Dated 08-08-2026).", body_style)
    ]
]

notes_table = Table(notes_data, colWidths=[180, 345])
notes_table.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
    ('LINEBELOW', (0,0), (-1,0), 1, primary_color),
    ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
    ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#94a3b8")),
    ('TOPPADDING', (0,0), (-1,-1), 6),
    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
]))
story.append(notes_table)
story.append(Spacer(1, 20))

# Signatures Block
story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=15))
story.append(Paragraph("<b>Report Generated for Ace Divino Apartment Owners Association (AOA)</b><br/><font color='#64748b' size=8>Live Interactive Dashboard: https://akhilims.github.io/Fy2025-26/</font>", ParagraphStyle('FooterText', parent=body_style, alignment=1)))

doc.build(story)
print("PDF report generated successfully:", pdf_filename)
