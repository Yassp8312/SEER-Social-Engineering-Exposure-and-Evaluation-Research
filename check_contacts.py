import sqlite3
from pathlib import Path

db_path = Path.home() / ".seer" / "seer.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Verificar tipos de contenido
print("Tipos de contenido en la base de datos:")
cursor.execute('SELECT DISTINCT content_type FROM content_items')
types = cursor.fetchall()
for t in types:
    print(f"  {t[0]}")

print("\nCantidad de contactos:")
cursor.execute('SELECT COUNT(*) FROM content_items WHERE content_type = "contact"')
count = cursor.fetchone()
print(f"  {count[0]}")

print("\nEjemplos de contactos:")
cursor.execute('SELECT id, content_type, text FROM content_items WHERE content_type = "contact" LIMIT 5')
contacts = cursor.fetchall()
for c in contacts:
    print(f"  ID: {c[0]}, Tipo: {c[1]}, Texto: {c[2][:50]}...")

conn.close()
