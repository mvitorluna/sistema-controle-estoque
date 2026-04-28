from datetime import date
from .database import registrar_log


# -----------------------------
# Inserir produto
# -----------------------------
def inserir_produto(conn, tabela, codigo, nome, quantidade):
    try:
        conn.execute(
            f"INSERT INTO {tabela} (codigo, nome, quantidade) VALUES (?, ?, ?)",
            (codigo, nome, quantidade)
        )
        conn.commit()
        return True
    except:
        return False


# -----------------------------
# Listar produtos
# -----------------------------
def listar_produtos(conn, tabela, filtro=None):
    cur = conn.cursor()

    if filtro:
        filtro = f"%{filtro}%"
        cur.execute(
            f"SELECT codigo, nome, quantidade FROM {tabela} "
            "WHERE codigo LIKE ? OR nome LIKE ? ORDER BY nome",
            (filtro, filtro)
        )
    else:
        cur.execute(
            f"SELECT codigo, nome, quantidade FROM {tabela} ORDER BY nome"
        )

    return cur.fetchall()


# -----------------------------
# Buscar produto específico
# -----------------------------
def buscar_produto(conn, tabela, codigo):
    cur = conn.cursor()
    cur.execute(
        f"SELECT codigo, nome, quantidade FROM {tabela} WHERE codigo=?",
        (codigo,)
    )
    return cur.fetchone()


# -----------------------------
# Atualizar produto
# -----------------------------
def atualizar_produto(conn, tabela, codigo, nome=None, quantidade=None):
    campos = []
    valores = []

    if nome is not None:
        campos.append("nome=?")
        valores.append(nome)

    if quantidade is not None:
        campos.append("quantidade=?")
        valores.append(quantidade)

    valores.append(codigo)

    conn.execute(
        f"UPDATE {tabela} SET {', '.join(campos)} WHERE codigo=?",
        valores
    )
    conn.commit()


# -----------------------------
# Remover produto
# -----------------------------
def remover_produto(conn, tabela, codigo):
    conn.execute(f"DELETE FROM {tabela} WHERE codigo=?", (codigo,))
    conn.commit()


# -----------------------------
# Movimentações (entrada / baixa)
# -----------------------------
def registrar_movimentacao(conn, tabela, codigo, tipo, quantidade, usuario=None):
    data_str = date.today().isoformat()

    conn.execute(
        "INSERT INTO movimentacoes (tabela, codigo, tipo, quantidade, data) "
        "VALUES (?, ?, ?, ?, ?)",
        (tabela, codigo, tipo, quantidade, data_str)
    )
    conn.commit()

    if usuario:
        registrar_log(
            conn,
            usuario,
            f"MOV_{tipo.upper()}:{tabela}:{codigo}:{quantidade}"
        )


def dar_baixa(conn, tabela, codigo, quantidade, usuario=None):
    prod = buscar_produto(conn, tabela, codigo)

    if not prod:
        return False, "Produto não encontrado."

    cod, nome, qtd_atual = prod

    if quantidade <= 0 or quantidade > qtd_atual:
        return False, "Quantidade inválida."

    nova_qtd = qtd_atual - quantidade

    atualizar_produto(conn, tabela, codigo, quantidade=nova_qtd)

    registrar_movimentacao(conn, tabela, codigo, "saida", quantidade, usuario)

    return True, f"Nova quantidade: {nova_qtd}"


def adicionar_entrada(conn, tabela, codigo, quantidade, usuario=None):
    prod = buscar_produto(conn, tabela, codigo)

    if not prod:
        return False, "Produto não encontrado."

    cod, nome, qtd_atual = prod

    if quantidade <= 0:
        return False, "Quantidade inválida."

    nova_qtd = qtd_atual + quantidade

    atualizar_produto(conn, tabela, codigo, quantidade=nova_qtd)

    registrar_movimentacao(conn, tabela, codigo, "entrada", quantidade, usuario)

    return True, f"Nova quantidade: {nova_qtd}"
