# ui_login.py — Tela de Login (estilo original, compatível com main.py)
import os
import tkinter as tk
from tkinter import ttk, messagebox

LOGO_FILE = os.path.join(os.path.dirname(__file__), "..", "assets", "35446ce0-8402-4d89-9a89-a08391f1de2d.png")

class TelaLogin:
    def __init__(self, root, conn, callback_entrar):
        """
        root: janela Tk já criada (main.py fornece)
        conn: conexão sqlite (conectar_banco())
        callback_entrar: função (usuario, nivel) que abre a interface principal
        """
        self.root = root
        self.conn = conn
        self.callback_entrar = callback_entrar

        # janela já criada pelo main.py -> apenas configurar
        self.root.title("Login — Sistema de Estoque")
        try:
            self.root.geometry("420x320")
        except:
            pass
        self.root.configure(bg="#07153a")

        # logo (se existir)
        self.logo_imgtk = None
        try:
            from PIL import Image, ImageTk
            logo_path = os.path.normpath(LOGO_FILE)
            if os.path.exists(logo_path):
                img = Image.open(logo_path)
                img.thumbnail((180, 80))
                self.logo_imgtk = ImageTk.PhotoImage(img)
                tk.Label(self.root, image=self.logo_imgtk, bg="#07153a").pack(pady=(12,4))
        except Exception:
            # pillow não instalado ou falha -> ignora
            pass

        tk.Label(self.root, text="LOGIN", fg="#ffd200", bg="#07153a", font=("Arial", 18, "bold")).pack(pady=6)

        frame = tk.Frame(self.root, bg="#07153a")
        frame.pack(pady=6)

        tk.Label(frame, text="Usuário:", bg="#07153a", fg="white").grid(row=0, column=0, sticky="w", pady=6, padx=6)
        self.entry_user = tk.Entry(frame, width=34)
        self.entry_user.grid(row=0, column=1, pady=6, padx=6)

        tk.Label(frame, text="Senha:", bg="#07153a", fg="white").grid(row=1, column=0, sticky="w", pady=6, padx=6)
        self.entry_pass = tk.Entry(frame, width=34, show="●")
        self.entry_pass.grid(row=1, column=1, pady=6, padx=6)

        btn_frame = tk.Frame(self.root, bg="#07153a")
        btn_frame.pack(pady=8)

        tk.Button(btn_frame, text="Entrar", width=18, bg="#ffd200", fg="black", command=self.validar).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Cadastrar Novo Usuário", bg="#0f2b5f", fg="white", command=self.abrir_cadastro).pack(side="left", padx=6)

        # Enter para logar
        self.entry_pass.bind("<Return>", lambda e: self.validar())
        self.entry_user.bind("<Return>", lambda e: self.validar())

    def validar(self):
        usuario = self.entry_user.get().strip()
        senha = self.entry_pass.get().strip()
        if not usuario or not senha:
            messagebox.showerror("Erro", "Preencha usuário e senha.")
            return

        cur = self.conn.cursor()
        cur.execute("SELECT senha, nivel, ativo FROM usuarios WHERE usuario=?", (usuario,))
        row = cur.fetchone()
        if row and row[0] == senha and (row[2] is None or row[2] == 1):
            nivel = row[1]
            # atualizar last_login e registrar log
            now = datetime_now_str()
            try:
                self.conn.execute("UPDATE usuarios SET last_login=? WHERE usuario=?", (now, usuario))
                self.conn.execute("INSERT INTO logs (usuario, data, acao) VALUES (?, ?, ?)",
                                  (usuario, now, "LOGIN"))
                self.conn.commit()
            except:
                pass
            # chama callback fornecido pelo main.py
            self.callback_entrar(usuario, nivel)
        elif row and (row[2] is not None and row[2] == 0):
            messagebox.showerror("Erro", "Usuário bloqueado.")
        else:
            messagebox.showerror("Erro", "Usuário ou senha incorretos.")

    def abrir_cadastro(self):
        # janela de cadastro simples (mantém estilo)
        cad = tk.Toplevel(self.root)
        cad.title("Cadastrar Usuário")
        cad.geometry("360x300")
        cad.configure(bg="#07153a")

        tk.Label(cad, text="Novo Usuário", bg="#07153a", fg="#ffd200", font=("Arial", 14, "bold")).pack(pady=10)
        frame = tk.Frame(cad, bg="#07153a"); frame.pack(pady=6)

        tk.Label(frame, text="Usuário:", bg="#07153a", fg="white").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        e_user = tk.Entry(frame, width=28); e_user.grid(row=0, column=1, pady=4, padx=6)
        tk.Label(frame, text="Senha:", bg="#07153a", fg="white").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        e_pass = tk.Entry(frame, width=28, show="●"); e_pass.grid(row=1, column=1, pady=4, padx=6)
        tk.Label(frame, text="Confirmar senha:", bg="#07153a", fg="white").grid(row=2, column=0, sticky="w", padx=6, pady=4)
        e_pass2 = tk.Entry(frame, width=28, show="●"); e_pass2.grid(row=2, column=1, pady=4, padx=6)
        tk.Label(frame, text="Nível:", bg="#07153a", fg="white").grid(row=3, column=0, sticky="w", padx=6, pady=4)
        combo = ttk.Combobox(frame, values=["ADMIN", "OPERADOR"], state="readonly", width=25); combo.grid(row=3, column=1, pady=4, padx=6); combo.current(1)

        def salvar():
            u = e_user.get().strip(); s = e_pass.get().strip(); s2 = e_pass2.get().strip(); n = combo.get()
            if not u or not s or not s2:
                messagebox.showerror("Erro", "Preencha todos os campos."); return
            if s != s2:
                messagebox.showerror("Erro", "Senhas não conferem."); return
            if len(s) < 3:
                messagebox.showerror("Erro", "Senha muito curta."); return
            try:
                self.conn.execute("INSERT INTO usuarios (usuario, senha, nivel, created_at, ativo) VALUES (?, ?, ?, ?, ?)",
                                  (u, s, n, datetime_now_str(), 1))
                self.conn.commit()
                self.conn.execute("INSERT INTO logs (usuario, data, acao) VALUES (?, ?, ?)", (u, datetime_now_str(), "CAD_USR"))
                self.conn.commit()
                messagebox.showinfo("Sucesso", "Usuário cadastrado.")
                cad.destroy()
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível cadastrar: {e}")

        tk.Button(cad, text="Salvar", bg="#ffd200", fg="black", width=16, command=salvar).pack(pady=10)


# helper
def datetime_now_str():
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
