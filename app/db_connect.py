import psycopg2

def conectar():
    try:
        conexion = psycopg2.connect(
            host="localhost",
            database="users",
            user="postgres",
            password="admin",
            port="5432",
            options="-c client_encoding=UTF8"  # evita errores Unicode
        )
        print("✅ Conexión exitosa a PostgreSQL")
        return conexion
    except Exception as e:
        print("❌ Error en la conexión:", e)
        return None

# Prueba
if __name__ == "__main__":
    conn = conectar()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        print("Versión de PostgreSQL:", cursor.fetchone())
        cursor.close()
        conn.close()
