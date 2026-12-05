from flask import Flask, render_template, request, redirect, url_for
import psycopg2
import os
import random

app = Flask(__name__)
DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def init_db():
    if not DATABASE_URL:
        return
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS participantes (
            id SERIAL PRIMARY KEY,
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
    c.close()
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

        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''
            INSERT INTO participantes (nombre, dni, telefono, cantidad, total, codigo_operacion)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (nombre, dni, telefono, cantidad, total, codigo_operacion))
        conn.commit()
        c.close()
        conn.close()
        mensaje = "¡Registro enviado con éxito! Validaremos tu pago por Yape pronto."

    return render_template('index.html', mensaje=mensaje)

@app.route('/admin')
def admin():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM participantes ORDER BY id DESC')
    participantes = c.fetchall()
    c.close()
    conn.close()
    return render_template('admin.html', participantes=participantes, ganador=None, error_sorteo=None)

@app.route('/aprobar/<int:id>')
def aprobar(id):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE participantes SET estado = 'Aprobado' WHERE id = %s", (id,))
    conn.commit()
    c.close()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/eliminar/<int:id>')
def eliminar(id):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM participantes WHERE id = %s", (id,))
    conn.commit()
    c.close()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/sortear')
def sortear():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM participantes ORDER BY id DESC')
    participantes = c.fetchall()
    c.close()
    conn.close()

    aprobados = [p for p in participantes if p[7] == 'Aprobado']
    if not aprobados:
        return render_template(
            'admin.html',
            participantes=participantes,
            ganador=None,
            error_sorteo="No hay participantes aprobados todavía para realizar el sorteo."
        )

    boletos = []
    for p in aprobados:
        cant = max(1, int(p[4]))
        boletos.extend([p] * cant)

    ganador = random.choice(boletos)
    return render_template('admin.html', participantes=participantes, ganador=ganador, error_sorteo=None)

if __name__ == '__main__':
    app.run(debug=True)
