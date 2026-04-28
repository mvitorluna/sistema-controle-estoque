from modules.database import conectar_banco
from modules.ui_login import TelaLogin
from modules.ui_main import abrir_sistema_principal
import tkinter as tk

def iniciar_sistema():
    conn = conectar_banco()

    root = tk.Tk()
    root.title("Login - Sistema BR Brasil")
    root.geometry("420x300")
    root.configure(bg="#07153a")

    def entrar(usuario, nivel):
        root.destroy()
        abrir_sistema_principal(conn, usuario, nivel)

    TelaLogin(root, conn, entrar)
    root.mainloop()


if __name__ == "__main__":
    iniciar_sistema()
