from werkzeug.security import generate_password_hash, check_password_hash
from flask import session
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)
app.secret_key = "segredo123"

def conectar():
    return sqlite3.connect("database.db")

@app.route("/")
def home():
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
        conn.close()

        return "Usuário cadastrado com sucesso!"

    return render_template("register.html")



@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM usuarios WHERE username=?",
            (username,)
        )
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session["usuario"] = username
            return redirect("/dashboard")
        else:
            return "Usuário ou senha inválidos"

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "usuario" not in session:
        return redirect("/login")

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tarefas WHERE usuario=?", (session["usuario"],))
    tarefas = cursor.fetchall()
    conn.close()

    return render_template("dashboard.html", usuario=session["usuario"], tarefas=tarefas)

@app.route("/add", methods=["POST"])
def add():
    if "usuario" not in session:
        return redirect("/login")

    titulo = request.form["titulo"]
    descricao = request.form["descricao"]

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tarefas (titulo, descricao, usuario) VALUES (?, ?, ?)",
        (titulo, descricao, session["usuario"])
    )
    conn.commit()
    conn.close()

    return redirect("/dashboard")

@app.route("/delete/<int:id>")
def delete(id):
    if "usuario" not in session:
        return redirect("/login")

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tarefas WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/dashboard")

@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect("/login")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if "usuario" not in session:
        return redirect("/login")

    conn = conectar()
    cursor = conn.cursor()

    if request.method == "POST":
        titulo = request.form["titulo"]
        descricao = request.form["descricao"]

        cursor.execute(
            "UPDATE tarefas SET titulo=?, descricao=? WHERE id=?",
            (titulo, descricao, id)
        )
        conn.commit()
        conn.close()
        return redirect("/dashboard")

    cursor.execute("SELECT * FROM tarefas WHERE id=?", (id,))
    tarefa = cursor.fetchone()
    conn.close()

    return render_template("edit.html", tarefa=tarefa)

if __name__ == "__main__":
    app.run(debug=True)