import sqlite3
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from auth import processar_login, processar_troca_senha
from database import inserir_usuario_bd, pesquisar_usuarios_bd


bp = Blueprint('main', __name__)

# --- ROTA INICIAL ---
@bp.route('/')
def index():
    if 'usuario_nome' in session:
        return redirect(url_for('main.lancamentos')) 
    return render_template('index.html')

# --- CADASTRO DE USUÁRIOS ---
@bp.route('/cadastrar_usuario', methods=['POST'])
def cadastrar_usuario():
    if session.get('usuario_tipo') != 'ADM':
        flash("Acesso negado!")
        return redirect(url_for('main.listar_usuarios'))

    nome = request.form.get('nome') 
    usuario = request.form.get('usuario')
    cpf = request.form.get('cpf')
    tipo = request.form.get('tipo')

    sucesso = inserir_usuario_bd(nome, usuario, cpf, tipo)

    if sucesso:
        flash("Usuário cadastrado com sucesso!") 
    else:
        flash("Erro: Usuário ou CPF já cadastrado.")
    
    return redirect(url_for('main.listar_usuarios'))

# --- LISTAGEM DE USUÁRIOS ---
@bp.route('/usuarios')
def listar_usuarios():
    if 'usuario_nome' not in session:
        return redirect(url_for('main.index'))

    conexao = sqlite3.connect('livro_caixa.db')
    conexao.row_factory = sqlite3.Row
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM usuarios")
    usuarios = cursor.fetchall()
    conexao.close()
    
    return render_template('usuarios.html', lista_usuarios=usuarios)

@bp.route('/usuarios/buscar')
def buscar_usuarios():
    termo = request.args.get('busca_termo')
    
    if not termo:
        return redirect(url_for('main.listar_usuarios'))
        
    resultados = pesquisar_usuarios_bd(termo)
    return render_template('usuarios.html', lista_usuarios=resultados)

@bp.route('/usuarios/excluir/<int:id>')
def excluir_usuario(id):
    if session.get('usuario_tipo') != 'ADM':
        flash("Acesso negado!")
        return redirect(url_for('main.listar_usuarios'))

    if id == session.get('usuario_id'):
        flash("Você não pode excluir a si mesmo!")
        return redirect(url_for('main.listar_usuarios'))

    conexao = sqlite3.connect('livro_caixa.db')
    cursor = conexao.cursor()
    try:
        cursor.execute("DELETE FROM usuarios WHERE id = ?", (id,))
        conexao.commit()
        flash("Usuário excluído com sucesso.")
    except Exception as e:
        flash(f"Erro ao excluir: {e}")
    finally:
        conexao.close()

    return redirect(url_for('main.listar_usuarios'))

# --- FLUXO DE CAIXA (LANÇAMENTOS) ---
@bp.route('/lancamentos')
def lancamentos():
    if 'usuario_nome' not in session:
        return redirect(url_for('main.index'))
    
    periodo_selecionado = request.args.get('periodo')
    if not periodo_selecionado:
        periodo_selecionado = datetime.now().strftime('%Y-%m')

    conexao = sqlite3.connect('livro_caixa.db')
    conexao.row_factory = sqlite3.Row
    cursor = conexao.cursor()
    
    cursor.execute("SELECT * FROM transacoes ORDER BY data ASC, id ASC")
    todas_transacoes = cursor.fetchall()
    conexao.close()
    
    lista_final = []
    saldo = 0           
    saldo_anterior = 0  
    
    for linha in todas_transacoes:
        transacao = dict(linha)
        mes_transacao = transacao['data'][0:7] 
        valor_ajustado = transacao['valor'] if transacao['tipo'] == 'C' else -transacao['valor']
        
        if mes_transacao < periodo_selecionado:
            saldo_anterior += valor_ajustado
            saldo += valor_ajustado 
        elif mes_transacao == periodo_selecionado:
            saldo += valor_ajustado
            try:
                dt = datetime.strptime(transacao['data'], '%Y-%m-%d %H:%M:%S')
                transacao['data_formatada'] = dt.strftime('%d/%m/%Y %H:%M')
            except:
                transacao['data_formatada'] = transacao['data']
            transacao['saldo_acumulado'] = saldo
            lista_final.append(transacao)

    return render_template('lancamentos.html', 
                           lancamentos=lista_final, 
                           saldo_anterior=saldo_anterior,
                           periodo_atual=periodo_selecionado)

@bp.route('/lancar', methods=['POST'])
def salvar_lancamento():
    if 'usuario_nome' not in session:
        return redirect(url_for('main.index'))

    descricao = request.form.get('descricao')
    valor = float(request.form.get('valor'))
    tipo = request.form.get('tipo')
    responsavel = session['usuario_nome'] 
    data_agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conexao = sqlite3.connect('livro_caixa.db')
    cursor = conexao.cursor()
    cursor.execute('''
        INSERT INTO transacoes (descricao, valor, tipo, data, responsavel)
        VALUES (?, ?, ?, ?, ?)
    ''', (descricao, valor, tipo, data_agora, responsavel))
    conexao.commit()
    conexao.close()
    
    flash("Lançamento realizado!")
    return redirect(url_for('main.lancamentos'))

@bp.route('/lancamentos/excluir/<int:id>')
def excluir_lancamento(id):
    if 'usuario_nome' not in session:
        return redirect(url_for('main.index'))
    
    if session.get('usuario_tipo') != 'ADM':
        flash("Apenas administradores podem excluir lançamentos.")
        return redirect(url_for('main.lancamentos'))

    conexao = sqlite3.connect('livro_caixa.db')
    cursor = conexao.cursor()
    try:
        cursor.execute("DELETE FROM transacoes WHERE id = ?", (id,))
        conexao.commit()
        flash("Lançamento excluído.")
    except Exception as e:
        flash(f"Erro ao excluir: {e}")
    finally:
        conexao.close()

    return redirect(url_for('main.lancamentos'))

# --- LOGIN E SENHA ---
@bp.route('/login', methods=['POST'])
def login():
    usuario_html = request.form.get('usuario')
    senha_html = request.form.get('senha')
    
    resultado = processar_login(usuario_html, senha_html)

    if resultado["status"] == "autenticado":
        session['usuario_id'] = resultado['usuario']['id']
        session['usuario_nome'] = resultado['usuario']['nome']
        session['usuario_login'] = resultado['usuario']['username']
        session['usuario_tipo'] = resultado['usuario']['tipo']
        
        return redirect(url_for('main.listar_usuarios'))
        
    elif resultado["status"] == "primeiro_acesso":
        flash(resultado['mensagem'])
        return render_template('troca_senha.html', username=usuario_html)
        
    else:
        flash(resultado['mensagem'])
        return redirect(url_for('main.index'))

@bp.route('/executar_troca', methods=['POST'])
def executar_troca():
    usuario = request.form.get('usuario') 
    senha_nova = request.form.get('nova_senha')
    confirma = request.form.get('confirmar_senha')

    if senha_nova != confirma:
        flash("As senhas não coincidem!")
        return render_template('troca_senha.html', username=usuario)
    
    resultado = processar_troca_senha(usuario, senha_nova)
    
    if resultado['status'] == 'ok':
        flash("Senha alterada com sucesso! Faça login.")
        return redirect(url_for('main.index'))
    else:
        flash(resultado['mensagem'])
        return render_template('troca_senha.html', username=usuario)

@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main.index'))