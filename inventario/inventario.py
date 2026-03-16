import sqlite3

# =============================================
# CLASE Producto: Representa un ítem del inventario
# Aplica POO con atributos encapsulados y métodos getter/setter
# =============================================
class Producto:
    def __init__(self, id, nombre, cantidad, precio):
        self.__id = id           # Atributo privado (encapsulamiento)
        self.__nombre = nombre
        self.__cantidad = cantidad
        self.__precio = precio

    # --- Getters ---
    @property
    def id(self):
        return self.__id

    @property
    def nombre(self):
        return self.__nombre

    @property
    def cantidad(self):
        return self.__cantidad

    @property
    def precio(self):
        return self.__precio

    # --- Setters ---
    @nombre.setter
    def nombre(self, valor):
        if not valor.strip():
            raise ValueError("El nombre no puede estar vacío.")
        self.__nombre = valor.strip()

    @cantidad.setter
    def cantidad(self, valor):
        if valor < 0:
            raise ValueError("La cantidad no puede ser negativa.")
        self.__cantidad = valor

    @precio.setter
    def precio(self, valor):
        if valor < 0:
            raise ValueError("El precio no puede ser negativo.")
        self.__precio = valor

    def __repr__(self):
        return f"Producto(id={self.__id}, nombre='{self.__nombre}', cantidad={self.__cantidad}, precio={self.__precio:.2f})"


# =============================================
# CLASE Inventario: Gestiona la colección de productos
# Usa un DICCIONARIO como colección principal {id: Producto}
# para búsqueda O(1) por ID
# =============================================
class Inventario:
    def __init__(self, db_path=None):
        if db_path is None:
            import os
            db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'smartshop.db')
        self.db_path = db_path
        # COLECCIÓN: diccionario en memoria para acceso rápido
        self._cache: dict[int, Producto] = {}
        self._conectar_db()
        self._cargar_cache()

    # --- Conexión y creación de tabla ---
    def _conectar_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS productos (
                    id       INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre   TEXT    NOT NULL,
                    cantidad INTEGER NOT NULL DEFAULT 0,
                    precio   REAL    NOT NULL DEFAULT 0.0
                )
            ''')
            conn.commit()

    # --- Carga inicial del cache desde SQLite ---
    def _cargar_cache(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM productos")
            # COLECCIÓN: lista de tuplas → diccionario de objetos Producto
            self._cache = {fila[0]: Producto(*fila) for fila in cursor.fetchall()}

    # =========== CRUD ===========

    # CREATE
    def agregar(self, nombre: str, cantidad: int, precio: float) -> Producto:
        """Inserta un producto nuevo en SQLite y lo agrega al cache."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO productos (nombre, cantidad, precio) VALUES (?, ?, ?)",
                (nombre.strip(), cantidad, precio)
            )
            conn.commit()
            nuevo_id = cursor.lastrowid
        producto = Producto(nuevo_id, nombre.strip(), cantidad, precio)
        self._cache[nuevo_id] = producto   # Actualiza cache
        return producto

    # READ - todos
    def obtener_todos(self) -> list[Producto]:
        """Retorna una lista con todos los productos (desde el cache)."""
        return list(self._cache.values())

    # READ - por ID
    def obtener_por_id(self, producto_id: int) -> Producto | None:
        """Busca un producto por su ID usando el diccionario (O(1))."""
        return self._cache.get(producto_id)

    # READ - búsqueda por nombre (parcial, case-insensitive)
    def buscar_por_nombre(self, texto: str) -> list[Producto]:
        """Filtra productos cuyo nombre contenga el texto buscado."""
        texto_lower = texto.lower()
        # COLECCIÓN: comprensión de lista con filtro
        return [p for p in self._cache.values() if texto_lower in p.nombre.lower()]

    # UPDATE
    def actualizar(self, producto_id: int, nombre: str, cantidad: int, precio: float) -> bool:
        """Actualiza un producto existente en SQLite y en el cache."""
        if producto_id not in self._cache:
            return False
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE productos SET nombre=?, cantidad=?, precio=? WHERE id=?",
                (nombre.strip(), cantidad, precio, producto_id)
            )
            conn.commit()
        # Actualiza el objeto en cache
        self._cache[producto_id] = Producto(producto_id, nombre.strip(), cantidad, precio)
        return True

    # DELETE
    def eliminar(self, producto_id: int) -> bool:
        """Elimina un producto por ID de SQLite y del cache."""
        if producto_id not in self._cache:
            return False
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM productos WHERE id=?", (producto_id,))
            conn.commit()
        del self._cache[producto_id]   # Elimina del diccionario
        return True

    # --- Estadísticas usando conjuntos y tuplas ---
    def nombres_unicos(self) -> set:
        """Retorna un CONJUNTO con los nombres de todos los productos (sin duplicados)."""
        return {p.nombre for p in self._cache.values()}

    def resumen(self) -> tuple:
        """Retorna una TUPLA con (total_productos, total_unidades, valor_total)."""
        total_productos = len(self._cache)
        total_unidades = sum(p.cantidad for p in self._cache.values())
        valor_total = sum(p.cantidad * p.precio for p in self._cache.values())
        return (total_productos, total_unidades, round(valor_total, 2))
