from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorteo.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS participantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            dni TEXT NOT NULL,
            telefono TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            total REAL NOT NULL,
            codigo_operacion TEXT NOT NULL,
            estado TEXT DEFAULT 'Pendiente'
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/', methods=['GET', 'POST'])
def index():
    mensaje = None
    if request.method == 'POST':
        nombre = request.form['nombre']
        dni = request.form['dni']
        telefono = request.form['telefono']
        cantidad = int(request.form['cantidad'])
        total = cantidad * 1.00
        codigo_operacion = request.form['codigo_operacion']

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            INSERT INTO participantes (nombre, dni, telefono, cantidad, total, codigo_operacion)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (nombre, dni, telefono, cantidad, total, codigo_operacion))
        conn.commit()
        conn.close()
        mensaje = "¡Registro enviado con éxito! Validaremos tu pago por Yape pronto."

    return render_template('index.html', mensaje=mensaje)

@app.route('/admin')
def admin():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM participantes ORDER BY id DESC')
    participantes = c.fetchall()
    conn.close()
    return render_template('admin.html', participantes=participantes)

@app.route('/aprobar/<int:id>')
def aprobar(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE participantes SET estado = 'Aprobado' WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)
