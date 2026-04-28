# export_excel.py — responsável por exportar qualquer Treeview para Excel

import openpyxl
from openpyxl.utils import get_column_letter
from tkinter import filedialog, messagebox


def exportar_excel(tree, titulo="relatorio"):
    """Exporta qualquer Treeview para um arquivo Excel (.xlsx)"""
    try:
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"{titulo}.xlsx"
        )
        if not filename:
            return

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = titulo[:31]

        # Cabeçalho
        colunas = [tree.heading(c)["text"] for c in tree["columns"]]
        for j, col in enumerate(colunas, start=1):
            ws.cell(row=1, column=j).value = col

        # Dados
        for i, item in enumerate(tree.get_children(), start=2):
            valores = tree.item(item, "values")
            for j, valor in enumerate(valores, start=1):
                ws.cell(row=i, column=j).value = valor

        # Ajustar largura
        for col_idx in range(1, len(colunas) + 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = 20

        wb.save(filename)
        messagebox.showinfo("Exportar Excel", f"Arquivo salvo: {filename}")

    except Exception as e:
        messagebox.showerror("Erro", f"Falha ao exportar Excel:\n{e}")
