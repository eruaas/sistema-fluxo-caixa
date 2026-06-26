from database import buscar_usuario_no_bd, alterar_senha_no_bd, buscar_usuario_por_nome

def processar_login(login, senha):
    usuario = autenticar(login, senha)
    
    if usuario is None:
        return {
            "status": "erro",
            "mensagem": "Credenciais inválidas."
        }
    
    if primeiro_acesso(usuario):
        return {
            "status": "primeiro_acesso",
            "mensagem": "É necessário alterar a senha no primeiro acesso.",
            "usuario": usuario
        }
        
    return {
        "status": "autenticado",
        "usuario": usuario
    }

def processar_troca_senha(username_texto, nova_senha):
    usuario = buscar_usuario_por_nome(username_texto) 

    if not usuario:
        return {"status": "erro", "mensagem": "Usuário não encontrado."}

    # Verifica se é realmente o primeiro acesso
    if not usuario["primeiro_acesso"]:
        return {
            "status": "erro",
            "mensagem": "Troca de senha não permitida por este método."
        }

    if not senha_valida(usuario, nova_senha):
        return {
            "status": "erro",
            "mensagem": "A nova senha não pode ser igual à anterior."
        }

    # Faz a alteração final
    alterar_senha(usuario, nova_senha)

    return {
        "status": "ok",
        "mensagem": "Senha alterada com sucesso."
    }

def autenticar(login, senha):
    usuario_bd = buscar_usuario_no_bd(login, senha)
    
    if usuario_bd:
       
        return {
            "id": usuario_bd["id"],
            "nome": usuario_bd["nome"], # <--- ESSENCIAL PARA O LOGIN FUNCIONAR
            "username": usuario_bd["username"],
            "tipo": usuario_bd["tipo"],
            "primeiro_acesso": bool(usuario_bd["primeiro_acesso"])
        }
    return None

def primeiro_acesso(usuario):
    return usuario["primeiro_acesso"]

def alterar_senha(usuario, nova_senha):
    alterar_senha_no_bd(usuario["id"], nova_senha)
    usuario["senha"] = nova_senha
    usuario["primeiro_acesso"] = False

def senha_valida(usuario, nova_senha):
    return nova_senha != usuario["senha"]