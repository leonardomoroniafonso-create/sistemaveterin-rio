from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3

app = Flask(__name__)
app.secret_key = "vetplus_chave_secreta" # Necessário para exibir mensagens de erro

def conectar_db():
    conexao = sqlite3.connect('vetplus.db')
    cursor = conexao.cursor()
    
    # Garante que a tabela de usuários exista
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL,
            senha TEXT NOT NULL
        )
    ''')
    
    # Garante que a tabela de tutores exista (CORREÇÃO)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tutores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT NOT NULL,
            email TEXT NOT NULL
        )
    ''')

    # Verifica se o admin existe, se não, cria
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO usuarios (usuario, senha) VALUES ('admin', 'senha123')")

    conexao.commit()
    return conexao


@app.route('/')
def login_page():
    return render_template('login.html')


@app.route('/login', methods=['POST'])
def login_post():
    usuario_digitado = request.form.get('usuario_input')
    senha_digitada = request.form.get('senha_input')

    print(f"👉 TENTATIVA DE LOGIN - Usuário: {usuario_digitado} | Senha: {senha_digitada}")

    conexao = conectar_db()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE usuario = ? AND senha = ?",
                   (usuario_digitado, senha_digitada))
    usuario_valido = cursor.fetchone()
    conexao.close()

    if usuario_valido:
        # Salva na "memória" que o usuário logou
        session['usuario'] = usuario_digitado
        # Redireciona para a rota da dashboard
        return redirect(url_for('dashboard'))
    else:
        return "<h1>Erro: Usuário ou senha incorretos!</h1> <a href='/'>Tentar novamente</a>"


# --- ROTA: DASHBOARD ---
@app.route('/dashboard')
def dashboard():
    # Proteção: só acessa se estiver logado
    if 'usuario' not in session:
        return redirect(url_for('login_page'))

    # Conecta ao banco para buscar a lista de pets e seus tutores
    conexao = conectar_db()
    cursor = conexao.cursor()

    # O comando JOIN junta as duas tabelas usando o tutor_id
    cursor.execute('''
        SELECT pets.id, pets.nome, pets.especie, pets.raca, pets.peso, pets.microchip, tutores.nome
        FROM pets
        JOIN tutores ON pets.tutor_id = tutores.id
    ''')
    lista_pets = cursor.fetchall()
    conexao.close()

    # Envia a variável "pets" (contendo a lista_pets) para o HTML usar
    return render_template('dashboard.html', pets=lista_pets)


# --- ROTA: SAIR (LOGOUT) ---
@app.route('/logout')
def logout():
    session.pop('usuario', None)  # Apaga a memória de login
    return redirect(url_for('login_page'))


# --- ROTA: CADASTRAR TUTOR ---
@app.route('/cadastrar_tutor', methods=['GET', 'POST'])
def cadastrar_tutor():
    # Proteção: só acessa se estiver logado
    if 'usuario' not in session:
        return redirect(url_for('login_page'))

    # Se o método for POST, significa que o usuário clicou em "Salvar Tutor"
    if request.method == 'POST':
        nome = request.form.get('nome')
        telefone = request.form.get('telefone')
        email = request.form.get('email')

        # Conecta ao banco e insere os dados
        conexao = conectar_db()
        cursor = conexao.cursor()
        cursor.execute("INSERT INTO tutores (nome, telefone, email) VALUES (?, ?, ?)", 
                       (nome, telefone, email))
        conexao.commit()
        conexao.close()

        # Depois de salvar, redireciona de volta para o dashboard
        return redirect(url_for('dashboard'))

    # Se o método for GET (apenas acessar a página), mostra o formulário HTML
    return render_template('cadastrar_tutor.html')

@app.route('/cadastrar_pet', methods=['GET', 'POST'])
def cadastrar_pet():
    if 'usuario' not in session:
        return redirect(url_for('login_page'))

    conexao = conectar_db()
    cursor = conexao.cursor()

    if request.method == 'POST':
        microchip = request.form.get('microchip')
        nome = request.form.get('nome')
        especie = request.form.get('especie')
        raca = request.form.get('raca')
        peso = request.form.get('peso') 
        tutor_id = request.form.get('tutor_id') 

        # Inserindo com o peso
        cursor.execute("INSERT INTO pets (microchip, nome, especie, raca, peso, tutor_id) VALUES (?, ?, ?, ?, ?, ?)", 
                       (microchip, nome, especie, raca, peso, tutor_id))
        conexao.commit()
        conexao.close()

        return redirect(url_for('dashboard'))

    
    cursor.execute("SELECT id, nome FROM tutores")
    lista_tutores = cursor.fetchall()
    conexao.close()

    return render_template('cadastrar_pet.html', tutores=lista_tutores)


if __name__ == '__main__':
    app.run(debug=True)