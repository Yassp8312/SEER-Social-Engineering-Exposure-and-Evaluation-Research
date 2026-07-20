import sqlite3
import os
from pathlib import Path

# Get database path
db_path = Path.home() / ".seer" / "seer.db"

# Connect to database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== Datos Importados por el Importador de Instagram ===\n")

# 1. Profile metadata
print("1. INFORMACIÓN DEL PERFIL:")
cursor.execute('SELECT id, content_type, text, visibility_level FROM content_items WHERE content_type = "profile_metadata"')
profile_data = cursor.fetchall()
if profile_data:
    for item in profile_data:
        print(f"ID: {item[0]}")
        print(f"Tipo: {item[1]}")
        print(f"Visibilidad: {item[3]}")
        print(f"Datos: {item[2]}")
else:
    print("No se encontró información del perfil")

print("\n" + "="*60 + "\n")

# 2. Own posts
print("2. PUBLICACIONES PROPIAS:")
cursor.execute('SELECT id, content_type, text, visibility_level, hashtags, mentioned_users, media_file_path FROM content_items WHERE content_type = "post" AND is_own_post = 1 LIMIT 3')
own_posts = cursor.fetchall()
if own_posts:
    for item in own_posts:
        print(f"ID: {item[0]}")
        print(f"Tipo: {item[1]}")
        print(f"Visibilidad: {item[3]}")
        print(f"Hashtags: {item[4]}")
        print(f"Menciones: {item[5]}")
        print(f"Media: {item[6]}")
        print(f"Texto: {item[2][:100]}...")
        print()
else:
    print("No se encontraron publicaciones propias")

print("\n" + "="*60 + "\n")

# 3. Liked posts with enhanced fields
print("3. LIKED POSTS CON CAMPOS MEJORADOS:")
cursor.execute('SELECT id, content_type, visibility_level, hashtags, mentioned_users, owner_name, owner_username, url FROM content_items WHERE content_type = "post" AND is_own_post = 0 LIMIT 3')
liked_posts = cursor.fetchall()
if liked_posts:
    for item in liked_posts:
        print(f"ID: {item[0]}")
        print(f"Tipo: {item[1]}")
        print(f"Visibilidad: {item[2]}")
        print(f"Hashtags: {item[3]}")
        print(f"Menciones: {item[4]}")
        print(f"Owner: {item[5]}")
        print(f"Owner Username: {item[6]}")
        print(f"URL: {item[7]}")
        print()
else:
    print("No se encontraron liked posts")

print("\n" + "="*60 + "\n")

# 4. Comments with enhanced fields
print("4. COMENTARIOS CON CAMPOS MEJORADOS:")
cursor.execute('SELECT id, content_type, visibility_level, target_post_url, target_owner, text FROM content_items WHERE content_type = "comment" LIMIT 3')
comments = cursor.fetchall()
if comments:
    for item in comments:
        print(f"ID: {item[0]}")
        print(f"Tipo: {item[1]}")
        print(f"Visibilidad: {item[2]}")
        print(f"Target Post URL: {item[3]}")
        print(f"Target Owner: {item[4]}")
        print(f"Texto: {item[5][:80]}...")
        print()
else:
    print("No se encontraron comentarios")

print("\n" + "="*60 + "\n")

# 5. Relationships with visibility levels
print("5. RELACIONES CON NIVELES DE VISIBILIDAD:")
cursor.execute('SELECT content_type, visibility_level, COUNT(*) FROM content_items GROUP BY content_type, visibility_level')
relationships = cursor.fetchall()
if relationships:
    for item in relationships:
        print(f"Tipo: {item[0]}")
        print(f"Visibilidad: {item[1]}")
        print(f"Cantidad: {item[2]}")
        print()
else:
    print("No se encontraron relaciones")

print("\n" + "="*60 + "\n")

# 6. Examples of relationships
print("6. EJEMPLOS DE RELACIONES:")
cursor.execute('SELECT content_type, text, url FROM content_items WHERE content_type = "follower" LIMIT 3')
followers = cursor.fetchall()
if followers:
    print("Followers:")
    for item in followers:
        print(f"  {item[1]} - {item[2]}")
    print()

cursor.execute('SELECT content_type, text, url FROM content_items WHERE content_type = "following" LIMIT 3')
following = cursor.fetchall()
if following:
    print("Following:")
    for item in following:
        print(f"  {item[1]} - {item[2]}")
    print()

cursor.execute('SELECT content_type, text, url FROM content_items WHERE content_type = "profile_search" LIMIT 3')
searches = cursor.fetchall()
if searches:
    print("Profile Searches:")
    for item in searches:
        print(f"  {item[1]} - {item[2]}")
    print()

print("\n" + "="*60 + "\n")

# 7. Summary statistics
print("7. RESUMEN ESTADÍSTICO:")
cursor.execute('SELECT content_type, COUNT(*) FROM content_items GROUP BY content_type')
stats = cursor.fetchall()
for item in stats:
    print(f"{item[0]}: {item[1]}")

conn.close()
