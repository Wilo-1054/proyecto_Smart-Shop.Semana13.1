"""
productos.py — Persistencia de datos con archivos TXT, JSON y CSV.
Implementa funciones de lectura y escritura para los tres formatos.
"""

import json
import csv
import os

# Rutas de los archivos dentro de la carpeta data/
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
DATA_DIR  = os.path.join(BASE_DIR, 'data')
RUTA_TXT  = os.path.join(DATA_DIR, 'datos.txt')
RUTA_JSON = os.path.join(DATA_DIR, 'datos.json')
RUTA_CSV  = os.path.join(DATA_DIR, 'datos.csv')

# Cabeceras del CSV
CSV_HEADERS = ['nombre', 'cantidad', 'precio']

# ─────────────────────────────────────────────
# Asegurar que el directorio data/ exista
# ─────────────────────────────────────────────
os.makedirs(DATA_DIR, exist_ok=True)


# =============================================
# PERSISTENCIA TXT — usa open() en modo 'a' / 'r'
# =============================================

def guardar_txt(registro: dict) -> None:
    """Agrega un registro al archivo TXT (una línea por producto)."""
    linea = f"{registro['nombre']}|{registro['cantidad']}|{registro['precio']:.2f}\n"
    with open(RUTA_TXT, 'a', encoding='utf-8') as f:
        f.write(linea)


def leer_txt() -> list[dict]:
    """Lee todos los registros del archivo TXT y los retorna como lista de dicts."""
    registros = []
    if not os.path.exists(RUTA_TXT):
        return registros
    with open(RUTA_TXT, 'r', encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            if linea:
                partes = linea.split('|')
                if len(partes) == 3:
                    registros.append({
                        'nombre':   partes[0],
                        'cantidad': int(partes[1]),
                        'precio':   float(partes[2])
                    })
    return registros


# =============================================
# PERSISTENCIA JSON — usa librería json
# =============================================

def guardar_json(registro: dict) -> None:
    """Agrega un registro al archivo JSON (lista de objetos)."""
    datos = leer_json()           # Carga los datos existentes
    datos.append(registro)        # Agrega el nuevo registro como dict
    with open(RUTA_JSON, 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)


def leer_json() -> list[dict]:
    """Lee todos los registros del archivo JSON."""
    if not os.path.exists(RUTA_JSON):
        return []
    with open(RUTA_JSON, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)   # Retorna lista de dicts
        except json.JSONDecodeError:
            return []


# =============================================
# PERSISTENCIA CSV — usa librería csv
# =============================================

def guardar_csv(registro: dict) -> None:
    """Agrega un registro al archivo CSV."""
    archivo_nuevo = not os.path.exists(RUTA_CSV)
    with open(RUTA_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        if archivo_nuevo:
            writer.writeheader()  # Escribe cabeceras solo la primera vez
        writer.writerow({
            'nombre':   registro['nombre'],
            'cantidad': registro['cantidad'],
            'precio':   f"{registro['precio']:.2f}"
        })


def leer_csv() -> list[dict]:
    """Lee todos los registros del archivo CSV y los retorna como lista de dicts."""
    registros = []
    if not os.path.exists(RUTA_CSV):
        return registros
    with open(RUTA_CSV, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for fila in reader:
            registros.append({
                'nombre':   fila['nombre'],
                'cantidad': int(fila['cantidad']),
                'precio':   float(fila['precio'])
            })
    return registros
