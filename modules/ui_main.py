# ui_main.py — Interface Principal com Relatórios e Logs
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date, timedelta

from modules.database import (
    listar_produtos,
    buscar_produto,
    inserir_produto,
    atualizar_produto,
    remover_produto,
    registrar_movimentacao,
    listar_quimicos,
    inserir_quimico,
    atualizar_quimico,
    remover_quimico,
    verificar_validade_quimicos,
    registrar_log,
)

VALIDADE_ALERT_DIAS = 10


class SistemaEstoque:
    def __init__(self, root, conn, usuario, nivel):
        self.root = root
        self.conn = conn
        self.usuario = usuario
        self.nivel = nivel

        # Paleta
        self.COR_BG = "#07153a"
        self.COR_CARD = "#0f2b5f"
        self.COR_PRIMARY = "#132b63"
        self.COR_ACCENT = "#ffd200"
        self.COR_TEXT = "#ffffff"

        root.title("BR Brasil — Sistema de Estoque")
        root.geometry("1120x760")
        root.configure(bg=self.COR_BG)

        self.style = ttk.Style()
        self.style.theme_use("default")
        self.style.configure("TNotebook", background=self.COR_BG)
        self.style.configure("TNotebook.Tab", background=self.COR_CARD, foreground=self.COR_TEXT, padding=[12, 8])
        self.style.map("TNotebook.Tab", background=[("selected", self.COR_PRIMARY)])

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=12)

        # Abas
        self.abas = [
            ("Estoque Principal", "produtos"),
            ("Estoque EPI'S", "produtos_epis"),
            ("Rótulos / Sleeve", "produtos_rotulos"),
            ("Formulação", "produtos_quimicos"),
            ("Relatórios", None),
        ]

        self.frames = {}
        for titulo, tabela in self.abas:
            f = tk.Frame(self.notebook, bg=self.COR_BG)
            self.notebook.add(f, text=titulo)
            self.frames[tabela if tabela else titulo] = f
            if tabela is None:
                self._montar_aba_relatorios(f)
            elif tabela == "produtos_quimicos":
                self._montar_aba_formulacao(f)
            else:
                self._montar_aba_estoque(f, tabela, titulo)

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        # Registrar login no log
        try:
            registrar_log(self.conn, self.usuario, "LOGIN")
        except Exception:
            pass

    # ------------------------------
    # Aba estoques (padrão)
    # ------------------------------
    def _montar_aba_estoque(self, frame, tabela, titulo):
        card = tk.LabelFrame(frame, text=f"{titulo} — Cadastro de Produto", bg=self.COR_BG, fg=self.COR_ACCENT, padx=12, pady=12)
        card.pack(fill="x", padx=12, pady=8)

        tk.Label(card, text="Código:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=0, column=0, sticky="w", padx=6, pady=6)
        entry_cod = tk.Entry(card, width=24); entry_cod.grid(row=0, column=1, padx=6, pady=6)

        tk.Label(card, text="Nome:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=1, column=0, sticky="w", padx=6, pady=6)
        entry_nome = tk.Entry(card, width=56); entry_nome.grid(row=1, column=1, columnspan=2, padx=6, pady=6)

        tk.Label(card, text="Quantidade:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=2, column=0, sticky="w", padx=6, pady=6)
        entry_qtd = tk.Entry(card, width=12); entry_qtd.grid(row=2, column=1, padx=6, pady=6, sticky="w")

        def salvar(event=None):
            cod = entry_cod.get().strip(); nome = entry_nome.get().strip(); qtd = entry_qtd.get().strip()
            if not cod or not nome or not qtd:
                messagebox.showerror("Erro", "Preencha todos os campos."); return
            try:
                qi = int(qtd)
                if qi < 0: raise ValueError()
            except:
                messagebox.showerror("Erro", "Quantidade inválida."); return

            ok = inserir_produto(self.conn, tabela, cod, nome, qi)
            if not ok:
                messagebox.showerror("Erro", "Código já existe."); return

            # log
            try:
                registrar_log(self.conn, self.usuario, f"CAD:{tabela}:{cod}")
            except: pass

            entry_cod.delete(0, tk.END); entry_nome.delete(0, tk.END); entry_qtd.delete(0, tk.END)
            atualizar()

        tk.Button(card, text="Salvar", bg=self.COR_ACCENT, fg="black", width=18, command=salvar).grid(row=3, column=0, padx=6, pady=8)

        for e in (entry_cod, entry_nome, entry_qtd): e.bind("<Return>", salvar)

        barra = tk.Frame(frame, bg=self.COR_BG); barra.pack(fill="x", padx=12, pady=(8,2))
        tk.Label(barra, text="Buscar:", bg=self.COR_BG, fg=self.COR_TEXT).pack(side="left", padx=6)
        entry_busca = tk.Entry(barra, width=44); entry_busca.pack(side="left", padx=4)
        def pesquisar(event=None): atualizar(entry_busca.get().strip())
        tk.Button(barra, text="Pesquisar", bg=self.COR_PRIMARY, fg="white", command=pesquisar).pack(side="left", padx=6)
        tk.Button(barra, text="Mostrar Todos", bg="#607D8B", fg="white", command=lambda: atualizar()).pack(side="left", padx=6)
        entry_busca.bind("<Return>", pesquisar)

        tree = ttk.Treeview(frame, columns=("codigo","nome","quantidade"), show="headings", height=16)
        tree.heading("codigo", text="Código"); tree.heading("nome", text="Nome"); tree.heading("quantidade", text="Quantidade")
        tree.column("codigo", width=160); tree.column("nome", width=620); tree.column("quantidade", width=120, anchor="center")
        tree.pack(fill="both", expand=True, padx=12, pady=8)

        def atualizar(filtro=None):
            tree.delete(*tree.get_children())
            for cod, nome, qtd in listar_produtos(self.conn, tabela, filtro):
                tree.insert("", "end", values=(cod, nome, qtd))

        def editar():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Aviso", "Selecione um item."); return
            codigo = tree.item(sel[0], "values")[0]
            self._janela_editar_estoque(codigo, tabela, atualizar)

        def remover():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Aviso", "Selecione um item."); return
            codigo, nome = tree.item(sel[0], "values")[:2]
            if messagebox.askyesno("Confirmar", f"Remover '{nome}' (código {codigo})?"):
                remover_produto(self.conn, tabela, codigo)
                try: registrar_log(self.conn, self.usuario, f"REM:{tabela}:{codigo}")
                except: pass
                atualizar()

        def baixar():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Aviso", "Selecione um item."); return
            codigo = tree.item(sel[0], "values")[0]
            self._janela_baixa_estoque(codigo, tabela, atualizar)

        bar = tk.Frame(frame, bg=self.COR_BG); bar.pack(fill="x", padx=12, pady=6)
        tk.Button(bar, text="Editar", bg="#4CAF50", fg="white", command=editar).pack(side="left", padx=6)
        tk.Button(bar, text="Baixar Estoque", bg=self.COR_ACCENT, fg="black", command=baixar).pack(side="left", padx=6)
        tk.Button(bar, text="Remover", bg="#D32F2F", fg="white", command=remover).pack(side="left", padx=6)
        tk.Button(bar, text="Atualizar", bg="#607D8B", fg="white", command=lambda: atualizar()).pack(side="right", padx=6)

        atualizar()

    # janela editar produto
    def _janela_editar_estoque(self, codigo, tabela, callback):
        prod = buscar_produto(self.conn, tabela, codigo)
        if not prod: messagebox.showerror("Erro", "Produto não encontrado."); return
        cod, nome, qtd = prod
        j = tk.Toplevel(self.root); j.title(f"Editar — {cod}"); j.geometry("420x240"); j.configure(bg=self.COR_BG)
        tk.Label(j, text="Código:", bg=self.COR_BG, fg=self.COR_ACCENT).pack(anchor="w", padx=12, pady=(12,4))
        tk.Label(j, text=cod, bg=self.COR_BG, fg=self.COR_TEXT).pack(anchor="w", padx=12)
        tk.Label(j, text="Nome:", bg=self.COR_BG, fg=self.COR_TEXT).pack(anchor="w", padx=12, pady=(8,4))
        entry_nome = tk.Entry(j, width=48); entry_nome.insert(0, nome); entry_nome.pack(padx=12)
        tk.Label(j, text="Quantidade:", bg=self.COR_BG, fg=self.COR_TEXT).pack(anchor="w", padx=12, pady=(8,4))
        entry_qtd = tk.Entry(j, width=12); entry_qtd.insert(0, str(qtd)); entry_qtd.pack(padx=12)

        def salvar(event=None):
            novo_nome = entry_nome.get().strip(); qtd_str = entry_qtd.get().strip()
            if not novo_nome or not qtd_str: messagebox.showerror("Erro", "Preencha todos os campos."); return
            try:
                nova_qtd = int(qtd_str); 
                if nova_qtd < 0: raise ValueError()
            except:
                messagebox.showerror("Erro", "Quantidade inválida."); return
            atualizar_produto(self.conn, tabela, cod, nome=novo_nome, quantidade=nova_qtd)
            try: registrar_log(self.conn, self.usuario, f"EDIT:{tabela}:{cod}")
            except: pass
            messagebox.showinfo("Sucesso", "Produto atualizado."); j.destroy(); callback()

        tk.Button(j, text="Salvar", bg="#4CAF50", fg="white", command=salvar).pack(pady=10)
        entry_qtd.bind("<Return>", salvar)

    # janela baixa
    def _janela_baixa_estoque(self, codigo, tabela, callback):
        prod = buscar_produto(self.conn, tabela, codigo)
        if not prod: messagebox.showerror("Erro", "Produto não encontrado."); return
        cod, nome, qtd_atual = prod
        j = tk.Toplevel(self.root); j.title(f"Dar Baixa — {cod}"); j.geometry("360x200"); j.configure(bg=self.COR_BG)
        tk.Label(j, text=f"{nome} (Atual: {qtd_atual})", bg=self.COR_BG, fg=self.COR_ACCENT).pack(pady=10)
        entry_baixa = tk.Entry(j, width=12); entry_baixa.pack(pady=6)

        def confirmar(event=None):
            try:
                baixa = int(entry_baixa.get())
                if baixa <= 0 or baixa > qtd_atual: raise ValueError()
            except:
                messagebox.showerror("Erro", "Quantidade inválida."); return

            nova = qtd_atual - baixa
            atualizar_produto(self.conn, tabela, cod, quantidade=nova)
            registrar_movimentacao(self.conn, tabela, cod, "saida", baixa)
            try: registrar_log(self.conn, self.usuario, f"BAIXA:{tabela}:{cod}:{baixa}")
            except: pass

            messagebox.showinfo("Sucesso", f"Baixa aplicada. Novo estoque: {nova}")
            j.destroy(); callback()

        tk.Button(j, text="Confirmar", bg=self.COR_ACCENT, fg="black", command=confirmar).pack(pady=8)
        entry_baixa.bind("<Return>", confirmar)

    # -------------------------
    # Aba Formulação (químicos)
    # -------------------------
    def _montar_aba_formulacao(self, frame):
        tk.Label(frame, text="Formulação", bg=self.COR_BG, fg=self.COR_ACCENT, font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=6)
        card = tk.LabelFrame(frame, text="Cadastro de Formulação", bg=self.COR_BG, fg=self.COR_ACCENT, padx=12, pady=12)
        card.pack(fill="x", padx=12, pady=8)

        tk.Label(card, text="Código:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=0, column=0, sticky="w", padx=6, pady=6)
        entry_cod = tk.Entry(card, width=18); entry_cod.grid(row=0, column=1, padx=6, pady=6)
        tk.Label(card, text="Nome:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=1, column=0, sticky="w", padx=6, pady=6)
        entry_nome = tk.Entry(card, width=44); entry_nome.grid(row=1, column=1, columnspan=2, padx=6, pady=6)
        tk.Label(card, text="Densidade:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=2, column=0, sticky="w", padx=6, pady=6)
        entry_dens = tk.Entry(card, width=12); entry_dens.grid(row=2, column=1, sticky="w", padx=6, pady=6)
        unit_combo = ttk.Combobox(card, values=("kg/L", "g/cm³", "kg/m³"), width=8, state="readonly"); unit_combo.current(0); unit_combo.grid(row=2, column=2, padx=6)
        tk.Label(card, text="Litros:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=3, column=0, sticky="w", padx=6, pady=6)
        entry_litros = tk.Entry(card, width=12); entry_litros.grid(row=3, column=1, sticky="w", padx=6, pady=6)
        tk.Label(card, text="Local:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=0, column=3, sticky="w", padx=8, pady=6)
        entry_local = tk.Entry(card, width=20); entry_local.grid(row=0, column=4, padx=6, pady=6)
        tk.Label(card, text="Lote:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=1, column=3, sticky="w", padx=8, pady=6)
        entry_lote = tk.Entry(card, width=20); entry_lote.grid(row=1, column=4, padx=6, pady=6)
        tk.Label(card, text="Validade (YYYY-MM-DD):", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=2, column=3, sticky="w", padx=8, pady=6)
        entry_validade = tk.Entry(card, width=16); entry_validade.grid(row=2, column=4, padx=6, pady=6)

        lbl_kilos = tk.Label(card, text="Peso (Kg): —", bg=self.COR_BG, fg=self.COR_ACCENT, font=("Arial", 11, "bold"))
        lbl_kilos.grid(row=4, column=0, columnspan=3, pady=(8,4), sticky="w")

        def converter_para_kg_por_l(dens_val, unidade):
            if unidade == "kg/L": return dens_val
            if unidade == "g/cm³": return dens_val
            if unidade == "kg/m³": return dens_val * 0.001
            return dens_val

        def calc_peso(event=None):
            try:
                dens = float(entry_dens.get()) if entry_dens.get().strip() else 0.0
                litros = float(entry_litros.get()) if entry_litros.get().strip() else 0.0
                dk = converter_para_kg_por_l(dens, unit_combo.get())
                lbl_kilos.config(text=f"Peso (Kg): {dk * litros:.3f}")
            except:
                lbl_kilos.config(text="Peso (Kg): —")

        entry_dens.bind("<KeyRelease>", calc_peso)
        entry_litros.bind("<KeyRelease>", calc_peso)
        unit_combo.bind("<<ComboboxSelected>>", calc_peso)

        def salvar_formulacao(event=None):
            codigo = entry_cod.get().strip(); nome = entry_nome.get().strip()
            local = entry_local.get().strip() or None; lote = entry_lote.get().strip() or None
            validade = entry_validade.get().strip() or None

            if validade:
                try: datetime.strptime(validade, "%Y-%m-%d")
                except: messagebox.showerror("Erro", "Validade inválida."); return

            try:
                dens = float(entry_dens.get()) if entry_dens.get().strip() else 0.0
                litros = float(entry_litros.get()) if entry_litros.get().strip() else 0.0
            except:
                messagebox.showerror("Erro", "Densidade ou Litros inválidos."); return

            unidade = unit_combo.get() or "kg/L"
            dk = converter_para_kg_por_l(dens, unidade)
            kilos = dk * litros

            if not codigo or not nome:
                messagebox.showerror("Erro", "Código e Nome são obrigatórios."); return

            ok = inserir_quimico(self.conn, codigo, nome, dk, unidade, litros, kilos, local, lote, validade)
            if not ok:
                messagebox.showerror("Erro", "Código já existe."); return

            try: registrar_log(self.conn, self.usuario, f"CAD_QUIM:{codigo}")
            except: pass

            messagebox.showinfo("Sucesso", "Formulação cadastrada.")
            entry_cod.delete(0, tk.END); entry_nome.delete(0, tk.END); entry_dens.delete(0, tk.END)
            entry_litros.delete(0, tk.END); entry_local.delete(0, tk.END); entry_lote.delete(0, tk.END); entry_validade.delete(0, tk.END)
            lbl_kilos.config(text="Peso (Kg): —")
            atualizar()

        tk.Button(card, text="Salvar", bg=self.COR_ACCENT, fg="black", command=salvar_formulacao).grid(row=5, column=0, pady=8)
        for e in (entry_cod, entry_nome, entry_dens, entry_litros, entry_local, entry_lote, entry_validade):
            e.bind("<Return>", salvar_formulacao)

        # Busca e tabela
        barra = tk.Frame(frame, bg=self.COR_BG); barra.pack(fill="x", padx=12, pady=(8,2))
        tk.Label(barra, text="Buscar:", bg=self.COR_BG, fg=self.COR_TEXT).pack(side="left", padx=6)
        entry_busca = tk.Entry(barra, width=44); entry_busca.pack(side="left", padx=4)
        def pesquisar(event=None): atualizar(entry_busca.get().strip())
        tk.Button(barra, text="Pesquisar", bg=self.COR_PRIMARY, fg="white", command=pesquisar).pack(side="left", padx=6)
        tk.Button(barra, text="Mostrar Todos", bg="#607D8B", fg="white", command=lambda: atualizar()).pack(side="left", padx=6)
        entry_busca.bind("<Return>", pesquisar)

        tree = ttk.Treeview(frame, columns=("codigo","nome","densidade","litros","kilos","validade"), show="headings", height=14)
        for col, txt in [("codigo","Código"),("nome","Nome"),("densidade","Dens (kg/L)"),("litros","Litros"),("kilos","Kilos"),("validade","Validade")]:
            tree.heading(col, text=txt)
        tree.column("codigo", width=140); tree.column("nome", width=360); tree.column("densidade", width=120, anchor="center")
        tree.column("litros", width=100, anchor="center"); tree.column("kilos", width=100, anchor="center"); tree.column("validade", width=120, anchor="center")
        tree.tag_configure("vencido", background="#FFCDD2"); tree.tag_configure("proximo", background="#FFF9C4")
        tree.pack(fill="both", expand=True, padx=12, pady=8)

        def atualizar(filtro=None):
            tree.delete(*tree.get_children())
            dados = listar_quimicos(self.conn, filtro)
            for cod, nome, dens, unidade, litros, kilos, local, lote, validade in dados:
                tag = ""
                if validade:
                    try:
                        dias = (datetime.strptime(validade, "%Y-%m-%d").date() - date.today()).days
                        if dias < 0: tag = "vencido"
                        elif dias <= VALIDADE_ALERT_DIAS: tag = "proximo"
                    except: pass
                tree.insert("", "end", values=(cod, nome, f"{dens:.4f}", f"{litros:.3f}", f"{kilos:.3f}", validade or ""), tags=(tag,))

        def editar_formulacao():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Aviso", "Selecione uma formulação."); return
            codigo = tree.item(sel[0], "values")[0]
            self._janela_editar_formulacao(codigo, atualizar)

        def remover_formulacao():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Aviso", "Selecione uma formulação."); return
            codigo, nome = tree.item(sel[0], "values")[0], tree.item(sel[0], "values")[1]
            if messagebox.askyesno("Confirmar", f"Remover '{nome}' (código {codigo})?"):
                remover_quimico(self.conn, codigo)
                try: registrar_log(self.conn, self.usuario, f"REM_QUIM:{codigo}")
                except: pass
                atualizar()

        bar = tk.Frame(frame, bg=self.COR_BG); bar.pack(fill="x", padx=12, pady=6)
        tk.Button(bar, text="Editar", bg="#4CAF50", fg="white", command=editar_formulacao).pack(side="left", padx=6)
        tk.Button(bar, text="Remover", bg="#D32F2F", fg="white", command=remover_formulacao).pack(side="left", padx=6)
        tk.Button(bar, text="Atualizar", bg="#607D8B", fg="white", command=lambda: atualizar()).pack(side="right", padx=6)

        self.atualizar_formulacao = atualizar
        atualizar()

    def _janela_editar_formulacao(self, codigo, callback):
        cur = self.conn.cursor()
        cur.execute("SELECT codigo, nome, densidade_kg_l, unidade_origem, litros, kilos, local_armazenamento, lote, validade FROM produtos_quimicos WHERE codigo = ?", (codigo,))
        row = cur.fetchone()
        if not row: messagebox.showerror("Erro", "Formulação não encontrada."); return
        cod, nome, dens, unidade, litros, kilos, local, lote, validade = row

        j = tk.Toplevel(self.root); j.title(f"Editar — {cod}"); j.geometry("640x360"); j.configure(bg=self.COR_BG)
        frame = tk.Frame(j, bg=self.COR_BG); frame.pack(fill="both", expand=True, padx=12, pady=12)

        tk.Label(frame, text="Código:", bg=self.COR_BG, fg=self.COR_ACCENT).grid(row=0, column=0, sticky="w")
        tk.Label(frame, text=cod, bg=self.COR_BG, fg=self.COR_TEXT).grid(row=0, column=1, sticky="w")
        tk.Label(frame, text="Nome:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=1, column=0, sticky="w", pady=4)
        entry_nome = tk.Entry(frame, width=40); entry_nome.grid(row=1, column=1, pady=4); entry_nome.insert(0, nome)
        tk.Label(frame, text="Densidade:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=2, column=0, sticky="w", pady=4)
        entry_dens = tk.Entry(frame, width=12); entry_dens.grid(row=2, column=1, sticky="w", pady=4); entry_dens.insert(0, f"{dens:.4f}" if dens is not None else "0")
        unit_combo = ttk.Combobox(frame, values=("kg/L","g/cm³","kg/m³"), width=8, state="readonly"); unit_combo.set(unidade if unidade else "kg/L"); unit_combo.grid(row=2, column=2, padx=8, pady=4)
        tk.Label(frame, text="Litros:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=3, column=0, sticky="w", pady=4)
        entry_litros = tk.Entry(frame, width=12); entry_litros.grid(row=3, column=1, sticky="w", pady=4); entry_litros.insert(0, f"{litros:.3f}" if litros is not None else "0")
        tk.Label(frame, text="Local:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=4, column=0, sticky="w", pady=4)
        entry_local = tk.Entry(frame, width=30); entry_local.grid(row=4, column=1, pady=4); entry_local.insert(0, local or "")
        tk.Label(frame, text="Lote:", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=5, column=0, sticky="w", pady=4)
        entry_lote = tk.Entry(frame, width=20); entry_lote.grid(row=5, column=1, pady=4); entry_lote.insert(0, lote or "")
        tk.Label(frame, text="Validade (YYYY-MM-DD):", bg=self.COR_BG, fg=self.COR_TEXT).grid(row=6, column=0, sticky="w", pady=4)
        entry_validade = tk.Entry(frame, width=16); entry_validade.grid(row=6, column=1, pady=4); entry_validade.insert(0, validade or "")
        lbl_kilos = tk.Label(frame, text=f"Peso (Kg): {kilos:.3f}" if kilos is not None else "Peso (Kg): —", bg=self.COR_BG, fg=self.COR_ACCENT)
        lbl_kilos.grid(row=7, column=0, columnspan=3, pady=8, sticky="w")

        def converter(dens, unidade):
            if unidade == "kg/L": return dens
            if unidade == "g/cm³": return dens
            if unidade == "kg/m³": return dens * 0.001
            return dens

        def atualizar_peso(event=None):
            try:
                dv = float(entry_dens.get())
                lv = float(entry_litros.get())
                u = unit_combo.get() or "kg/L"
                dk = converter(dv, u)
                lbl_kilos.config(text=f"Peso (Kg): {dk * lv:.3f}")
            except:
                lbl_kilos.config(text="Peso (Kg): —")

        entry_dens.bind("<KeyRelease>", atualizar_peso); entry_litros.bind("<KeyRelease>", atualizar_peso)
        unit_combo.bind("<<ComboboxSelected>>", atualizar_peso)

        def salvar_edit(event=None):
            novo_nome = entry_nome.get().strip()
            try:
                dv = float(entry_dens.get()) if entry_dens.get().strip() else 0.0
                lv = float(entry_litros.get()) if entry_litros.get().strip() else 0.0
            except:
                messagebox.showerror("Erro", "Densidade ou litros inválidos."); return
            u = unit_combo.get() or "kg/L"
            nk = converter(dv, u) * lv
            localv = entry_local.get().strip() or None
            lotev = entry_lote.get().strip() or None
            validadev = entry_validade.get().strip() or None
            if validadev:
                try: datetime.strptime(validadev := validadev, "%Y-%m-%d")
                except: messagebox.showerror("Erro", "Validade inválida. Use YYYY-MM-DD."); return
            else: validadev = None

            atualizar_quimico(self.conn, cod, nome=novo_nome, densidade=converter(dv, u), unidade=u, litros=lv, kilos=nk, local=localv, lote=lotev, validade=validadev)
            try: registrar_log(self.conn, self.usuario, f"EDIT_QUIM:{cod}")
            except: pass
            messagebox.showinfo("Sucesso", "Formulação atualizada."); j.destroy(); callback()

        tk.Button(frame, text="Salvar", bg="#4CAF50", fg="white", command=salvar_edit).grid(row=8, column=0, pady=10)


    # -------------------------
    # Aba Relatórios (ampliada)
    # -------------------------
    def _montar_aba_relatorios(self, frame):
        tk.Label(frame, text="Relatórios — Visualização", bg=self.COR_BG, fg=self.COR_ACCENT, font=("Arial", 12, "bold")).pack(anchor="w", padx=12, pady=(12,6))

        # caixas principais
        boxes = [
            ("produtos", "Estoque Principal"),
            ("produtos_epis", "Estoque EPI'S"),
            ("produtos_rotulos", "Rótulos / Sleeve"),
            ("produtos_quimicos", "Formulação")
        ]

        for tabela, nome in boxes:
            box = tk.LabelFrame(frame, text=nome, bg=self.COR_BG, fg=self.COR_TEXT, padx=8, pady=8); box.pack(fill="x", padx=12, pady=6)
            tk.Button(box, text="Visualizar Relatório", bg="#607D8B", fg="white", command=lambda t=tabela: self._abrir_relatorio(t)).pack(side="left", padx=8)
            if tabela in ("produtos","produtos_epis","produtos_rotulos"):
                tk.Button(box, text="Saídas (Semana)", bg="#FF8A65", fg="black", command=lambda t=tabela: self._abrir_relatorio_saidas(t, 7)).pack(side="left", padx=6)
                tk.Button(box, text="Saídas (Mês)", bg="#FF7043", fg="white", command=lambda t=tabela: self._abrir_relatorio_saidas(t, 30)).pack(side="left", padx=6)

        # HISTÓRICO DE MOVIMENTAÇÕES (botão separado)
        logs_box = tk.LabelFrame(frame, text="Histórico / Logs", bg=self.COR_BG, fg=self.COR_TEXT, padx=8, pady=8); logs_box.pack(fill="x", padx=12, pady=6)
        tk.Button(logs_box, text="Ver Movimentações (todas)", bg="#455A64", fg="white", command=lambda: self._abrir_relatorio_movimentacoes(None, None, None)).pack(side="left", padx=8)
        tk.Button(logs_box, text="Ver Logs do Sistema", bg="#37474F", fg="white", command=self._abrir_logs).pack(side="left", padx=8)

    # visualizar relatório simples
    def _abrir_relatorio(self, tabela):
        j = tk.Toplevel(self.root); j.title(f"Relatório — {tabela}"); j.geometry("920x520"); j.configure(bg=self.COR_BG)
        tk.Label(j, text=f"Relatório — {tabela}", bg=self.COR_BG, fg=self.COR_ACCENT, font=("Arial", 12, "bold")).pack(anchor="w", padx=12, pady=8)
        if tabela == "produtos_quimicos":
            cols = ("codigo","nome","densidade","unidade","litros","kilos","local","lote","validade")
            tree = ttk.Treeview(j, columns=cols, show="headings")
            for col, txt in [("codigo","Código"),("nome","Nome"),("densidade","Dens (kg/L)"),("unidade","Unid"),("litros","Litros"),("kilos","Kilos"),("local","Local"),("lote","Lote"),("validade","Validade")]:
                tree.heading(col, text=txt)
            tree.pack(fill="both", expand=True, padx=12, pady=8)
            for codigo, nome, dens, unidade, litros, kilos, local, lote, validade in listar_quimicos(self.conn):
                tree.insert("", "end", values=(codigo, nome, f"{dens:.4f}", unidade, f"{litros:.3f}", f"{kilos:.3f}", local or "", lote or "", validade or ""))
        else:
            cols = ("codigo","nome","quantidade"); tree = ttk.Treeview(j, columns=cols, show="headings")
            tree.heading("codigo", text="Código"); tree.heading("nome", text="Nome"); tree.heading("quantidade", text="Quantidade")
            tree.pack(fill="both", expand=True, padx=12, pady=8)
            for cod, nome, qtd in listar_produtos(self.conn, tabela=tabela):
                tree.insert("", "end", values=(cod, nome, qtd))
        tk.Button(j, text="Fechar", bg="#999", fg="white", command=j.destroy).pack(pady=8)

    # Relatório de saídas por período
    def _abrir_relatorio_saidas(self, tabela, dias):
        j = tk.Toplevel(self.root); j.title(f"Saídas últimos {dias} dias — {tabela}"); j.geometry("820x480"); j.configure(bg=self.COR_BG)
        tk.Label(j, text=f"Saídas — últimos {dias} dias — {tabela}", bg=self.COR_BG, fg=self.COR_ACCENT, font=("Arial", 12, "bold")).pack(anchor="w", padx=12, pady=8)
        cols = ("codigo","nome","total_saida")
        tree = ttk.Treeview(j, columns=cols, show="headings")
        tree.heading("codigo", text="Código"); tree.heading("nome", text="Nome"); tree.heading("total_saida", text="Total Saída")
        tree.column("codigo", width=140); tree.column("nome", width=420); tree.column("total_saida", width=120, anchor="center")
        tree.pack(fill="both", expand=True, padx=12, pady=8)
        since = (date.today() - timedelta(days=dias-1)).isoformat()
        cur = self.conn.cursor()
        cur.execute("""
            SELECT codigo, SUM(quantidade) FROM movimentacoes
            WHERE tabela = ? AND tipo = 'saida' AND data >= ?
            GROUP BY codigo
            ORDER BY SUM(quantidade) DESC
        """, (tabela, since))
        rows = cur.fetchall()
        for codigo, total in rows:
            nome = ""
            prod = buscar_produto(self.conn, tabela, codigo)
            if prod: nome = prod[1]
            tree.insert("", "end", values=(codigo, nome, total))
        def on_select(event=None):
            sel = tree.selection()
            if sel: btn_ver_item.config(state="normal")
            else: btn_ver_item.config(state="disabled")
        def abrir_detalhes_item():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Aviso", "Selecione um item."); return
            codigo = tree.item(sel[0], "values")[0]
            self._abrir_relatorio_movimentacoes(tabela, codigo, since)
        bot_frame = tk.Frame(j, bg=self.COR_BG); bot_frame.pack(fill="x", padx=12, pady=(0,12))
        btn_ver_item = tk.Button(bot_frame, text="Ver Movimentações do Item", bg="#607D8B", fg="white", state="disabled", command=abrir_detalhes_item); btn_ver_item.pack(side="left", padx=6)
        btn_ver_todas = tk.Button(bot_frame, text="Ver Todas Movimentações", bg="#607D8B", fg="white", command=lambda: self._abrir_relatorio_movimentacoes(tabela, None, since)); btn_ver_todas.pack(side="left", padx=6)
        tree.bind("<<TreeviewSelect>>", on_select)
        tk.Button(bot_frame, text="Fechar", bg="#999", fg="white", command=j.destroy).pack(side="right", padx=6)

    # Detalhes de movimentações (já existente)
    def _abrir_relatorio_movimentacoes(self, tabela, codigo=None, since=None):
        title = f"Movimentações — {tabela or 'Todas'}"
        if codigo: title += f" — {codigo}"
        j = tk.Toplevel(self.root); j.title(title); j.geometry("760x460"); j.configure(bg=self.COR_BG)
        hdr_text = f"Movimentações — {tabela or 'Todas'}"
        if codigo:
            prod = buscar_produto(self.conn, tabela, codigo)
            nome = prod[1] if prod else ""
            hdr_text += f" — {codigo} {nome}"
        tk.Label(j, text=hdr_text, bg=self.COR_BG, fg=self.COR_ACCENT, font=("Arial", 12, "bold")).pack(anchor="w", padx=12, pady=8)
        cols = ("data","tipo","quantidade","codigo","nome")
        tree = ttk.Treeview(j, columns=cols, show="headings")
        tree.heading("data", text="Data"); tree.heading("tipo", text="Tipo"); tree.heading("quantidade", text="Quantidade")
        tree.heading("codigo", text="Código"); tree.heading("nome", text="Nome")
        tree.column("data", width=120, anchor="center"); tree.column("tipo", width=100, anchor="center"); tree.column("quantidade", width=100, anchor="center")
        tree.column("codigo", width=140); tree.column("nome", width=260)
        tree.pack(fill="both", expand=True, padx=12, pady=8)
        cur = self.conn.cursor()
        if since:
            if codigo:
                cur.execute("SELECT data, tipo, quantidade FROM movimentacoes WHERE tabela = ? AND codigo = ? AND data >= ? ORDER BY data DESC, id DESC", (tabela, codigo, since))
            else:
                cur.execute("SELECT data, tipo, quantidade, codigo FROM movimentacoes WHERE tabela = ? AND data >= ? ORDER BY data DESC, id DESC", (tabela, since))
        else:
            if codigo:
                cur.execute("SELECT data, tipo, quantidade FROM movimentacoes WHERE tabela = ? AND codigo = ? ORDER BY data DESC, id DESC", (tabela, codigo))
            else:
                cur.execute("SELECT data, tipo, quantidade, codigo FROM movimentacoes WHERE tabela = ? ORDER BY data DESC, id DESC", (tabela,))
        rows = cur.fetchall()
        for row in rows:
            if codigo:
                data_str, tipo, quantidade = row; cod = codigo
            else:
                data_str, tipo, quantidade, cod = row
            prod = buscar_produto(self.conn, tabela, cod) if tabela else (None)
            nome = prod[1] if prod else ""
            tree.insert("", "end", values=(data_str, tipo, quantidade, cod, nome))
        tk.Button(j, text="Fechar", bg="#999", fg="white", command=j.destroy).pack(pady=8)

    # -------------------------
    # Logs do sistema (visualizar)
    # -------------------------
    def _abrir_logs(self):
        j = tk.Toplevel(self.root); j.title("Logs do Sistema"); j.geometry("820x520"); j.configure(bg=self.COR_BG)
        tk.Label(j, text="Logs do Sistema (usuário, data, ação)", bg=self.COR_BG, fg=self.COR_ACCENT, font=("Arial", 12, "bold")).pack(anchor="w", padx=12, pady=8)

        top = tk.Frame(j, bg=self.COR_BG); top.pack(fill="x", padx=12, pady=(0,8))
        tk.Label(top, text="Buscar usuário:", bg=self.COR_BG, fg=self.COR_TEXT).pack(side="left", padx=(0,6))
        entry_user = tk.Entry(top, width=20); entry_user.pack(side="left", padx=6)
        tk.Button(top, text="Filtrar", bg=self.COR_PRIMARY, fg="white", command=lambda: carregar_logs(entry_user.get().strip())).pack(side="left", padx=6)
        tk.Button(top, text="Mostrar Todos", bg="#607D8B", fg="white", command=lambda: carregar_logs(None)).pack(side="left", padx=6)

        cols = ("usuario","data","acao")
        tree = ttk.Treeview(j, columns=cols, show="headings")
        tree.heading("usuario", text="Usuário"); tree.heading("data", text="Data"); tree.heading("acao", text="Ação")
        tree.column("usuario", width=140); tree.column("data", width=180); tree.column("acao", width=480)
        tree.pack(fill="both", expand=True, padx=12, pady=8)

        def carregar_logs(usuario_filtro=None):
            tree.delete(*tree.get_children())
            cur = self.conn.cursor()
            if usuario_filtro:
                cur.execute("SELECT usuario, data, acao FROM logs WHERE usuario LIKE ? ORDER BY id DESC LIMIT 1000", (f"%{usuario_filtro}%",))
            else:
                cur.execute("SELECT usuario, data, acao FROM logs ORDER BY id DESC LIMIT 1000")
            for u, d, a in cur.fetchall():
                tree.insert("", "end", values=(u, d, a))

        carregar_logs(None)
        tk.Button(j, text="Fechar", bg="#999", fg="white", command=j.destroy).pack(pady=8)


    # evento troca aba
    def _on_tab_changed(self, event):
        aba_text = self.notebook.tab(self.notebook.select(), "text")
        if aba_text == "Formulação":
            vencidos, proximos = verificar_validade_quimicos(self.conn)
            if vencidos or proximos:
                self._mostrar_alerta_validade(vencidos, proximos)
            if hasattr(self, "atualizar_formulacao"):
                self.atualizar_formulacao()

    def _mostrar_alerta_validade(self, vencidos, proximos):
        j = tk.Toplevel(self.root); j.title("Alerta de Validade — Formulação"); j.geometry("540x420"); j.configure(bg=self.COR_BG)
        tk.Label(j, text="⚠️ Alerta de Validade", bg=self.COR_PRIMARY, fg=self.COR_ACCENT, font=("Arial", 14, "bold")).pack(fill="x", pady=8)
        body = tk.Frame(j, bg=self.COR_BG); body.pack(fill="both", expand=True, padx=12, pady=6)
        if vencidos:
            box_v = tk.LabelFrame(body, text=f"Vencidos ({len(vencidos)})", bg="#FFEBEE", fg="#B71C1C", padx=8, pady=8); box_v.pack(fill="x", pady=6)
            for nome, validade in vencidos: tk.Label(box_v, text=f"{nome} — {validade}", bg="#FFEBEE", fg="#B71C1C").pack(anchor="w")
        if proximos:
            box_p = tk.LabelFrame(body, text=f"A vencer (≤ {VALIDADE_ALERT_DIAS} dias) ({len(proximos)})", bg="#FFFDE7", fg="#F57F17", padx=8, pady=8); box_p.pack(fill="x", pady=6)
            for nome, validade, dias in proximos: tk.Label(box_p, text=f"{nome} — {validade} ({dias} dias)", bg="#FFFDE7", fg="#F57F17").pack(anchor="w")
        tk.Button(j, text="Fechar", bg="#607D8B", fg="white", command=j.destroy).pack(pady=8)


# função para o login chamar
def abrir_sistema_principal(conn, usuario, nivel):
    root = tk.Tk()
    app = SistemaEstoque(root, conn, usuario, nivel)
    root.mainloop()
