import sqlite3

conexao = sqlite3.connect('database.db')
cursor = conexao.cursor()

novo_usuario = "Marisa Livramento"
nova_senha = "*G251260a"

cursor.execute("""
UPDATE admin
SET usuario = ?, senha = ?
WHERE id = 1
""", (novo_usuario, nova_senha))

conexao.commit()
conexao.close()

print("Admin atualizado com sucesso!")