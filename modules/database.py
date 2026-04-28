# database.py — Banco de Dados Unificado

import sqlite3
from datetime import datetime, date

DB_FILE = "database/estoque.db"


# ============================================================
# CONECTAR BANCO E CRIAR TABELAS
# ============================================================
def conectar_banco():
    conn = sqlite3.connect(DB_FILE)

    # --- Tabela de usuários ---
    conn.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            usuario TEXT PRIMARY KEY,
            senha TEXT NOT NULL,
            nivel TEXT NOT NULL,
            created_at TEXT,
            last_login TEXT,
            ativo INTEGER DEFAULT 1
        )
    """)

    # Criar admin padrão se não existir
    cur = conn.cursor()
    cur.execute("SELECT usuario FROM usuarios WHERE usuario='admin'")
    if not cur.fetchone():
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute("""
            INSERT INTO usuarios (usuario, senha, nivel, created_at, ativo)
            VALUES ('admin', '123', 'ADMIN', ?, 1)
        """, (now,))
        conn.commit()

    # --- Estoque comum ---
    conn.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            codigo TEXT PRIMARY KEY,
            nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL
        )
    """)

    # --- EPI ---
    conn.execute("""
        CREATE TABLE IF NOT EXISTS produtos_epis (
            codigo TEXT PRIMARY KEY,
            nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL
        )
    """)

    # --- Rótulos ---
    conn.execute("""
        CREATE TABLE IF NOT EXISTS produtos_rotulos (
            codigo TEXT PRIMARY KEY,
            nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL
        )
    """)

    # --- Químicos ---
    conn.execute("""
        CREATE TABLE IF NOT EXISTS produtos_quimicos (
            codigo TEXT PRIMARY KEY,
            nome TEXT,
            densidade_kg_l REAL,
            unidade_origem TEXT,
            litros REAL,
            kilos REAL,
            local_armazenamento TEXT,
            lote TEXT,
            validade TEXT
        )
    """)

    # --- Movimentações ---
    conn.execute("""
        CREATE TABLE IF NOT EXISTS movimentacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tabela TEXT NOT NULL,
            codigo TEXT NOT NULL,
            tipo TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            data TEXT NOT NULL
        )
    """)

    # --- Logs ---
    conn.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL,
            data TEXT NOT NULL,
            acao TEXT NOT NULL
        )
    """)

    conn.commit()
    return conn


# ============================================================
# FUNÇÕES DE LOG
# ============================================================
def registrar_log(conn, usuario, acao):
    conn.execute(
        "INSERT INTO logs (usuario, data, acao) VALUES (?, ?, ?)",
        (usuario, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), acao)
    )
    conn.commit()


# ============================================================
# USUÁRIOS
# ============================================================
def adicionar_usuario(conn, usuario, senha, nivel):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn.execute("""
            INSERT INTO usuarios (usuario, senha, nivel, created_at, ativo)
            VALUES (?, ?, ?, ?, 1)
        """, (usuario, senha, nivel, now))
        conn.commit()
        return True
    except:
        return False


def get_usuario(conn, usuario):
    cur = conn.cursor()
    cur.execute("SELECT * FROM usuarios WHERE usuario=?", (usuario,))
    return cur.fetchone()


def listar_usuarios(conn):
    cur = conn.cursor()
    cur.execute(
        "SELECT usuario, nivel, created_at, last_login, ativo FROM usuarios ORDER BY usuario"
    )
    return cur.fetchall()


def atualizar_usuario(conn, usuario, **fields):
    sets = []
    values = []

    for key, value in fields.items():
        sets.append(f"{key}=?")
        values.append(value)

    values.append(usuario)

    conn.execute(
        f"UPDATE usuarios SET {', '.join(sets)} WHERE usuario=?",
        values
    )
    conn.commit()


def remover_usuario(conn, usuario):
    conn.execute("DELETE FROM usuarios WHERE usuario=?", (usuario,))
    conn.commit()


def contar_admins(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM usuarios WHERE nivel='ADMIN' AND ativo=1")
    return cur.fetchone()[0]


# ============================================================
# ESTOQUES (comum, epis, rotulos)
# ============================================================
def listar_produtos(conn, tabela, filtro=None):
    cur = conn.cursor()
    if filtro:
        chave = f"%{filtro}%"
        cur.execute(
            f"SELECT codigo, nome, quantidade FROM {tabela} WHERE codigo LIKE ? OR nome LIKE ? ORDER BY nome",
            (chave, chave)
        )
    else:
        cur.execute(f"SELECT codigo, nome, quantidade FROM {tabela} ORDER BY nome")

    return cur.fetchall()


def buscar_produto(conn, tabela, codigo):
    cur = conn.cursor()
    cur.execute(
        f"SELECT codigo, nome, quantidade FROM {tabela} WHERE codigo=?",
        (codigo,)
    )
    return cur.fetchone()


def inserir_produto(conn, tabela, codigo, nome, qtd):
    try:
        conn.execute(
            f"INSERT INTO {tabela} (codigo, nome, quantidade) VALUES (?, ?, ?)",
            (codigo, nome, qtd)
        )
        conn.commit()
        return True
    except:
        return False


def atualizar_produto(conn, tabela, codigo, nome=None, quantidade=None):
    if nome is not None:
        conn.execute(f"UPDATE {tabela} SET nome=? WHERE codigo=?", (nome, codigo))
    if quantidade is not None:
        conn.execute(
            f"UPDATE {tabela} SET quantidade=? WHERE codigo=?", (quantidade, codigo)
        )
    conn.commit()


def remover_produto(conn, tabela, codigo):
    conn.execute(f"DELETE FROM {tabela} WHERE codigo=?", (codigo,))
    conn.commit()


# ============================================================
# QUÍMICOS
# ============================================================
def inserir_quimico(conn, codigo, nome, densidade, unidade, litros, kilos, local, lote, validade):
    try:
        conn.execute("""
            INSERT INTO produtos_quimicos
            (codigo, nome, densidade_kg_l, unidade_origem, litros, kilos, 
             local_armazenamento, lote, validade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (codigo, nome, densidade, unidade, litros, kilos, local, lote, validade))

        conn.commit()
        return True

    except:
        return False


def listar_quimicos(conn, filtro=None):
    cur = conn.cursor()
    base = """
        SELECT codigo, nome, densidade_kg_l, unidade_origem, litros, kilos, 
               local_armazenamento, lote, validade
        FROM produtos_quimicos
    """
    if filtro:
        chave = f"%{filtro}%"
        base += " WHERE codigo LIKE ? OR nome LIKE ? ORDER BY nome"
        cur.execute(base, (chave, chave))
    else:
        base += " ORDER BY nome"
        cur.execute(base)

    return cur.fetchall()


def atualizar_quimico(conn, codigo, **fields):
    sets = []
    values = []

    for k, v in fields.items():
        sets.append(f"{k}=?")
        values.append(v)

    values.append(codigo)

    conn.execute(
        f"UPDATE produtos_quimicos SET {', '.join(sets)} WHERE codigo=?",
        values
    )
    conn.commit()


def remover_quimico(conn, codigo):
    conn.execute("DELETE FROM produtos_quimicos WHERE codigo=?", (codigo,))
    conn.commit()


# ============================================================
# MOVIMENTAÇÕES
# ============================================================
def registrar_movimentacao(conn, tabela, codigo, tipo, quantidade):
    conn.execute("""
        INSERT INTO movimentacoes (tabela, codigo, tipo, quantidade, data)
        VALUES (?, ?, ?, ?, ?)
    """,
        (tabela, codigo, tipo, quantidade, datetime.now().strftime("%Y-%m-%d"))
    )
    conn.commit()


# ============================================================
# VALIDAR PRAZOS DOS QUÍMICOS
# ============================================================
VALIDADE_ALERT_DIAS = 10

def verificar_validade_quimicos(conn):
    """
    Retorna:
      - vencidos = [(nome, validade)]
      - proximos = [(nome, validade, dias_restantes)]
    """
    hoje = date.today()
    vencidos = []
    proximos = []

    cur = conn.cursor()
    cur.execute("""
        SELECT nome, validade
        FROM produtos_quimicos
        WHERE validade IS NOT NULL AND validade != ''
    """)

    for nome, validade in cur.fetchall():
        try:
            data_val = datetime.strptime(validade, "%Y-%m-%d").date()
            dias = (data_val - hoje).days

            if dias < 0:
                vencidos.append((nome, validade))
            elif dias <= VALIDADE_ALERT_DIAS:
                proximos.append((nome, validade, dias))

        except:
            continue

    return vencidos, proximos
