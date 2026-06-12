import sqlite3

def inicializar_banco():
    conexao = sqlite3.connect('vetplus.db')
    cursor = conexao.cursor()

    # 1. Tabela de Usuários (Seu código original)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL,
            senha TEXT NOT NULL
        )
    ''')

    # 2. Tabela de Tutores (Donos dos animais)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tutores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            email TEXT   
        )
    ''')

    # 3. Tabela de Pets (Animais)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            especie TEXT,
            raca TEXT,
            peso REAL,
            microchip TEXT,    
            tutor_id INTEGER,
            FOREIGN KEY (tutor_id) REFERENCES tutores (id)
        )
    ''')

    # Inserir usuário padrão apenas se a tabela estiver vazia
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO usuarios (usuario, senha) VALUES ('admin', 'senha123')")
        print("Usuário padrão 'admin' criado.")

    conexao.commit()
    conexao.close()
    print("Estrutura do Vetplus atualizada com sucesso!")

if __name__ == "__main__":
    inicializar_banco()