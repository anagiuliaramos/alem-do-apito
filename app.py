from flask import Flask, render_template, request, redirect, session
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.secret_key = "123456"


# =========================
# BANCO
# =========================
def criar_banco():
    conexao = sqlite3.connect("database.db")
    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS funcionarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        cpf TEXT UNIQUE,
        ativo INTEGER DEFAULT 1
    )
    """)

    cursor.execute('''
CREATE TABLE IF NOT EXISTS registros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cpf TEXT,
    tipo TEXT,
    horario TEXT,
    local TEXT,
    cliente TEXT,
    pagamento REAL DEFAULT 120,
    pago INTEGER DEFAULT 0
)
''')
    try:
        cursor.execute(
        "ALTER TABLE registros ADD COLUMN descanso TEXT"
    )
    except:
        pass
    
    try:
        cursor.execute(
        "ALTER TABLE registros ADD COLUMN epi TEXT"
    )
    except:
        pass

    try:
        cursor.execute(
            "ALTER TABLE registros ADD COLUMN pagamento REAL DEFAULT 120"
        )
    except:
        pass

    try:
        cursor.execute(
            "ALTER TABLE registros ADD COLUMN pago INTEGER DEFAULT 0"
        )
    except:
        pass

    try:
        cursor.execute(
        "ALTER TABLE funcionarios ADD COLUMN telefone TEXT"
    )
    except:
        pass
    
    try:
        cursor.execute(
        "ALTER TABLE funcionarios ADD COLUMN email TEXT"
    )
    except:
        pass

    try:
        cursor.execute(
        "ALTER TABLE funcionarios ADD COLUMN endereco TEXT"
    )
    except:
        pass

    try:
        cursor.execute(
        "ALTER TABLE funcionarios ADD COLUMN cargo TEXT"
    )
    except:
        pass

    try:
        cursor.execute(
        "ALTER TABLE funcionarios ADD COLUMN observacoes TEXT"
    )
    except:
        pass

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT,
        senha TEXT
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS epi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cpf TEXT,
    nome TEXT,

    blusa_tam TEXT,
    blusa_qtd INTEGER,

    calca_tam TEXT,
    calca_qtd INTEGER,

    bota_tam TEXT,
    bota_qtd INTEGER,

    casaco_tam TEXT,
    casaco_qtd INTEGER,

    apito_qtd INTEGER,
    capa_chuva_qtd INTEGER,
    bone_qtd INTEGER,
    colete_qtd INTEGER,
    lanterna_qtd INTEGER,
    protetor_qtd INTEGER,

    assinatura TEXT,
    data_entrega TEXT
)
""")

    cursor.execute("SELECT * FROM admin WHERE id=1")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO admin (usuario, senha) VALUES (?, ?)",
                       ("admin", "123"))

    conexao.commit()
    conexao.close()


criar_banco()


# =========================
# HOME
# =========================
@app.route("/")
def home():
    return render_template("index.html")


# =========================
# CADASTRO
# =========================
@app.route("/cadastro")
def cadastro():
    if not session.get("admin"):
        return redirect("/login")
    return render_template("cadastro.html")


@app.route("/salvar_funcionario", methods=["POST"])
def salvar_funcionario():
    if not session.get("admin"):
        return redirect("/login")

    nome = request.form["nome"]
    cpf = request.form["cpf"].replace(".", "").replace("-", "")
    telefone = request.form["telefone"]
    email = request.form["email"]
    endereco = request.form["endereco"]
    cargo = request.form["cargo"]
    observacoes = request.form["observacoes"]

    conexao = sqlite3.connect("database.db")
    cursor = conexao.cursor()

    cursor.execute("SELECT id FROM funcionarios WHERE cpf=?", (cpf,))
    if cursor.fetchone():
        conexao.close()
        return "CPF já cadastrado"

    cursor.execute("""
        INSERT INTO funcionarios
        (nome, cpf, telefone, email, endereco, cargo, observacoes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (nome, cpf, telefone, email, endereco, cargo, observacoes))

    conexao.commit()
    conexao.close()

    return redirect("/admin")

# =========================
# REGISTRO DE PONTO
# =========================
@app.route('/registrar', methods=['POST'])
def registrar():

    cpf = request.form['cpf'].replace(".", "").replace("-", "")
    tipo = request.form['tipo']
    local = request.form['local']
    cliente = request.form['cliente']
    descanso = request.form['descanso']

    horario = datetime.now().strftime('%d/%m/%Y %H:%M:%S')

    conexao = sqlite3.connect('database.db')
    cursor = conexao.cursor()

    # verifica funcionário
    cursor.execute("""
    SELECT * FROM funcionarios
    WHERE cpf = ? AND ativo = 1
    """, (cpf,))

    funcionario = cursor.fetchone()

    if funcionario:

        # pega último pagamento
        cursor.execute("""
        SELECT horario FROM registros
        WHERE cpf = ?
        AND pagamento > 0
        ORDER BY id DESC
        LIMIT 1
        """, (cpf,))

        ultimo_registro = cursor.fetchone()

        novo_pagamento = False

        if ultimo_registro:

            horario_antigo = datetime.strptime(
                ultimo_registro[0],
                '%d/%m/%Y %H:%M:%S'
            )

            diferenca = datetime.now() - horario_antigo

            if diferenca >= timedelta(hours=12):
                novo_pagamento = True

        else:
            novo_pagamento = True

        # define pagamento
        if novo_pagamento:

            pagamento = 120
            pago = 0

        else:

            pagamento = 0
            pago = 1

        # salva registro
        cursor.execute("""
        INSERT INTO registros
        (cpf, tipo, horario, local, cliente, pagamento, pago, descanso)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            cpf,
            tipo,
            horario,
            local,
            cliente,
            pagamento,
            pago,
            descanso,
        ))

        conexao.commit()
        conexao.close()

        return render_template(
            'sucesso.html',
            cpf=cpf,
            horario=horario
        )

    conexao.close()

    return render_template('erro.html')


# =========================
# LOGIN
# =========================
@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/fazer_login", methods=["POST"])
def fazer_login():
    usuario = request.form["usuario"]
    senha = request.form["senha"]

    conexao = sqlite3.connect("database.db")
    cursor = conexao.cursor()

    cursor.execute("SELECT id FROM admin WHERE usuario=? AND senha=?",
                   (usuario, senha))
    admin = cursor.fetchone()

    conexao.close()

    if admin:
        session["admin"] = True
        return redirect("/admin")

    return "Login inválido"


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# =========================
# ADMIN
# =========================
@app.route("/admin")
def admin():

    if not session.get("admin"):
        return redirect("/login")

    filtro = request.args.get("filtro", "")

    conexao = sqlite3.connect("database.db")
    cursor = conexao.cursor()

    query = """
SELECT registros.id,
       funcionarios.nome,
       funcionarios.cpf,
       registros.tipo,
       registros.horario,
       registros.cliente,
       registros.local,
       registros.descanso,
       registros.epi,
       registros.pagamento,
       registros.pago,
       funcionarios.ativo
FROM registros
LEFT JOIN funcionarios
ON registros.cpf = funcionarios.cpf
WHERE 1=1
"""

    params = []

    if filtro:
        query += " WHERE funcionarios.nome LIKE ? OR funcionarios.cpf LIKE ?"
        params = [f"%{filtro}%", f"%{filtro}%"]

    query += " ORDER BY registros.id DESC"

    cursor.execute(query, params)

    registros = cursor.fetchall()

    conexao.close()

    return render_template("admin.html", registros=registros)


# =========================
# DESATIVAR
# =========================
@app.route("/desativar_funcionario", methods=["POST"])
def desativar():
    cpf = request.form["cpf"].replace(".", "").replace("-", "")

    conexao = sqlite3.connect("database.db")
    cursor = conexao.cursor()

    cursor.execute("UPDATE funcionarios SET ativo=0 WHERE cpf=?", (cpf,))
    conexao.commit()
    conexao.close()

    return redirect("/admin")


# =========================
# REATIVAR
# =========================
@app.route("/reativar_funcionario", methods=["POST"])
def reativar():
    cpf = request.form["cpf"].replace(".", "").replace("-", "")

    conexao = sqlite3.connect("database.db")
    cursor = conexao.cursor()

    cursor.execute("UPDATE funcionarios SET ativo=1 WHERE cpf=?", (cpf,))
    conexao.commit()
    conexao.close()

    return redirect("/admin")


# =========================
# EDITAR
# =========================
@app.route("/editar_funcionario", methods=["POST"])
def editar():
    nome = request.form["nome"]
    cpf = request.form["cpf"].replace(".", "").replace("-", "")

    conexao = sqlite3.connect("database.db")
    cursor = conexao.cursor()

    cursor.execute("UPDATE funcionarios SET nome=? WHERE cpf=?", (nome, cpf))

    conexao.commit()
    conexao.close()

    return redirect("/admin")

# =========================
# EXPORTAR EXCEL
# =========================
@app.route('/exportar')
def exportar():

    if not session.get('admin'):
        return redirect('/login')

    conexao = sqlite3.connect('database.db')

    df = pd.read_sql_query('''
    SELECT funcionarios.nome,
           registros.cpf,
           registros.tipo,
           registros.horario
    FROM registros
    LEFT JOIN funcionarios
    ON registros.cpf = funcionarios.cpf
    ''', conexao)

    conexao.close()

    df.to_excel('relatorio_ponto.xlsx', index=False)

    return "Excel exportado com sucesso!"

@app.route('/pagar_funcionario', methods=['POST'])
def pagar_funcionario():

    if not session.get('admin'):
        return redirect('/login')

    id_registro = request.form['id']

    conexao = sqlite3.connect('database.db')
    cursor = conexao.cursor()

    cursor.execute("""
    UPDATE registros
    SET pago = 1
    WHERE id = ?
    """, (id_registro,))

    conexao.commit()
    conexao.close()

    return redirect('/admin')

@app.route("/epi")
def epi():

    if not session.get("admin"):
        return redirect("/login")
    

    return render_template("epi.html")

@app.route("/salvar_epi", methods=["POST"])
def salvar_epi():

    data_entrega = datetime.now().strftime("%d/%m/%Y")

    conexao = sqlite3.connect("database.db")
    cursor = conexao.cursor()

    cursor.execute("""
    INSERT INTO epi (
        cpf,
        nome,
        blusa_tam,
        blusa_qtd,
        calca_tam,
        calca_qtd,
        bota_tam,
        bota_qtd,
        casaco_tam,
        casaco_qtd,
        apito_qtd,
        capa_chuva_qtd,
        bone_qtd,
        colete_qtd,
        lanterna_qtd,
        protetor_qtd,
        assinatura,
        data_entrega
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    (
        request.form["cpf"],
        request.form["nome"],

        request.form["blusa_tam"],
        request.form["blusa_qtd"],

        request.form["calca_tam"],
        request.form["calca_qtd"],

        request.form["bota_tam"],
        request.form["bota_qtd"],

        request.form["casaco_tam"],
        request.form["casaco_qtd"],

        request.form["apito_qtd"],
        request.form["capa_chuva_qtd"],
        request.form["bone_qtd"],
        request.form["colete_qtd"],
        request.form["lanterna_qtd"],
        request.form["protetor_qtd"],

        request.form["assinatura"],
        data_entrega
    ))

    conexao.commit()
    conexao.close()

    return "Termo salvo com sucesso!"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)