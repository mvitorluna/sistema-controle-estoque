# export_pdf.py — Exportar qualquer Treeview para PDF usando reportlab

from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Image as RLImage, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from tkinter import filedialog, messagebox
import os


def exportar_pdf(tree, titulo="relatorio", logo_path=None):
    """Exporta qualquer Treeview para um arquivo PDF."""
    try:
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile=f"{titulo}.pdf"
        )
        if not filename:
            return

        # Coletar dados da Treeview
        headers = [tree.heading(col)["text"] for col in tree["columns"]]
        rows = [headers]

        for item in tree.get_children():
            values = tree.item(item, "values")
            rows.append([str(v) for v in values])

        # Criar documento
        doc = SimpleDocTemplate(
            filename,
            pagesize=landscape(A4),
            rightMargin=24, leftMargin=24, topMargin=36, bottomMargin=24
        )

        elements = []
        styles = getSampleStyleSheet()

        # Logo opcional
        if logo_path and os.path.exists(logo_path):
            try:
                img = RLImage(logo_path, width=140, height=50)
                elements.append(img)
                elements.append(Spacer(1, 12))
            except:
                pass

        # Título
        elements.append(Paragraph(f"<b>{titulo}</b>", styles["Title"]))
        elements.append(Spacer(1, 12))

        # Tabela
        tabela = Table(rows)
        tabela.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0f2b5f")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), "Helvetica-Bold"),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ]))

        elements.append(tabela)

        # Gerar PDF
        doc.build(elements)

        messagebox.showinfo("Exportar PDF", f"PDF salvo: {filename}")

    except Exception as e:
        messagebox.showerror("Erro", f"Falha ao exportar PDF:\n{e}")
