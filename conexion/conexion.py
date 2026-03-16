"""
conexion.py — Configuración y gestión de la conexión a MySQL.
Intenta usar mysql-connector-python; si falla, usa PyMySQL como alternativa.

Instalar UNO de estos conectores:
    pip install mysql-connector-python==8.3.0
    pip install PyMySQL
"""

# =============================================
# Parámetros de conexión a MySQL
# ↓↓ AJUSTA ESTOS VALORES SEGÚN TU ENTORNO ↓↓
# =============================================
DB_CONFIG = {
    'host':     'localhost',
    'user':     'root',          # Tu usuario MySQL
    'password': '',              # Tu contraseña MySQL (dejar vacío si no tienes)
    'database': 'smartshop_db',  # Nombre de la base de datos
    'port':     3306,
}


# =============================================
# Selección automática del conector disponible
# =============================================
try:
    import mysql.connector
    from mysql.connector import Error as MySQLError

    def get_connection():
        """Abre y retorna una conexión MySQL con mysql-connector-python."""
        try:
            conn = mysql.connector.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                database=DB_CONFIG['database'],
                port=DB_CONFIG['port'],
                charset='utf8mb4',
                use_pure=True          # ← Evita el error auth_gssapi_client
            )
            if conn.is_connected():
                return conn
        except MySQLError as e:
            raise ConnectionError(f"No se pudo conectar a MySQL: {e}")

    def close_connection(conn, cursor=None):
        """Cierra cursor y conexión de forma segura."""
        try:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()
        except MySQLError:
            pass

    _DRIVER = 'mysql-connector-python'

except ImportError:
    # ── Fallback: PyMySQL ──────────────────────
    import pymysql
    import pymysql.cursors

    def get_connection():
        """Abre y retorna una conexión MySQL con PyMySQL."""
        try:
            conn = pymysql.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                database=DB_CONFIG['database'],
                port=DB_CONFIG['port'],
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            return conn
        except pymysql.Error as e:
            raise ConnectionError(f"No se pudo conectar a MySQL (PyMySQL): {e}")

    def close_connection(conn, cursor=None):
        """Cierra cursor y conexión de forma segura."""
        try:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
        except Exception:
            pass

    _DRIVER = 'PyMySQL'


# =============================================
# Test de conexión (usado desde Flask)
# =============================================
def test_connection():
    """
    Prueba la conexión a MySQL.
    Retorna (True, mensaje) o (False, error).
    """
    try:
        conn = get_connection()
        # mysql-connector expone get_server_info(); PyMySQL no
        if hasattr(conn, 'get_server_info'):
            version = conn.get_server_info()
        else:
            cur = conn.cursor()
            cur.execute("SELECT VERSION()")
            version = cur.fetchone()
            if isinstance(version, dict):
                version = list(version.values())[0]
            cur.close()
        close_connection(conn)
        return True, f"Conectado con {_DRIVER} — MySQL {version}"
    except Exception as e:
        return False, str(e)
