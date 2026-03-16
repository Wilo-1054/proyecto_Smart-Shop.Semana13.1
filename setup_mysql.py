"""
setup_mysql.py — Crea la base de datos y tablas en MySQL.
Ejecutar UNA SOLA VEZ: python setup_mysql.py
"""

import mysql.connector
from mysql.connector import Error

ROOT_CONFIG = {
    'host':     'localhost',
    'user':     'root',
    'password': '',        # ← Cambia si tu root tiene contraseña
    'port':     3306,
    'use_pure': True,      # ← Evita el error auth_gssapi_client
}

DB_NAME = 'smartshop_db'

SQL_CREATE_DB = f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

SQL_TABLA_USUARIOS = """
CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario  INT          AUTO_INCREMENT PRIMARY KEY,
    nombre      VARCHAR(100) NOT NULL,
    mail        VARCHAR(150) NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    creado_en   TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
"""

SQL_TABLA_PRODUCTOS = """
CREATE TABLE IF NOT EXISTS productos_mysql (
    id          INT            AUTO_INCREMENT PRIMARY KEY,
    nombre      VARCHAR(120)   NOT NULL,
    cantidad    INT            NOT NULL DEFAULT 0,
    precio      DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    creado_en   TIMESTAMP      DEFAULT CURRENT_TIMESTAMP,
    actualizado TIMESTAMP      DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;
"""

SQL_TABLA_CATEGORIAS = """
CREATE TABLE IF NOT EXISTS categorias (
    id          INT         AUTO_INCREMENT PRIMARY KEY,
    nombre      VARCHAR(80) NOT NULL UNIQUE,
    descripcion TEXT
) ENGINE=InnoDB;
"""

SQL_TABLA_PEDIDOS = """
CREATE TABLE IF NOT EXISTS pedidos (
    id           INT           AUTO_INCREMENT PRIMARY KEY,
    id_usuario   INT           NOT NULL,
    total        DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    estado       ENUM('pendiente','completado','cancelado') DEFAULT 'pendiente',
    creado_en    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
) ENGINE=InnoDB;
"""

SQL_INSERT_USUARIOS = """
INSERT IGNORE INTO usuarios (nombre, mail, password) VALUES
  ('Admin SmartShop', 'admin@smartshop.com', 'admin123'),
  ('Juan Pérez',      'juan@correo.com',     'pass456'),
  ('María López',     'maria@correo.com',    'pass789');
"""

SQL_INSERT_CATEGORIAS = """
INSERT IGNORE INTO categorias (nombre, descripcion) VALUES
  ('Electrónica',  'Dispositivos y accesorios electrónicos'),
  ('Herramientas', 'Herramientas manuales y eléctricas'),
  ('Oficina',      'Artículos de papelería y oficina');
"""

SQL_INSERT_PRODUCTOS = """
INSERT INTO productos_mysql (nombre, cantidad, precio) VALUES
  ('Teclado mecánico',        15,  45.99),
  ('Mouse inalámbrico',       30,  22.50),
  ('Monitor 24 pulgadas',      8, 199.00),
  ('Taladro eléctrico',        5,  89.99),
  ('Grapadora de escritorio', 20,  12.00);
"""


def setup():
    conn = cursor = None
    try:
        print("Conectando a MySQL...")
        conn = mysql.connector.connect(**ROOT_CONFIG)
        cursor = conn.cursor()

        cursor.execute(SQL_CREATE_DB)
        print(f"✔ Base de datos '{DB_NAME}' lista.")

        cursor.execute(f"USE {DB_NAME};")

        for nombre_tabla, sql in [
            ('usuarios',        SQL_TABLA_USUARIOS),
            ('productos_mysql', SQL_TABLA_PRODUCTOS),
            ('categorias',      SQL_TABLA_CATEGORIAS),
            ('pedidos',         SQL_TABLA_PEDIDOS),
        ]:
            cursor.execute(sql)
            print(f"✔ Tabla '{nombre_tabla}' creada.")

        cursor.execute(SQL_INSERT_USUARIOS)
        cursor.execute(SQL_INSERT_CATEGORIAS)
        cursor.execute(SQL_INSERT_PRODUCTOS)
        conn.commit()
        print("✔ Datos de ejemplo insertados.")
        print("\n✅ Configuración completada. Ya puedes correr: python app.py")

    except Error as e:
        print(f"\n❌ Error: {e}")
        print("Verifica que MySQL esté corriendo y que las credenciales sean correctas.")
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()


if __name__ == '__main__':
    setup()
