#Importando
from flask import Flask, request, jsonify, render_template
import mysql.connector
from mysql.connector import Error
from bson import ObjectId

app = Flask(__name__)
app.config['DEBUG'] = True  


#Conectando no banco
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='biblioteca',
            user='root', 
            password='fiap' 
        )
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Erro de conexão: {e}")
        return None

#Flask
@app.route('/')
def index():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM livros WHERE disponivel = TRUE")
        livros = cursor.fetchall()
        conn.close()
        return render_template('index.html', livros=livros)
    except Error as e:
        return f"Erro ao carregar livros: {e}", 500


#Questão 2  

@app.route('/api/livros', methods=['GET'])
def get_livros():
    categoria = request.args.get('categoria') 
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        if categoria:
            cursor.execute("SELECT * FROM livros WHERE categoria = %s", (categoria,))
        else:
            cursor.execute("SELECT * FROM livros")
        livros = cursor.fetchall()
        conn.close()
        return jsonify(livros), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/livros', methods=['POST'])
def add_livro():
    data = request.get_json()
    titulo = data.get('titulo')
    autor_nome = data.get('autor_nome')
    autor_email = data.get('autor_email')
    isbn = data.get('isbn')
    categoria = data.get("categoria")
    preco = data.get("preco")
    data_publicacao = data.get("data_publicacao")
    
    # Validação simples
    if not all([titulo, autor_nome, autor_email, isbn,categoria,preco,data_publicacao]):
        return jsonify({"error": "Campos obrigatórios não preenchidos"}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM livros WHERE isbn = %s", (isbn,))
        existing_livro = cursor.fetchone()
        
        if existing_livro:
            return jsonify({"error": "ISBN duplicado"}), 400
        
        cursor.execute(
            "INSERT INTO livros (titulo, autor_nome, autor_email, isbn, categoria, preco,data_pubicacao) VALUES (%s, %s, %s, %s, %s, %s)",
            (titulo, autor_nome, autor_email, isbn, categoria, preco)
        )
        conn.commit()
        conn.close()
        return jsonify({"message": "Livro criado com sucesso"}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 500

#Questão 3 

@app.route('/api/livros/<int:id>', methods=['GET'])
def get_livro(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM livros WHERE id = %s", (id,))
        livro = cursor.fetchone()
        conn.close()
        
        if livro:
            return jsonify(livro), 200
        else:
            return jsonify({"error": "Livro não encontrado"}), 404
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/livros/<int:id>', methods=['DELETE'])
def delete_livro(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM emprestimos WHERE livro_id = %s AND devolvido = FALSE", (id,))
        active_emprestimos = cursor.fetchall()
        
        if active_emprestimos:
            conn.close()
            return jsonify({"error": "Livro não pode ser excluído, pois está emprestado"}), 400
        
        cursor.execute("DELETE FROM livros WHERE id = %s", (id,))
        conn.commit()
        conn.close()
        return jsonify({"message": "Livro excluído com sucesso"}), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500


#Rodar no flask 
if __name__ == "__main__":
    app.run(debug=True,port=8000)