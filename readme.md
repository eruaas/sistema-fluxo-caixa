# 💰 Sistema de Fluxo de Caixa

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-2.x-lightgrey?style=for-the-badge&logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Database-blue?style=for-the-badge&logo=sqlite)

Um sistema web completo para gerenciamento financeiro e controle de usuários, desenvolvido com Python e Flask. O projeto utiliza o padrão MVC (Model-View-Controller) e Blueprints para uma arquitetura limpa e escalável.

## 🚀 Funcionalidades

### 🔐 Autenticação e Segurança
* Sistema de Login e Logout.
* Controle de Sessão (Cookies).
* **Lógica de Primeiro Acesso:** Usuários novos são obrigados a trocar a senha inicial.
* Proteção de rotas (apenas usuários logados acessam o sistema).
* Hierarquia de Usuários: **ADM** (Acesso total) e **USU** (Acesso restrito).

### 💸 Gestão Financeira (Livro Caixa)
* Lançamento de Entradas (Crédito) e Saídas (Débito).
* Cálculo automático de saldo acumulado.
* Visualização histórica (Linha do tempo).
* Identificação do responsável pelo lançamento.

### 👥 Gestão de Usuários (Apenas ADM)
* Cadastro de novos usuários.
* Listagem e Busca de usuários.
* Exclusão de usuários.

---

## 🛠️ Tecnologias Utilizadas

* **Back-end:** Python 3, Flask (Blueprints).
* **Banco de Dados:** SQLite3.
* **Front-end:** HTML5, CSS3.
* **Ambiente:** Dotenv (.env) para variáveis de ambiente.

---

## ⚙️ Como rodar o projeto localmente

Siga os passos abaixo para executar o sistema na sua máquina:

### 1. Clone o repositório
```bash
git clone [https://github.com/SEU_USUARIO/sistema-fluxo-caixa.git](https://github.com/SEU_USUARIO/sistema-fluxo-caixa.git)
cd sistema-fluxo-caixa

```

### 2. Crie e ative um ambiente virtual (Opcional, mas recomendado)

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate

```

### 3. Instale as dependências

```bash
pip install -r requirements.txt

```

### 4. Configure o Banco de Dados

O sistema utiliza SQLite. Execute o script abaixo para criar o banco e o usuário administrador padrão:

```bash
python database.py

```

*Isso criará o arquivo `livro_caixa.db` na raiz do projeto.*

### 5. Configure as Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto e adicione uma chave secreta para o Flask:

```env
FLASK_SECRET_KEY=sua_chave_secreta_aqui

```

### 6. Execute a aplicação

```bash
python app.py

```

Acesse no seu navegador: `http://127.0.0.1:5000`

---

## 🔑 Acesso Padrão (Admin)

Após rodar o script de banco de dados, utilize as seguintes credenciais para o primeiro acesso:

* **Login:** `admin`
* **Senha:** `12345678900`

---

## 📂 Estrutura do Projeto

```
sistema-fluxo-caixa/
│
├── app.py              # Ponto de entrada (Inicialização e Configuração)
├── routes.py           # Gerenciamento de Rotas (Blueprints)
├── auth.py             # Lógica de Autenticação
├── database.py         # Conexão e Queries SQL
├── requirements.txt    # Dependências do projeto
├── static/             # Arquivos CSS e imagens
└── templates/          # Arquivos HTML (Jinja2)

```

**Desenvolvido por Ernesto Ruas** 🚀

