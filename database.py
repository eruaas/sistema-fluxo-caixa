import sqlite3

def configurar_banco():
    conexao = sqlite3.connect('livro_caixa.db')
    cursor = conexao.cursor()

    # 1. TABELA DE USUÁRIOS
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            username TEXT UNIQUE,  
            cpf TEXT UNIQUE,         
            senha TEXT,              
            tipo TEXT,               
            primeiro_acesso INTEGER DEFAULT 1
        )
    ''')

    # 2. TABELA DE TRANSAÇÕES

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT,
            descricao TEXT,
            tipo TEXT,            
            valor REAL,
            responsavel TEXT             
        )
    ''')

    conexao.commit()
    conexao.close()

# --- Funções usadas pelo auth.py ---

def buscar_usuario_no_bd(login, senha):
    conexao = sqlite3.connect('livro_caixa.db')
    conexao.row_factory = sqlite3.Row 
    cursor = conexao.cursor()
    cursor.execute('SELECT * FROM usuarios WHERE username = ? AND senha = ?', (login, senha))
    usuario = cursor.fetchone()
    conexao.close()
    return usuario

def buscar_usuario_por_nome(username_procurado):
    conexao = sqlite3.connect('livro_caixa.db')
    conexao.row_factory = sqlite3.Row 
    cursor = conexao.cursor()

    sql = "SELECT * FROM usuarios WHERE username = ?"
    cursor.execute(sql, (username_procurado,))
    
    linha = cursor.fetchone()
    conexao.close()

    if linha:
        return dict(linha)
    return None 

def alterar_senha_no_bd(usuario_id, nova_senha):
    conexao = sqlite3.connect('livro_caixa.db')
    cursor = conexao.cursor()
    cursor.execute('''
        UPDATE usuarios 
        SET senha = ?, primeiro_acesso = 0 
        WHERE id = ?
    ''', (nova_senha, usuario_id))
    conexao.commit()
    conexao.close()

# --- Funções de Cadastro e Busca de Usuários ---

def inserir_usuario_bd(nome, usuario, cpf, tipo):
    conexao = sqlite3.connect('livro_caixa.db')
    cursor = conexao.cursor()
    try:
        cursor.execute('''
            INSERT INTO usuarios (nome, username, cpf, senha, tipo, primeiro_acesso) 
            VALUES (?, ?, ?, ?, ?, 1)
        ''', (nome, usuario, cpf, cpf, tipo)) 
        conexao.commit()
        return True
    except sqlite3.IntegrityError:
        return False 
    finally:
        conexao.close()

def pesquisar_usuarios_bd(termo):
    conexao = sqlite3.connect('livro_caixa.db')
    conexao.row_factory = sqlite3.Row 
    cursor = conexao.cursor()
    
    query = "SELECT * FROM usuarios WHERE id = ? OR username LIKE ? OR nome LIKE ?"
    cursor.execute(query, (termo, f'%{termo}%', f'%{termo}%'))
    
    resultados = cursor.fetchall()
    conexao.close()
    return resultados

# --- Funções de Transação ---

def adicionar_transacao(data, descricao, tipo, valor, responsavel):
    conexao = sqlite3.connect('livro_caixa.db')
    cursor = conexao.cursor()
    cursor.execute('''
        INSERT INTO transacoes (data, descricao, tipo, valor, responsavel)
        VALUES (?, ?, ?, ?, ?)
    ''', (data, descricao, tipo, valor, responsavel))
    conexao.commit()
    conexao.close()

def buscar(): 
    conexao = sqlite3.connect('livro_caixa.db')
    cursor = conexao.cursor()
    cursor.execute('SELECT * FROM transacoes')
    resultados = cursor.fetchall()
    conexao.close()
    return resultados

def deletar_transacao(transacao_id):
    conexao = sqlite3.connect('livro_caixa.db')
    cursor = conexao.cursor()
    cursor.execute('DELETE FROM transacoes WHERE id = ?', (transacao_id,))
    conexao.commit()
    conexao.close()

# --- Bloco de Inicialização ---
if __name__ == "__main__":
    configurar_banco()
    
    # Cria o ADMIN padrão se não existir
    foi_criado = inserir_usuario_bd('Administrador', 'admin', '12345678900', 'ADM')
    
    if foi_criado:
        print("Banco recriado! Tabela 'transacoes' corrigida com coluna 'responsavel'.")
    else:
        print("Banco configurado.")