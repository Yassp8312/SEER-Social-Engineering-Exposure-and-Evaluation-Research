# SEER - Sistema de Evaluación de Exposición y Riesgo ante la Ingeniería Social

**Versión 0.1 (Versión 1 - Núcleo Básico) - Estado: Completo y Funcional**

SEER es una plataforma educativa e investigativa orientada al estudio de la ingeniería social mediante el análisis de información publicada voluntariamente en redes sociales.

## Propósito de la Versión 1

Esta versión inicial proporciona el núcleo funcional de SEER como una herramienta de línea de comandos, permitiendo:

- Crear y gestionar proyectos
- Registrar cuentas de redes sociales
- Importar datos manualmente (JSON, CSV)
- Construir perfiles básicos con datos manuales
- Consultar contenido y evidencias

**Nota:** Esta versión NO incluye scraping automático, análisis de texto con IA, OCR, cálculo de exposición o simulaciones. Estas funcionalidades se añadirán en versiones posteriores.

## Requisitos

- Python 3.12 o superior
- Windows, Linux o macOS
- 8 GB de RAM recomendados
- 10-20 GB de espacio en disco

## Instalación

### Desde el código fuente

```bash
# Clonar el repositorio
git clone https://github.com/seer-project/seer.git
cd seer

# Crear entorno virtual
python -m venv .venv

# Activar entorno virtual
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# Instalar en modo desarrollo
pip install -e ".[dev]"
```

### Configurar el PATH (Windows)

Después de la instalación, es posible que necesites configurar el acceso al comando `seer`. Hay varias opciones:

**Opción 1: Usar función de PowerShell (recomendada para Windows)**
```powershell
# Agregar al perfil de PowerShell
if (!(Test-Path -Path $PROFILE)) { New-Item -ItemType File -Path $PROFILE -Force }
Add-Content -Path $PROFILE -Value "`n# SEER function"
Add-Content -Path $PROFILE -Value "function seer { python -m seer.cli.app `$args }"

# Recargar el perfil
. $PROFILE
```

Luego puedes usar:
```powershell
seer init
seer project list
```

**Opción 2: Usar el módulo Python (sin configurar nada)**
```powershell
python -m seer.cli.app init
python -m seer.cli.app project create --name "Mi Proyecto" --responsible "Yo"
```

**Opción 3: Configurar PATH manualmente**
```powershell
# Temporal (solo sesión actual)
$env:PATH += ";C:\Users\[tu-usuario]\AppData\Local\Python\pythoncore-3.14-64\Scripts"

# Permanente (requiere reiniciar terminal)
[System.Environment]::SetEnvironmentVariable("Path", $env:PATH + ";C:\Users\[tu-usuario]\AppData\Local\Python\pythoncore-3.14-64\Scripts", "User")
```

### Con pipx (recomendado para uso local)

```bash
pip install pipx
pipx install .
```

## Inicialización

Antes de usar SEER, debes inicializar el espacio de trabajo:

```bash
seer init
```

Esto creará:
- Directorio de datos: `~/.seer/`
- Base de datos: `~/.seer/seer.db`
- Configuración: `~/.seer/config.toml`
- Subdirectorios para proyectos, evidencias, imágenes, etc.

## Uso Básico

### 1. Crear un proyecto

```bash
seer project create \
  --name "Laboratorio de Ingeniería Social" \
  --responsible "Equipo de Ciberseguridad" \
  --retention-days 90
```

### 2. Registrar una cuenta

```bash
seer account add \
  --project 1 \
  --platform instagram \
  --username seer_lab_alex \
  --type laboratory \
  --authorized
```

### 3. Importar datos

Importar desde JSON:

```bash
seer import json \
  --project 1 \
  --account 1 \
  --file data/fixtures/alex_instagram.json
```

Importar desde CSV:

```bash
seer import csv \
  --project 1 \
  --account 1 \
  --file data/fixtures/publicaciones.csv
```

Importar desde exportación de Instagram:

```bash
seer import instagram \
  --project 1 \
  --account 1 \
  --path data/material_prueba
```

Este comando importa datos desde el directorio de exportación de Instagram (archivos HTML), incluyendo:
- Publicaciones que te gustan (liked_posts.html) - Con hashtags, menciones, owner info, URLs
- Comentarios en publicaciones (post_comments_1.html) - Con target owner y fechas
- Publicaciones propias (posts.html) - Con etiquetados y dispositivo
- Información del perfil (personal_information.html) - Email, teléfono, bio
- Contactos sincronizados (synced_contacts.html) - **Red de contactos del usuario**
- Actividad de login (login_activity.html) - **Información de dispositivos, SO, IPs y ubicaciones**
- Archivos multimedia (directorio media/posts)
- Seguidores (followers_1.html) - **Muy importante para análisis de influencia**
- A quién sigues (following.html) - **Intereses y relaciones**
- Amigos cercanos (close_friends.html) - **Relaciones fuertes**
- Búsquedas de perfiles recientes (profile_searches.html) - **Intereses actuales**

**Campos mejorados importados:**
- Hashtags extraídos del texto
- Menciones de usuarios (@username)
- Información del owner (nombre y username)
- URLs de publicaciones
- Fechas de publicación originales
- Niveles de visibilidad (PUBLIC, PRIVATE_EXPORT, SECURITY_PRIVATE)
- Normalización de texto para problemas de encoding
- Resumen detallado de importación con estadísticas
- Información de dispositivos (tipo de dispositivo, modelo, versión del SO, IPs)
- Red de contactos (nombre, teléfono, información de contacto)

Importar desde exportación de Facebook:

```bash
seer import facebook \
  --project 1 \
  --account 1 \
  --path Facebook
```

Este comando importa datos desde el directorio de exportación de Facebook (archivos HTML), incluyendo:
- Amigos (connections/friends/your_friends.html) - **Red de contactos de Facebook**
- A quién sigues (connections/followers/who_you've_followed.html) - **Intereses y relaciones**
- Actividad de login (security_and_login_information/where_you're_logged_in.html) - **Información de dispositivos, IPs y ubicaciones**
- Publicaciones propias (your_facebook_activity/posts/your_posts__check_ins__photos_and_videos_1.html)
- Comentarios (your_facebook_activity/comments_and_reactions/comments.html)
- Likes y reacciones (your_facebook_activity/comments_and_reactions/likes_and_reactions.html) - **Con autor y tipo de reacción**
- Información del perfil (personal_information/profile_information/profile_information.html)

**Campos mejorados importados:**
- Información de dispositivos (tipo de dispositivo, nombre, OS)
- IPs y ubicaciones de login
- Tipo de reacción (Me gusta, Me encanta, etc.)
- Autor de publicaciones y reacciones
- URLs de publicaciones
- Fechas de publicación originales
- Niveles de visibilidad (PUBLIC, PRIVATE_EXPORT, SECURITY_PRIVATE, PUBLIC_POST, PUBLIC_COMMENT, PUBLIC_INTERACTION)
- Resumen detallado de importación con estadísticas por tipo de contenido
- Collection Run ID para rastrear sesiones de importación
- Evidence Items para cada contenido importado

### 4. Consultar contenido

Listar todo el contenido de una cuenta:

```bash
seer content list --account 1
```

Ver detalles de un contenido específico:

```bash
seer content show --id 1
```

Con salida en JSON:

```bash
seer content list --account 1 --json
```

Con salida en texto plano:

```bash
seer content list --account 1 --plain
```

**Ejemplos de exploración de datos:**

**Filtrar por tipo de contenido (recomendado):**
```bash
seer content list --account 1 --type post
seer content list --account 1 --type contact
seer content list --account 1 --type login_activity
seer content list --account 1 --type comment
seer content list --account 1 --type follower
seer content list --account 1 --type following
```

**Ver todo el contenido:**
```bash
seer content list --account 1
```

**Ver detalles específicos:**
```bash
seer content show --id 1
```

**Opción alternativa: Usar el script de verificación**
```bash
python check_import.py
```

Este script muestra estadísticas completas y ejemplos de todos los datos importados.

### 5. Construir perfil

En la Versión 1, los datos del perfil deben agregarse manualmente:

```bash
seer profile build --account 1
```

El sistema te pedirá que ingreses hechos del perfil de forma interactiva.

### 6. Ver perfil

```bash
seer profile show --account 1
```

Con salida en JSON:

```bash
seer profile show --account 1 --json
```

## Comandos Disponibles

### Gestión de Proyectos

```bash
seer project create      # Crear nuevo proyecto
seer project list        # Listar proyectos
seer project show        # Mostrar detalles de un proyecto
seer project update      # Actualizar proyecto
seer project archive     # Archivar proyecto
seer project delete      # Eliminar proyecto
```

### Gestión de Cuentas

```bash
seer account add         # Agregar cuenta a un proyecto
seer account list        # Listar cuentas
seer account show        # Mostrar detalles de cuenta
seer account update      # Actualizar cuenta
```

### Importación de Datos

```bash
seer import json         # Importar desde JSON
seer import csv          # Importar desde CSV
seer import instagram    # Importar desde exportación de Instagram
seer import facebook     # Importar desde exportación de Facebook
seer import folder       # Importar imágenes desde carpeta (no implementado en v1)
```

### Gestión de Contenido

```bash
seer content list        # Listar contenido de una cuenta
seer content show        # Mostrar detalles de un contenido
```

### Gestión de Perfiles

```bash
seer profile build       # Construir perfil (manual en v1)
seer profile show        # Mostrar perfil
```

## Opciones de Salida

La mayoría de los comandos de consulta admiten:

- `--plain`: Salida en texto plano sin formato
- `--json`: Salida en formato JSON para automatización

## Estructura de Datos JSON

Para importar desde JSON, usa el siguiente formato:

```json
{
  "items": [
    {
      "content_type": "post",
      "platform": "instagram",
      "platform_id": "post_001",
      "text": "Texto de la publicación",
      "published_at": "2026-07-01T10:30:00",
      "visibility": "public",
      "url": "https://instagram.com/p/post_001"
    }
  ]
}
```

Tipos de contenido válidos:
- `post`
- `comment`
- `biography`
- `story`
- `message`

## Estructura de Datos CSV

Para importar desde CSV, incluye las siguientes columnas:

```
content_type,platform,platform_id,text,published_at,visibility,url
post,instagram,post_001,Texto de la publicación,2026-07-01T10:30:00,public,https://instagram.com/p/post_001
```

## Configuración

La configuración se almacena en `~/.seer/config.toml`. Puedes editar este archivo para personalizar:

- Límites de recopilación
- Período de retención predeterminado
- Nivel de registro
- Rutas de herramientas externas (Tesseract, spaCy)

## Datos de Demostración

Se incluyen datos de demostración en `data/fixtures/alex_instagram.json` para probar la funcionalidad de importación.

## Arquitectura

SEER sigue una arquitectura modular:

- **CLI**: Typer + Rich para interfaz de línea de comandos
- **Aplicación**: Servicios que coordinan casos de uso
- **Dominio**: Modelos de negocio y reglas
- **Infraestructura**: Base de datos (SQLite), importadores, almacenamiento

## Limitaciones de la Versión 1

Esta versión NO incluye:

- ❌ Scraping automático de redes sociales
- ❌ Análisis de texto con NLP
- ❌ OCR de imágenes
- ❌ Extracción automática de entidades
- ❌ Cálculo de exposición y riesgo
- ❌ Generación de pretextos
- ❌ Simulador de ingeniería social
- ❌ Correlación multiplataforma
- ❌ Interfaz gráfica

Estas funcionalidades se añadirán en versiones posteriores según el plan de desarrollo.

## Próximas Versiones

- **Versión 2**: Recolector experimental (Facebook)
- **Versión 3**: Análisis inteligente (NLP, OCR)
- **Versión 4**: Correlación multiplataforma
- **Versión 5**: Motor de exposición y pretextos
- **Versión 6**: Laboratorio interactivo
- **Versión 7**: SEER 1.0 completo

## Seguridad y Privacidad

SEER está diseñado con principios de seguridad desde el diseño:

- Solo trabaja con cuentas autorizadas o de laboratorio
- No evadir controles de las plataformas
- No almacenar contraseñas reales
- Datos retenidos solo por el período configurado
- Auditoría de todas las operaciones

## Licencia

MIT License - Ver archivo LICENSE para detalles.

## Solución de Problemas

### Windows: El comando `seer` no funciona

Si obtienes el error "seer : El término 'seer' no se reconoce como nombre de un cmdlet", usa una de estas soluciones:

**Solución 1: Usar función de PowerShell**
```powershell
# Agregar al perfil
Add-Content -Path $PROFILE -Value "`nfunction seer { python -m seer.cli.app `$args }"
. $PROFILE
```

**Solución 2: Usar el módulo Python**
```powershell
python -m seer.cli.app init
python -m seer.cli.app project list
```

### Error de Alembic: "No 'script_location' key found"

Este error se ha corregido en la versión actual. Si lo experimentas, reinstala SEER:

```bash
python -m pip uninstall seer -y
python -m pip install -e .
```

### Error: "table projects already exists"

Si obtienes este error al ejecutar `seer init`, elimina la base de datos existente:

```bash
# Windows
Remove-Item "$env:USERPROFILE\.seer\seer.db" -Force
Remove-Item "$env:USERPROFILE\.seer" -Recurse -Force

# Linux/macOS
rm -rf ~/.seer/seer.db
rm -rf ~/.seer
```

Luego ejecuta `seer init` nuevamente.

## Soporte

Para reportar problemas o sugerir mejoras:
- GitHub Issues: https://github.com/seer-project/seer/issues
- Documentación: https://seer.readthedocs.io

## Agradecimientos

Proyecto desarrollado para fines educativos y de investigación en ciberseguridad.
