from datetime import datetime, date
from .database import registrar_log


# ===============================
#   Conversões de Densidade
# ================================
def converter_para_kg_por_l(densidade, unidade):
    if densidade is None:
        return 0.0

    if unidade == "kg/L":
        return densidade

    if unidade == "g/cm³":
        return densidade  # equivalente a kg/L

    if unidade == "kg/m³":
        return densidade * 0.001

    return densidade


# ===============================
#   CRUD - Inserir Químico
# ================================
def inserir_quimico(conn, codigo, nome, densidade_kg_l, unidade_origem,
                    litros, kilos, local, lote, validade, usuario=None):

    try:
        conn.execute("""
            INSERT INTO produtos_quimicos (
                codigo, nome, densidade_kg_l, unidade_origem,
                litros, kilos, local_armazenamento, lote, validade
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (codigo, nome, densidade_kg_l, unidade_origem,
              litros, kilos, local, lote, validade))

        conn.commit()

        if usuario:
            registrar_log(conn, usuario, f"CAD_QUIMICO:{codigo}")

        return True

    except:
        return False


# ===============================
#   Listar Químicos
# ================================
def listar_quimicos(conn, filtro=None):
    cur = conn.cursor()

    base = """
        SELECT codigo, nome, densidade_kg_l, unidade_origem,
               litros, kilos, local_armazenamento, lote, validade
        FROM produtos_quimicos
    """

    if filtro:
        filtro = f"%{filtro}%"
        base += " WHERE codigo LIKE ? OR nome LIKE ? ORDER BY nome"
        cur.execute(base, (filtro, filtro))
    else:
        base += " ORDER BY nome"
        cur.execute(base)

    return cur.fetchall()


# ===============================
#   Buscar químico específico
# ================================
def buscar_quimico(conn, codigo):
    cur = conn.cursor()
    cur.execute("""
        SELECT codigo, nome, densidade_kg_l, unidade_origem,
               litros, kilos, local_armazenamento, lote, validade
        FROM produtos_quimicos WHERE codigo=?
    """, (codigo,))
    return cur.fetchone()


# ===============================
#   Atualizar químico
# ================================
def atualizar_quimico(conn, codigo, nome=None, densidade=None, unidade=None,
                      litros=None, kilos=None, local=None, lote=None,
                      validade=None, usuario=None):

    campos = []
    valores = []

    if nome is not None:
        campos.append("nome=?")
        valores.append(nome)

    if densidade is not None:
        campos.append("densidade_kg_l=?")
        valores.append(densidade)

    if unidade is not None:
        campos.append("unidade_origem=?")
        valores.append(unidade)

    if litros is not None:
        campos.append("litros=?")
        valores.append(litros)

    if kilos is not None:
        campos.append("kilos=?")
        valores.append(kilos)

    if local is not None:
        campos.append("local_armazenamento=?")
        valores.append(local)

    if lote is not None:
        campos.append("lote=?")
        valores.append(lote)

    if validade is not None:
        campos.append("validade=?")
        valores.append(validade)

    valores.append(codigo)

    conn.execute(
        f"UPDATE produtos_quimicos SET {', '.join(campos)} WHERE codigo=?",
        valores
    )
    conn.commit()

    if usuario:
        registrar_log(conn, usuario, f"EDIT_QUIMICO:{codigo}")


# ===============================
#   Remover químico
# ================================
def remover_quimico(conn, codigo, usuario=None):
    conn.execute("DELETE FROM produtos_quimicos WHERE codigo=?", (codigo,))
    conn.commit()

    if usuario:
        registrar_log(conn, usuario, f"REM_QUIMICO:{codigo}")


# ===============================
#   Verificação de validade
# ================================
VALIDADE_ALERT_DIAS = 10  # dias para alerta


def verificar_validade_quimicos(conn):
    hoje = date.today()
    vencidos = []
    proximos = []

    cur = conn.cursor()
    cur.execute("""
        SELECT codigo, nome, validade
        FROM produtos_quimicos
        WHERE validade IS NOT NULL AND validade != ''
    """)

    for codigo, nome, validade in cur.fetchall():
        try:
            data_validade = datetime.strptime(validade, "%Y-%m-%d").date()
            dias = (data_validade - hoje).days

            if dias < 0:
                vencidos.append((codigo, nome, validade))

            elif dias <= VALIDADE_ALERT_DIAS:
                proximos.append((codigo, nome, validade, dias))

        except:
            continue

    return vencidos, proximos
