from datetime import datetime
from .database import adicionar_usuario, get_usuario, atualizar_usuario, listar_usuarios, remover_usuario, contar_admins, registrar_log


# -----------------------------
# LOGIN
# -----------------------------
def validar_login(conn, usuario, senha):
    dados = get_usuario(conn, usuario)

    if not dados:
        return False, "Usuário não encontrado"

    usuario_db, senha_db, nivel, created, last_login, ativo = dados

    if ativo == 0:
        return False, "Usuário bloqueado"

    if senha != senha_db:
        return False, "Senha incorreta"

    # registra último login
    atualizar_usuario(conn, usuario, last_login=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    registrar_log(conn, usuario, "LOGIN")

    return True, nivel


# -----------------------------
# CRUD de usuários
# -----------------------------
def criar_usuario(conn, usuario, senha, nivel):
    ok = adicionar_usuario(conn, usuario, senha, nivel)
    if ok:
        registrar_log(conn, "ADMIN", f"ADD_USR:{usuario}")
    return ok


def editar_usuario(conn, usuario, nivel=None, ativo=None, senha=None):
    campos = {}

    if nivel is not None:
        campos["nivel"] = nivel

    if ativo is not None:
        campos["ativo"] = ativo

    if senha is not None:
        campos["senha"] = senha

    atualizar_usuario(conn, usuario, **campos)
    registrar_log(conn, "ADMIN", f"EDIT_USR:{usuario}")


def excluir_usuario(conn, usuario):
    # impedir remover último admin
    if get_usuario(conn, usuario)[2] == "ADMIN":
        if contar_admins(conn) <= 1:
            return False, "Você não pode remover o único ADMIN ativo."

    remover_usuario(conn, usuario)
    registrar_log(conn, "ADMIN", f"DEL_USR:{usuario}")
    return True, "Usuário removido."


def resetar_senha(conn, usuario, nova_senha):
    atualizar_usuario(conn, usuario, senha=nova_senha)
    registrar_log(conn, "ADMIN", f"RSTPWD:{usuario}")
    return True


# -----------------------------
# Listagem
# -----------------------------
def todos_usuarios(conn):
    return listar_usuarios(conn)
