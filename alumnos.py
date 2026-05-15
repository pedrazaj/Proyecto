import sqlite3

# --- Crear tabla si no existe ---
def crear_tabla(conexion):
    cursor = conexion.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alumnos (
            dni TEXT PRIMARY KEY,
            nombre TEXT,
            apellido TEXT,
            nacimiento TEXT,
            direccion TEXT,
            telefono TEXT,
            email TEXT
        )
    """)
    conexion.commit()

    # Verificar si la columna 'nacimiento' existe (por compatibilidad con bases antiguas)
    cursor.execute("PRAGMA table_info(alumnos)")
    columnas = [col[1] for col in cursor.fetchall()]
    if "nacimiento" not in columnas:
        cursor.execute("ALTER TABLE alumnos ADD COLUMN nacimiento TEXT")
        conexion.commit()

# --- Agregar alumno ---
def agregar_alumno(conexion, dni, nombre, apellido, nacimiento, direccion, telefono, email):
    cursor = conexion.cursor()

    # 🔹 Verificar si el DNI ya existe (comparación segura)
    cursor.execute("SELECT dni FROM alumnos WHERE dni = ?", (str(dni).strip(),))
    existe = cursor.fetchone()
    if existe:
        raise ValueError("El DNI ya existe en la base de datos.")

    # 🔹 Insertar alumno
    cursor.execute("""
        INSERT INTO alumnos (dni, nombre, apellido, nacimiento, direccion, telefono, email)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (str(dni).strip(), nombre.strip(), apellido.strip(), nacimiento.strip(),
          direccion.strip(), telefono.strip(), email.strip()))
    conexion.commit()

def listar_alumnos(conexion):
    cursor = conexion.cursor()
    cursor.execute("""
        SELECT dni, nombre, apellido, nacimiento, direccion, telefono, email
        FROM alumnos
        ORDER BY apellido, nombre
    """)
    return cursor.fetchall()

# --- Modificar alumno ---
def modificar_alumno(conexion, dni, nombre=None, apellido=None, nacimiento=None, direccion=None, telefono=None, email=None):
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE alumnos
        SET nombre = ?, apellido = ?, nacimiento = ?, direccion = ?, telefono = ?, email = ?
        WHERE dni = ?
    """, (nombre, apellido, nacimiento, direccion, telefono, email, dni))
    conexion.commit()

# --- Eliminar alumno ---
def eliminar_alumno(conexion, dni):
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM alumnos WHERE dni = ?", (dni,))
    conexion.commit()
    return cursor.rowcount > 0
