from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'clave_secreta_segura'  # cambia esto por algo más seguro

# ------------------------------
# FUNCIÓN: Conectar con la base de datos
# ------------------------------
def conectar_bd():
    conexion = sqlite3.connect('usuarios.db')
    conexion.row_factory = sqlite3.Row
    return conexion

# ------------------------------
# RUTA PRINCIPAL (LOGIN)
# ------------------------------
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['username']
        contrasena = request.form['password']

        conexion = conectar_bd()
        cursor = conexion.cursor()

        # Busca el usuario en la base de datos
        cursor.execute("SELECT * FROM usuarios WHERE username = ? AND password = ?", (usuario, contrasena))
        fila = cursor.fetchone()
        conexion.close()

        if fila:
            session['usuario'] = usuario
            flash('Inicio de sesión exitoso.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuario o contraseña incorrectos.', 'error')
            return render_template('login.html')
    else:
        return render_template('login.html')

# ------------------------------
# RUTA PROTEGIDA (DESPUÉS DE LOGIN)
# ------------------------------
@app.route('/dashboard')
def dashboard():
    if 'usuario' in session:
        return f"<h2>Bienvenido {session['usuario']}</h2><a href='/logout'>Cerrar sesión</a>"
    else:
        return redirect(url_for('login'))

# ------------------------------
# RUTA PARA CERRAR SESIÓN
# ------------------------------
@app.route('/logout')
def logout():
    session.pop('usuario', None)
    flash('Has cerrado sesión.', 'info')
    return redirect(url_for('login'))

# ------------------------------
# CREAR TABLA (solo la primera vez)
# ------------------------------
def crear_tabla():
    conexion = conectar_bd()
    cursor = conexion.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conexion.commit()
    conexion.close()

# ------------------------------
# AGREGAR UN USUARIO DE PRUEBA
# ------------------------------
def agregar_usuario_demo():
    conexion = conectar_bd()
    cursor = conexion.cursor()
    try:
        cursor.execute("INSERT INTO usuarios (username, password) VALUES (?, ?)", ("demo", "1234"))
        conexion.commit()
        print("Usuario de prueba creado: demo / 1234")
    except sqlite3.IntegrityError:
        print("Usuario demo ya existe.")
    conexion.close()

# ------------------------------
# EJECUTAR APLICACIÓN
# ------------------------------
if __name__ == '__main__':
    crear_tabla()
    agregar_usuario_demo()
    app.run(debug=True)
