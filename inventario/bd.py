"""
bd.py — Configuración de SQLAlchemy y modelo ORM ProductoORM.
Utiliza Flask-SQLAlchemy para mapear objetos Python a tablas SQLite.
"""

from flask_sqlalchemy import SQLAlchemy

# Instancia global de SQLAlchemy (se conecta a la app en app.py con db.init_app)
db = SQLAlchemy()


class ProductoORM(db.Model):
    """
    Modelo ORM que mapea la tabla 'productos_orm' en SQLite.
    Cada atributo de clase corresponde a una columna de la tabla.
    """
    __tablename__ = 'productos_orm'

    # Clave primaria autoincrementada
    id       = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre   = db.Column(db.String(120), nullable=False)
    cantidad = db.Column(db.Integer,     nullable=False, default=0)
    precio   = db.Column(db.Float,       nullable=False, default=0.0)

    def __repr__(self):
        return f"<ProductoORM id={self.id} nombre='{self.nombre}'>"

    @property
    def subtotal(self):
        """Calcula el valor total del stock de este producto."""
        return round(self.cantidad * self.precio, 2)
