import os
import shutil
from datetime import datetime
from tkinter import messagebox

# Caminhos padrão
DB_FILE = "database/estoque.db"
BACKUP_DIR = "database/backups"
SCRIPT_FILE = "main.py"     # nome do arquivo principal (pode alterar se quiser)



# ============================================
#   Garantir que a pasta de backup exista
# ============================================
def garantir_pasta_backup():
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR, exist_ok=True)



# ============================================
#   Backup Automático ao sair do sistema
# ============================================
def backup_automatico():

    garantir_pasta_backup()

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    destino_db = os.path.join(BACKUP_DIR, f"backup_{timestamp}.db")

    try:
        shutil.copy2(DB_FILE, destino_db)

        # Opcional — salvar cópia do script principal
        try:
            if os.path.exists(SCRIPT_FILE):
                shutil.copy2(SCRIPT_FILE, os.path.join(BACKUP_DIR, f"{SCRIPT_FILE}_{timestamp}"))
        except:
            pass

        return destino_db

    except Exception as e:
        print("Erro no backup automático:", e)
        return None



# ============================================
#   Backup Manual pelo menu
# ============================================
def backup_manual():
    garantir_pasta_backup()

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    destino = os.path.join(BACKUP_DIR, f"backup_manual_{timestamp}.db")

    try:
        shutil.copy2(DB_FILE, destino)
        messagebox.showinfo("Backup", f"Backup criado com sucesso:\n{destino}")
    except Exception as e:
        messagebox.showerror("Backup", f"Erro ao criar backup:\n{e}")
