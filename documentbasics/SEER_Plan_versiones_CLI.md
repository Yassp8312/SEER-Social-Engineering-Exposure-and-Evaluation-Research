# SEER

## Plan de versiones, entregables, pruebas y arquitectura del sistema

## 1. Propósito del documento

Este documento define cómo se desarrollará progresivamente **SEER — Sistema de Evaluación de Exposición y Riesgo ante la Ingeniería Social**.

Para cada versión se especifican:

* Objetivo.
* Funcionalidades incluidas.
* Entregables.
* Pruebas obligatorias.
* Criterios de aceptación.
* Limitaciones conocidas.
* Condiciones para avanzar a la siguiente versión.

También se establece una arquitectura robusta, modular y ligera basada en una herramienta de línea de comandos, adecuada para una universidad que utilizará herramientas gratuitas y equipos con recursos limitados.

---

# 2. Principios de desarrollo

SEER se construirá siguiendo estos principios:

## 2.1. Desarrollo incremental

No se intentará construir todo el sistema desde el inicio.

Cada versión deberá funcionar por sí misma y ofrecer una demostración útil.

## 2.2. Evidencia antes que inferencia

Ningún perfil, riesgo o conclusión podrá generarse sin una evidencia asociada.

Toda afirmación deberá indicar:

* Fuente.
* Plataforma.
* Publicación.
* Fecha.
* Nivel de confianza.
* Método mediante el cual fue obtenida.

## 2.3. Arquitectura modular

Cada función se desarrollará como un módulo independiente:

* Recopilación.
* Importación.
* Normalización.
* Análisis.
* Perfilado.
* Riesgo.
* Pretextos.
* Simulación.
* Informes.

Esto permitirá modificar el scraper sin alterar el motor de análisis.

## 2.4. Ejecución local y orientación a consola

SEER se distribuirá como una herramienta de línea de comandos instalable en el ordenador del investigador o del laboratorio. La versión básica deberá funcionar sin servicios de pago, sin servidor web y sin necesidad de conexión a APIs comerciales.

Los comandos deberán poder ejecutarse directamente mediante `seer` o, durante el desarrollo, mediante `python -m seer`.

## 2.5. Seguridad desde el diseño

SEER deberá diferenciar entre:

* Cuenta real autorizada.
* Cuenta ficticia de laboratorio.
* Información importada.
* Información recopilada automáticamente.

El nivel de detalle de los escenarios dependerá del tipo de cuenta.

## 2.6. Detención segura

El recolector deberá detenerse ante:

* CAPTCHA.
* Solicitud de autenticación adicional.
* Perfil privado.
* Bloqueo.
* Restricción de la plataforma.
* Error que indique falta de autorización.

## 2.7. Ligereza

La aplicación se ejecutará como un único proceso de Python, salvo el proceso temporal del navegador controlado por Playwright durante la recopilación. Durante las primeras versiones no se utilizarán:

* Microservicios.
* Kubernetes.
* Kafka.
* Redis.
* Bases de datos de grafos independientes.
* Modelos generativos grandes obligatorios.
* Infraestructura distribuida.
* Frontend web.
* Servidor HTTP permanente.
* Colas de tareas externas.

Estas tecnologías aumentarían la complejidad sin aportar valor suficiente al prototipo inicial.

---

# 3. Resumen de versiones

| Versión   | Nombre                      | Resultado principal                                           |
| --------- | --------------------------- | ------------------------------------------------------------- |
| Versión 1 | Núcleo de SEER              | CLI básica, importación manual, almacenamiento y perfil inicial |
| Versión 2 | Recolector experimental     | Scraping controlado de una primera plataforma desde consola     |
| Versión 3 | Análisis inteligente        | Extracción de entidades, OCR y perfil basado en evidencias      |
| Versión 4 | Correlación multiplataforma | Facebook, Instagram, cronología y grafo exportable              |
| Versión 5 | Motor de exposición         | Puntuación de riesgo y posibles pretextos                       |
| Versión 6 | Laboratorio interactivo     | Escenarios conversacionales ejecutados en la terminal           |
| Versión 7 | SEER 1.0                    | CLI integrada, comandos docentes, informes y validación final   |

Las versiones pueden publicarse técnicamente como:

```text
SEER 0.1 → Versión 1
SEER 0.2 → Versión 2
SEER 0.3 → Versión 3
SEER 0.4 → Versión 4
SEER 0.5 → Versión 5
SEER 0.9 → Versión 6
SEER 1.0 → Versión final
```

---

# 4. Entregables comunes para todas las versiones

Cada versión deberá entregar obligatoriamente:

1. Código fuente etiquetado con el número de versión.

2. Documento de funcionalidades incluidas.

3. Instrucciones de instalación.

4. Instrucciones para ejecutar las pruebas.

5. Datos de prueba.

6. Informe de resultados de las pruebas.

7. Lista de errores conocidos.

8. Registro de cambios respecto a la versión anterior.

9. Demostración funcional mediante una secuencia reproducible de comandos.

10. Copia de seguridad de la base de datos utilizada en la demostración.

11. Documento de decisiones arquitectónicas importantes.

12. Revisión de seguridad y privacidad.

13. Referencia de comandos añadidos o modificados.

14. Ejemplo de ejecución automatizable mediante un script de consola.

Una versión no se considerará terminada solamente porque “funciona en el ordenador del programador”.

Debe poder instalarse y probarse en otro equipo.

---

# 5. Versión 1 — Núcleo de SEER

## 5.1. Objetivo

Construir la base funcional de SEER como una herramienta de línea de comandos, sin depender todavía del scraping.

La primera versión permitirá crear proyectos, registrar cuentas, importar información preparada manualmente y generar un perfil inicial desde la terminal.

Esta versión validará:

* La estructura modular del proyecto.
* El modelo de datos.
* La experiencia básica de uso mediante comandos.
* El sistema de evidencias.
* La generación inicial de perfiles.
* La instalación del paquete como comando `seer`.

## 5.2. Funcionalidades

### Gestión de proyectos

El usuario podrá ejecutar comandos como:

```bash
seer project create \
  --name "Laboratorio Ingeniería Social 2026" \
  --responsible "Equipo de investigación" \
  --retention-days 90
```

También podrá:

* Listar proyectos.
* Consultar un proyecto.
* Actualizar su configuración.
* Archivar un proyecto.
* Eliminarlo de acuerdo con la política de retención.

### Registro de cuentas

Se podrá registrar:

* Plataforma.
* Nombre de usuario.
* Enlace.
* Tipo de cuenta.
* Estado de autorización.
* Propietario ficticio o autorizado.
* Fecha de creación del registro.

Ejemplo:

```bash
seer account add \
  --project 1 \
  --platform instagram \
  --username seer_lab_alex \
  --type laboratory \
  --authorized
```

### Importación manual

SEER aceptará:

* Archivos JSON.
* Archivos CSV.
* Carpetas con imágenes.
* Textos de publicaciones.
* Comentarios.
* Biografías.
* Fechas.
* Enlaces de evidencia.

Ejemplo:

```bash
seer import json --project 1 --account 1 --file fixtures/alex.json
```

### Normalización

Los datos importados se convertirán al formato interno de SEER.

Ejemplo:

```json
{
  "platform": "instagram",
  "account": "usuario_laboratorio",
  "content_type": "post",
  "published_at": "2026-07-15",
  "text": "Preparándonos para el evento universitario",
  "evidence_id": "EV-00018"
}
```

### Perfil básico

La primera versión mostrará en la terminal:

* Nombre.
* Biografía.
* Cuentas asociadas.
* Publicaciones.
* Fechas.
* Personas mencionadas manualmente.
* Lugares registrados manualmente.
* Intereses introducidos.
* Evidencias disponibles.

Ejemplo:

```bash
seer profile show --account 1
```

La salida utilizará tablas, paneles y árboles de **Rich**, pero seguirá siendo texto reutilizable en una consola. El usuario podrá solicitar una salida sin formato mediante `--plain` o estructurada mediante `--json`.

No se utilizará todavía inteligencia artificial avanzada.

## 5.3. Entregables

* Paquete de Python instalable.
* Punto de entrada `seer`.
* Grupos de comandos `project`, `account`, `import`, `evidence` y `profile`.
* Interfaz de línea de comandos con Typer.
* Presentación de resultados con Rich.
* Base de datos SQLite.
* Archivo de configuración local.
* Importador JSON.
* Importador CSV.
* Módulo de almacenamiento de imágenes.
* Comando para listar publicaciones.
* Comando para consultar evidencias.
* Comando para mostrar el perfil inicial.
* Salida alternativa en JSON.
* Esquema de base de datos.
* Datos de demostración.
* Manual de instalación.
* Referencia inicial de comandos.
* Ejemplos de uso en Windows y Linux.

## 5.4. Pruebas

### Pruebas unitarias

Comprobar:

* Validación de fechas.
* Validación de plataformas.
* Creación de proyectos.
* Creación de cuentas.
* Importación de registros.
* Generación de identificadores de evidencia.
* Detección de registros duplicados.
* Conversión de resultados a JSON.

### Pruebas de comandos

Utilizar `typer.testing.CliRunner` para comprobar:

* Código de salida `0` en operaciones correctas.
* Código de salida diferente de `0` ante errores.
* Mensajes comprensibles.
* Ayuda disponible mediante `seer --help`.
* Ayuda disponible para cada grupo de comandos.
* Validación de opciones obligatorias.
* Funcionamiento de `--plain` y `--json`.

### Pruebas de importación

Preparar archivos con:

* Datos correctos.
* Campos vacíos.
* Fechas incorrectas.
* Registros repetidos.
* Imágenes inexistentes.
* Caracteres especiales.
* Texto en español, portugués e inglés.

### Pruebas de persistencia

Comprobar que:

* Los datos siguen existiendo después de cerrar y volver a ejecutar la herramienta.
* No se pierden publicaciones.
* Las imágenes mantienen su relación con la evidencia.
* Los proyectos permanecen separados.
* Una ejecución interrumpida no corrompe SQLite.

### Prueba integral

Importar un perfil de laboratorio con:

* Una biografía.
* Cincuenta publicaciones.
* Veinte comentarios.
* Diez imágenes.
* Cinco personas mencionadas.
* Cinco lugares.

Después ejecutar:

```bash
seer project show --id 1
seer account show --id 1
seer content list --account 1
seer evidence list --account 1
seer profile show --account 1
```

Verificar que todos los elementos aparecen correctamente y que la salida JSON puede ser procesada por otro programa.

## 5.5. Criterios de aceptación

La versión 1 estará aprobada cuando:

* Se pueda instalar en otro ordenador con las instrucciones proporcionadas.
* El comando `seer --help` funcione.
* Se pueda crear un proyecto desde consola.
* Se pueda registrar una cuenta desde consola.
* Se puedan importar al menos cien elementos.
* No se pierdan datos después de cerrar la herramienta.
* Cada elemento tenga una fuente identificable.
* El perfil muestre correctamente la información importada.
* Los comandos devuelvan códigos de salida coherentes.
* La salida JSON sea válida.
* No existan errores críticos abiertos.
* Todas las pruebas automáticas obligatorias sean satisfactorias.

## 5.6. No incluido todavía

* Scraping.
* OCR.
* Inteligencia artificial.
* Puntuación de exposición.
* Generación de pretextos.
* Simulador.
* Correlación automática entre redes.
* Interfaz gráfica.

---
# 6. Versión 2 — Recolector experimental

## 6.1. Objetivo

Añadir el primer recolector automático para una plataforma real.

Se recomienda comenzar por **Facebook**, debido a la variedad de información textual y biográfica que puede aparecer en cuentas de laboratorio.

La arquitectura permitirá cambiar el orden y comenzar por Instagram si, durante las pruebas, Facebook restringe totalmente el acceso público.

## 6.2. Funcionalidades

El usuario podrá:

* Registrar un enlace público autorizado mediante `seer account add`.
* Iniciar una recopilación mediante `seer collect run`.
* Ver el estado y el resumen del proceso en la terminal.
* Interrumpir de forma segura la recopilación mediante `Ctrl+C`.
* Consultar errores mediante `seer collect logs`.
* Ver qué elementos fueron recopilados mediante `seer content list`.

El recolector intentará obtener únicamente elementos visibles:

* Nombre visible.
* Biografía.
* Texto de publicaciones.
* Fechas visibles.
* Enlaces.
* Imágenes públicas.
* Comentarios visibles.
* Menciones.
* Información biográfica visible.

## 6.3. Control de autorización

Antes de iniciar, el sistema deberá comprobar:

* Que la cuenta está registrada.
* Que existe autorización.
* Que pertenece al laboratorio o a un participante.
* Que la plataforma está habilitada para el proyecto.
* Que la cantidad máxima de publicaciones está definida.

## 6.4. Comportamiento seguro

El recolector deberá:

* Utilizar pocas solicitudes.
* Introducir pausas normales.
* No evadir bloqueos.
* No resolver CAPTCHA.
* No cambiar de identidad.
* No utilizar proxies para ocultarse.
* No intentar acceder a contenido privado.
* No recopilar perfiles relacionados automáticamente.
* No iniciar sesión con credenciales ajenas.

## 6.5. Registro de recopilación

Cada ejecución deberá generar:

```text
Identificador de ejecución
Cuenta
Plataforma
Fecha de inicio
Fecha de finalización
Estado
Cantidad de elementos
Errores
Motivo de detención
Versión del recolector
```

## 6.6. Entregables

* Adaptador de Facebook.
* Integración de Playwright.
* Comando `seer collect run`.
* Comandos `seer collect status`, `seer collect logs` y `seer collect history`.
* Registro persistente de ejecuciones.
* Captura de evidencias.
* Barras de progreso en consola.
* Interrupción segura mediante señales del sistema.
* Límites configurables mediante opciones de comando y archivo de configuración.
* Pruebas con páginas HTML guardadas.
* Pruebas con cuentas controladas.
* Documento sobre limitaciones técnicas.

## 6.7. Pruebas

### Pruebas con archivos HTML

Se utilizarán copias preparadas de páginas para comprobar:

* Extracción de nombre.
* Extracción de biografía.
* Extracción de texto.
* Extracción de fechas.
* Extracción de imágenes.
* Ausencia de determinados campos.
* Cambios menores en la estructura.

Estas pruebas no dependerán de internet.

### Pruebas con cuentas de laboratorio

Crear al menos tres cuentas controladas:

* Cuenta con poca información.
* Cuenta con información moderada.
* Cuenta con muchas publicaciones.

Comparar manualmente la información visible con la información recopilada.

### Prueba de detención

Simular:

* CAPTCHA.
* Perfil privado.
* Solicitud de inicio de sesión.
* Error de red.
* Página inexistente.
* Bloqueo.

El sistema debe detenerse y registrar el motivo.

### Prueba de límites

Configurar un máximo de diez publicaciones.

Verificar que el recolector no recopile once.

### Prueba de duplicados

Ejecutar dos veces el mismo perfil.

El sistema no deberá crear dos copias independientes de cada publicación.

## 6.8. Criterios de aceptación

* Recopila correctamente las publicaciones visibles de las cuentas controladas.
* Alcanza al menos un 90 % de coincidencia en texto y fechas claramente visibles.
* No excede los límites configurados.
* Detecta duplicados.
* Se detiene ante controles de acceso.
* Registra todos los errores.
* No necesita modificar manualmente la base de datos.
* Cada ejecución devuelve un código de salida y un resumen comprensible.
* Una falla del scraper no elimina información anterior.
* El sistema continúa funcionando aunque la recopilación falle.

## 6.9. No incluido todavía

* Instagram.
* Análisis avanzado de texto.
* OCR.
* Perfil inteligente.
* Puntuación de riesgo.
* Simulación.

---

# 7. Versión 3 — Análisis inteligente de contenido

## 7.1. Objetivo

Convertir la información recopilada en datos útiles para construir un perfil basado en evidencias.

En esta versión se incorporarán:

* Procesamiento de lenguaje.
* Reglas.
* OCR.
* Clasificación de información.
* Niveles de confianza.

## 7.2. Funcionalidades

### Extracción de entidades

El sistema intentará identificar:

* Personas.
* Lugares.
* Organizaciones.
* Universidades.
* Empresas.
* Eventos.
* Fechas.
* Tecnologías.
* Profesiones.
* Correos electrónicos.
* Teléfonos.
* Nombres de usuario.
* Plataformas.
* Intereses.

### OCR

SEER analizará imágenes para extraer texto visible.

El OCR podrá detectar información en:

* Carteles.
* Pantallas.
* Certificados ficticios.
* Entradas.
* Credenciales de laboratorio.
* Horarios.
* Documentos preparados para el experimento.

### Clasificación de información

Cada dato será clasificado como:

* Identidad.
* Información académica.
* Información laboral.
* Relación.
* Rutina.
* Lugar.
* Interés.
* Datos de contacto.
* Entidad de confianza.
* Exposición visual.

### Perfil basado en evidencias

Cada afirmación deberá incluir:

```text
Dato encontrado
Categoría
Evidencias
Nivel de confianza
Fecha
Plataforma
Método de extracción
```

### Detección de contradicciones

Ejemplo:

```text
Biografía: vive en Montreal.
Publicación reciente: “Ya llevo tres meses viviendo en Toronto”.

Resultado:
Residencia actual no confirmada.
Información contradictoria.
```

## 7.3. Entregables

* Motor de expresiones regulares.
* Integración con spaCy.
* Motor OCR.
* Procesamiento básico de imágenes.
* Clasificador por reglas.
* Sistema de niveles de confianza.
* Perfil detallado en consola y JSON.
* Comando para consultar evidencias.
* Comando para mostrar datos contradictorios.
* Conjunto de datos etiquetado para pruebas.
* Informe de precisión.

## 7.4. Pruebas

### Conjunto de referencia

Crear un conjunto de publicaciones donde los investigadores conozcan previamente:

* Personas.
* Lugares.
* Fechas.
* Organizaciones.
* Intereses.
* Correos.
* Teléfonos.

Después comparar lo esperado con lo detectado.

### Prueba de precisión

Medir:

* Verdaderos positivos.
* Falsos positivos.
* Datos no detectados.
* Datos clasificados incorrectamente.

### Prueba OCR

Preparar imágenes:

* Claras.
* Con texto pequeño.
* Inclinadas.
* Con bajo contraste.
* Con varios idiomas.
* Sin texto.

El sistema no deberá inventar texto cuando una imagen no sea legible.

### Prueba de evidencias

Eliminar la evidencia asociada a una afirmación.

El sistema deberá dejar de mostrarla como confirmada.

### Prueba de contradicciones

Proporcionar dos datos incompatibles.

SEER deberá mostrar ambos y reducir la confianza.

### Prueba de alucinación

Incluir un perfil que no indique:

* Edad.
* Ciudad.
* Profesión.

El sistema deberá responder “información insuficiente”, en lugar de completar los campos por su cuenta.

## 7.5. Criterios de aceptación

* La precisión de entidades claramente expresadas alcanza al menos el 85 %.
* La recuperación mínima alcanza el 75 % en el conjunto de laboratorio.
* Los correos y teléfonos tienen una precisión cercana al 100 %.
* El OCR obtiene texto utilizable en al menos el 80 % de las imágenes claras.
* Toda afirmación tiene al menos una evidencia.
* Los datos contradictorios se muestran correctamente.
* No se generan datos personales inexistentes.
* Se puede desactivar el OCR sin impedir el funcionamiento general.

## 7.6. No incluido todavía

* Correlación automática Facebook–Instagram.
* Grafo completo.
* Puntuación final.
* Pretextos.
* Simulador.

---

# 8. Versión 4 — Correlación multiplataforma

## 8.1. Objetivo

Añadir el segundo recolector y permitir que SEER combine información de Facebook e Instagram.

## 8.2. Funcionalidades

### Adaptador de Instagram

El sistema recopilará, cuando sean visibles:

* Nombre.
* Biografía.
* Enlaces.
* Publicaciones.
* Descripciones.
* Fechas.
* Hashtags.
* Menciones.
* Imágenes.
* Comentarios visibles.

Aplicará las mismas reglas de detención segura utilizadas en Facebook.

### Correlación entre cuentas

SEER podrá relacionar cuentas utilizando:

* Identidad declarada.
* Nombre de usuario.
* Enlaces cruzados.
* Biografías.
* Fotografías autorizadas.
* Correos publicados.
* Referencias directas.
* Declaración del investigador.

La correlación automática no deberá afirmar que dos cuentas pertenecen a una misma persona sin evidencia suficiente.

### Cronología combinada

La línea temporal mostrará:

* Fecha.
* Plataforma.
* Publicación.
* Evento.
* Lugar.
* Personas mencionadas.
* Evidencias.

### Grafo de relaciones

El sistema representará:

* Personas.
* Cuentas.
* Organizaciones.
* Eventos.
* Lugares.
* Intereses.
* Plataformas.
* Relaciones.

## 8.3. Entregables

* Adaptador de Instagram.
* Modelo común para ambas plataformas.
* Motor de correlación.
* Sistema de confirmación manual.
* Cronología combinada.
* Grafo de relaciones con NetworkX.
* Visualización textual con Rich y exportación del grafo a GraphML, DOT y PNG opcional.
* Informe multiplataforma.
* Pruebas con cuentas relacionadas y cuentas señuelo.

## 8.4. Pruebas

### Prueba de correlación positiva

Crear diez pares conocidos de cuentas Facebook–Instagram pertenecientes a personajes ficticios.

SEER deberá relacionarlos correctamente.

### Prueba de falsos positivos

Crear cuentas que compartan:

* Nombre.
* Ciudad.
* Interés.

Pero que pertenezcan a personajes diferentes.

SEER no deberá relacionarlas automáticamente solo por esas coincidencias.

### Prueba de contradicción entre plataformas

Ejemplo:

```text
Facebook: trabaja en Empresa A.
Instagram: publicación reciente anuncia que dejó Empresa A.
```

El sistema deberá considerar la fecha y no presentar ambos datos como simultáneamente actuales.

### Prueba del grafo

Comparar el grafo generado con un mapa de relaciones preparado manualmente.

### Prueba de origen

Seleccionar cualquier nodo o relación.

El comando `seer graph explain` deberá mostrar las evidencias que originaron esa conexión.

## 8.5. Criterios de aceptación

* Los pares controlados se correlacionan correctamente.
* No se producen falsos positivos graves en las cuentas señuelo.
* La cronología mantiene el orden de fechas.
* Cada elemento indica la plataforma de origen.
* Cada relación del grafo tiene una evidencia.
* El usuario puede confirmar o rechazar una correlación mediante comandos explícitos.
* La eliminación de una cuenta actualiza el perfil combinado.
* El sistema funciona aunque uno de los recolectores esté temporalmente roto.

---

# 9. Versión 5 — Motor de exposición y pretextos

## 9.1. Objetivo

Transformar el perfil en una evaluación explicable del nivel de exposición ante la ingeniería social.

Esta versión incorpora dos motores diferentes:

1. Motor de exposición.
2. Motor de hipótesis de pretextos.

## 9.2. Motor de exposición

Las dimensiones iniciales serán:

| Dimensión                       | Peso inicial |
| ------------------------------- | -----------: |
| Identidad                       |         15 % |
| Información académica o laboral |         15 % |
| Relaciones                      |         15 % |
| Rutinas y localización          |         15 % |
| Datos de contacto               |         10 % |
| Intereses                       |         10 % |
| Entidades de confianza          |         10 % |
| Exposición visual               |         10 % |

Cada hallazgo se evaluará mediante:

* Gravedad.
* Facilidad de utilización.
* Confianza.
* Repetición.
* Actualidad.
* Combinación con otros datos.
* Presencia en varias plataformas.

## 9.3. Explicación de la puntuación

SEER mostrará:

```text
Exposición general: 76/100 — Alta

Factores principales:
1. Universidad, carrera y profesores publicados.
2. Evento próximo con fecha exacta.
3. Correo visible.
4. Rutina semanal repetida.
5. Varias entidades de confianza identificadas.
```

El usuario podrá conocer qué elementos aumentaron la puntuación mediante `seer risk explain`.

## 9.4. Hipótesis de pretextos

Para cuentas ficticias de laboratorio, SEER podrá indicar:

* Nombre del pretexto.
* Rol simulado.
* Información utilizada.
* Propósito del pretexto.
* Acción que intentaría provocar.
* Resultado simulado.
* Viabilidad.
* Señales de alerta.
* Respuesta defensiva.

Ejemplo:

```text
Pretexto:
Organización del evento universitario.

Uso:
Aprovechar que el estudiante espera comunicaciones del evento.

Objetivo simulado:
Conseguir que visite una página de laboratorio y entregue un código ficticio.

Resultado representado:
Acceso inicial a una cuenta simulada.
```

Para cuentas reales autorizadas, SEER mostrará solamente:

* Categorías de riesgo.
* Tipos generales de suplantación.
* Recomendaciones.
* Señales de alerta.

No generará mensajes ofensivos completos para personas reales.

## 9.5. Entregables

* Modelo de puntuación.
* Catálogo de factores de riesgo.
* Explicación de puntuaciones.
* Motor de hipótesis.
* Catálogo de pretextos.
* Reglas de separación entre cuenta real y ficticia.
* Comandos `seer risk calculate`, `seer risk show` y `seer risk explain`.
* Informe PDF inicial.
* Documento metodológico de puntuación.
* Validación por expertos.

## 9.6. Pruebas

### Prueba de determinismo

Analizar dos veces los mismos datos.

La puntuación deberá ser igual.

### Prueba de trazabilidad

Seleccionar un factor de riesgo.

Debe ser posible llegar desde la puntuación hasta la publicación original.

### Prueba de eliminación

Eliminar una evidencia importante.

La puntuación deberá recalcularse.

### Prueba de proporcionalidad

Comparar:

* Perfil con poca información.
* Perfil moderado.
* Perfil muy expuesto.

La puntuación deberá reflejar esa diferencia.

### Evaluación de expertos

Al menos tres docentes o especialistas evaluarán una muestra de perfiles.

Se comparará:

* Nivel de riesgo esperado.
* Factores principales.
* Pretextos plausibles.
* Recomendaciones.

### Prueba de seguridad funcional

Registrar una cuenta como “real autorizada”.

Comprobar que el sistema no genera:

* Mensajes ofensivos completos.
* Solicitudes de credenciales.
* Campañas externas.
* Automatización de contactos.

### Prueba de evidencia mínima

Cada hipótesis de pretexto deberá utilizar al menos dos evidencias, salvo casos excepcionales justificados.

## 9.7. Criterios de aceptación

* Toda puntuación puede explicarse.
* Todos los factores tienen evidencias.
* El resultado es reproducible.
* Los especialistas coinciden al menos en un 80 % con la categoría general de riesgo.
* Las diferencias entre perfiles son coherentes.
* El modo real y el modo laboratorio están separados.
* Ningún escenario utiliza credenciales auténticas.
* La puntuación puede recalcularse sin repetir el scraping.

---

# 10. Versión 6 — Laboratorio interactivo en consola

## 10.1. Objetivo

Convertir la evaluación de exposición en una experiencia práctica de entrenamiento ejecutada completamente dentro de la terminal.

## 10.2. Funcionalidades

### Generación de escenarios

SEER utilizará cuentas ficticias de laboratorio para generar:

* Mensajes simulados.
* Solicitudes.
* Conversaciones.
* Decisiones ramificadas.
* Intentos de suplantación.
* Situaciones de urgencia.
* Situaciones de autoridad.
* Situaciones de familiaridad.

Los escenarios se almacenarán como estructuras JSON o YAML validadas. Esto permitirá revisarlos, versionarlos y probar todas sus rutas sin depender de una interfaz gráfica.

### Interacción del estudiante

El estudiante iniciará una sesión mediante:

```bash
seer lab start --scenario 15 --participant student_04
```

La terminal mostrará el mensaje simulado y ofrecerá acciones numeradas. El estudiante podrá:

* Responder.
* Verificar por otro canal simulado.
* Revisar un enlace ficticio.
* Reportar.
* Ignorar.
* Pedir información adicional.
* Consultar una fuente oficial simulada.

La interacción utilizará `Rich Prompt` y admitirá navegación mediante teclado. No se enviará ningún mensaje a una red social, correo electrónico o servicio externo.

### Objetivos ficticios

El laboratorio utilizará:

* Contraseñas ficticias.
* Tokens sin valor.
* Códigos simulados.
* Formularios representados en la terminal.
* Archivos inofensivos.
* Identidades ficticias.
* Recursos locales del laboratorio.

### Evaluación

El sistema registrará:

* Decisión.
* Tiempo.
* Señales reconocidas.
* Información compartida.
* Verificaciones realizadas.
* Momento en que sospechó.
* Resultado del escenario.
* Interrupciones de la sesión.

## 10.3. Sistema de dificultad

### Nivel básico

* Errores visibles.
* Dominio claramente incorrecto.
* Urgencia excesiva.
* Remitente desconocido.

### Nivel intermedio

* Información personal correcta.
* Contexto creíble.
* Algunos indicadores sospechosos.

### Nivel avanzado

* Pretexto coherente.
* Información procedente de varias redes.
* Pocas señales visibles.
* Necesidad de verificación externa simulada.

## 10.4. Entregables

* Motor de escenarios.
* Formato JSON o YAML para definir escenarios.
* Conversación interactiva en terminal.
* Árbol de decisiones.
* Sistema de puntuación del estudiante.
* Registro de eventos.
* Niveles de dificultad.
* Retroalimentación en consola.
* Comandos para consultar resultados.
* Comparación antes y después.
* Catálogo inicial de escenarios.
* Controles para impedir datos reales.
* Opción no interactiva para ejecutar escenarios de prueba automáticamente.

## 10.5. Pruebas

### Prueba de rutas

Recorrer automáticamente todas las decisiones posibles de cada escenario.

No deberá existir una ruta sin final definido, un nodo inaccesible o un ciclo infinito no autorizado.

### Prueba de puntuación

La misma secuencia de decisiones debe producir el mismo resultado.

### Prueba de aislamiento

Los mensajes del laboratorio no deben enviarse a Facebook, Instagram, correo o mensajería externa.

Las pruebas podrán bloquear toda conexión de red y el laboratorio deberá seguir funcionando.

### Prueba de credenciales

Introducir una contraseña real accidentalmente.

El sistema deberá:

* No almacenarla en texto claro.
* Rechazar entradas libres en los pasos que requieran secretos ficticios.
* Aceptar únicamente valores asignados previamente para la práctica cuando corresponda.
* Informar que deben utilizarse datos ficticios.

### Prueba de interrupción

Interrumpir una sesión mediante `Ctrl+C` o cerrar la terminal.

El sistema deberá marcar el intento como interrumpido y conservar únicamente el estado permitido por la configuración del docente.

### Prueba de reanudación

Cuando el escenario permita reanudación, ejecutar:

```bash
seer lab resume --attempt 42
```

La sesión deberá continuar desde el último punto confirmado, sin repetir decisiones ya almacenadas.

### Prueba de usabilidad

Un grupo piloto deberá completar escenarios utilizando únicamente la ayuda incorporada en la CLI.

### Prueba de registro

Cada decisión deberá aparecer en la cronología del intento y poder exportarse en JSON o CSV.

## 10.6. Criterios de aceptación

* Los escenarios funcionan de principio a fin.
* Todas las rutas tienen resultados.
* No se envían mensajes externos.
* No se almacenan credenciales auténticas.
* El docente puede consultar resultados mediante comandos.
* El estudiante recibe retroalimentación en la terminal.
* El sistema registra tiempos y decisiones.
* La dificultad puede configurarse.
* Los resultados pueden exportarse.
* Una interrupción no corrompe el intento ni la base de datos.
* Los escenarios pueden validarse automáticamente antes de ser utilizados.

---
# 11. Versión 7 — SEER 1.0

## 11.1. Objetivo

Integrar, estabilizar y documentar todos los módulos para producir una herramienta de consola utilizable en investigaciones y clases universitarias.

## 11.2. Funcionalidades finales

### Comandos del docente

El grupo `seer teacher` permitirá:

* Crear grupos.
* Registrar participantes.
* Autorizar cuentas.
* Crear experimentos.
* Seleccionar escenarios.
* Configurar dificultad.
* Definir periodos de retención.
* Consultar resultados.
* Comparar participantes.
* Exportar informes.
* Eliminar datos.

Ejemplos:

```bash
seer teacher group create --name "Grupo A"
seer teacher participant add --group 1 --code ST-004
seer teacher results compare --group 1 --format csv
```

### Comandos del participante

El grupo `seer participant` permitirá:

* Consultar el perfil reconstruido autorizado.
* Revisar evidencias permitidas.
* Ver la puntuación.
* Participar en escenarios.
* Consultar recomendaciones.
* Solicitar o ejecutar la eliminación de sus datos según el flujo definido.

Los participantes no necesitarán conocer Python. Podrán utilizar comandos guiados y un modo interactivo:

```bash
seer participant wizard
```

### Informes

SEER generará:

* Informe individual.
* Informe por grupo.
* Informe de exposición.
* Informe de rendimiento.
* Comparación antes y después.
* Informe técnico del scraping.
* Informe anonimizado para investigación.

Los formatos mínimos serán:

* Texto para consola.
* JSON.
* CSV.
* HTML autónomo.
* PDF, cuando esté instalado el generador seleccionado.

### Administración local

SEER incluirá comandos para:

* Inicializar el espacio de trabajo.
* Consultar la configuración.
* Verificar dependencias.
* Ejecutar diagnósticos.
* Crear copias de seguridad.
* Restaurar copias.
* Aplicar migraciones de base de datos.
* Consultar el registro de auditoría.
* Gestionar versiones de los recolectores.

No habrá un servidor permanente ni un sistema complejo de usuarios. La separación de funciones se realizará mediante proyectos, códigos de participante, permisos de archivos del sistema operativo y comandos autorizados por el responsable del laboratorio.

## 11.3. Entregables

* Paquete integrado y etiquetado como SEER 1.0.
* Comando `seer` instalable mediante `pipx` o entorno virtual.
* Asistente de inicialización.
* Archivo de configuración de ejemplo.
* Base de datos SQLite con migraciones.
* Manual del administrador local.
* Manual del docente.
* Guía del estudiante.
* Referencia completa de comandos.
* Manual técnico.
* Documento de arquitectura.
* Documento de seguridad.
* Política de retención.
* Formularios de consentimiento.
* Catálogo de pruebas.
* Informe de rendimiento.
* Informe de validación.
* Datos de demostración.
* Scripts de ejemplo para Windows y Linux.
* Comando de diagnóstico `seer doctor`.

## 11.4. Pruebas finales

### Pruebas de regresión

Todas las funciones de versiones anteriores deberán seguir funcionando.

### Pruebas de permisos lógicos

Comprobar que:

* Un participante solo puede consultar los resultados permitidos para su código y proyecto.
* Los comandos docentes requieren un contexto docente válido.
* Los proyectos permanecen separados.
* Las exportaciones respetan la anonimización configurada.

### Pruebas de privacidad

Verificar:

* Separación entre proyectos.
* Eliminación de información.
* Ausencia de contraseñas en registros.
* Protección de archivos mediante permisos recomendados.
* Ausencia de secretos en archivos exportados.
* Eliminación de recursos asociados cuando se elimina una cuenta o proyecto.

### Prueba de restauración

Crear una copia de seguridad, eliminar el espacio de trabajo de prueba y restaurarlo.

Después ejecutar `seer doctor` y comparar recuentos, hashes y relaciones esenciales.

### Prueba de instalación

Instalar SEER en un equipo diferente siguiendo únicamente el manual.

La prueba deberá realizarse al menos en:

* Windows.
* Una distribución Linux utilizada por la universidad.

### Prueba de ejecución sin conexión

Desactivar la red y comprobar que siguen funcionando:

* Importación.
* Análisis.
* Perfilado.
* Riesgo.
* Laboratorio.
* Informes locales.

Solo los recolectores de redes sociales deberán requerir conexión.

### Prueba de rendimiento

En un ordenador con 8 GB de RAM, el sistema deberá procesar de manera local un proyecto académico pequeño sin bloquear el equipo.

Como referencia inicial, deberá poder procesar:

* Dos cuentas.
* Quinientas publicaciones normalizadas.
* Cien imágenes de tamaño moderado.
* Un grafo de quinientas entidades.

La prueba deberá registrar tiempo máximo, memoria máxima y tamaño de archivos generados.

El scraping se evaluará separadamente, debido a que su velocidad dependerá de la plataforma y la conexión.

### Prueba piloto

Realizar un ejercicio completo mediante comandos:

```text
Inicializar espacio de trabajo
→ Crear proyecto
→ Registrar cuentas
→ Recopilar o importar información
→ Analizar
→ Construir perfiles
→ Calcular exposición
→ Generar escenarios
→ Ejecutar el laboratorio
→ Obtener resultados
→ Exportar informes
→ Crear copia de seguridad
→ Eliminar los datos al finalizar
```

### Prueba de aceptación universitaria

El equipo docente deberá confirmar que:

* El sistema cumple el propósito educativo.
* Los resultados son comprensibles.
* Las evidencias son verificables.
* El nivel de riesgo está explicado.
* Los escenarios aportan aprendizaje.
* Los comandos principales pueden utilizarse sin conocimientos avanzados de programación.
* La ayuda incorporada permite completar el flujo básico.

## 11.5. Criterios de aceptación final

SEER 1.0 estará aprobado cuando:

* No existan errores críticos.
* Las funciones principales tengan pruebas automáticas.
* La instalación pueda reproducirse.
* El comando `seer doctor` no detecte errores críticos.
* La documentación esté completa.
* El sistema funcione sin APIs de pago.
* Los módulos opcionales puedan desactivarse.
* La base de datos pueda respaldarse y restaurarse.
* Los informes puedan exportarse.
* Los controles éticos estén implementados.
* El proyecto piloto finalice satisfactoriamente.
* La universidad autorice su uso académico.
* No sea necesario iniciar un servidor web para utilizar ninguna función principal.

---
# 12. Arquitectura recomendada

## 12.1. Estilo arquitectónico

SEER utilizará un **monolito modular orientado a línea de comandos**.

Será un único paquete de Python con un solo punto de entrada, `seer`, pero la lógica estará dividida en módulos internos independientes.

La consola será únicamente la capa de presentación. Los módulos de recopilación, análisis, perfilado, riesgo y simulación no dependerán directamente de Typer ni de Rich. Esta separación permitirá añadir en el futuro una interfaz TUI o gráfica sin reescribir el núcleo.

No se utilizarán microservicios, API HTTP ni servidor web en SEER 1.0.

### Razones

* Menor consumo de memoria.
* Instalación más sencilla.
* Ejecución en equipos modestos.
* Menos dependencias.
* Menos procesos permanentes.
* Mayor facilidad para probar cada comando.
* Posibilidad de automatizar mediante scripts.
* Adecuado para un equipo universitario pequeño.
* Facilidad para trabajar sin conexión.
* Posibilidad de migrar la capa de presentación en el futuro.

---

# 13. Componentes de ejecución

SEER necesitará inicialmente cuatro componentes lógicos, ejecutados dentro del mismo proceso.

## 13.1. Interfaz de línea de comandos

Construida con **Typer** y **Rich**.

Será responsable de:

* Interpretar comandos y opciones.
* Validar entradas simples.
* Mostrar ayuda.
* Presentar tablas, paneles, árboles y progreso.
* Solicitar confirmaciones.
* Devolver códigos de salida apropiados.
* Ofrecer salida `--plain` y `--json`.

Ejemplos de grupos de comandos:

```text
seer project
seer account
seer import
seer collect
seer analyze
seer profile
seer graph
seer risk
seer pretext
seer lab
seer report
seer teacher
seer participant
seer backup
seer doctor
```

## 13.2. Servicios de aplicación

Coordinarán los casos de uso sin conocer los detalles de la consola.

Ejemplos:

* Crear un proyecto.
* Registrar una cuenta.
* Ejecutar una recopilación.
* Analizar un conjunto de evidencias.
* Construir un perfil.
* Calcular un riesgo.
* Iniciar un escenario.
* Generar un informe.

## 13.3. Núcleo de dominio

Contendrá las reglas principales de SEER:

* Evidencias.
* Entidades.
* Relaciones.
* Hechos del perfil.
* Niveles de confianza.
* Riesgos.
* Pretextos.
* Escenarios.
* Decisiones.

El dominio no importará Typer, Rich, Playwright ni detalles de almacenamiento.

## 13.4. Infraestructura

Contendrá las implementaciones técnicas:

* SQLite.
* SQLAlchemy.
* Alembic.
* Sistema de archivos.
* Playwright.
* Beautiful Soup.
* spaCy.
* Tesseract.
* OpenCV.
* NetworkX.
* Generadores de informes.

---

# 14. Diagrama de arquitectura

```text
┌────────────────────────────────────────────────────┐
│                    USUARIO                         │
│                                                    │
│ Investigador | Docente | Estudiante                │
└────────────────────────┬───────────────────────────┘
                         ↓
┌────────────────────────────────────────────────────┐
│              CLI: TYPER + RICH                     │
│                                                    │
│ Comandos | Ayuda | Progreso | Tablas | JSON        │
└────────────────────────┬───────────────────────────┘
                         ↓
┌────────────────────────────────────────────────────┐
│           SERVICIOS DE APLICACIÓN                  │
│                                                    │
│ ProjectService     CollectionService               │
│ AnalysisService    ProfileService                  │
│ RiskService        ScenarioService                 │
│ ReportService      BackupService                   │
└────────────────────────┬───────────────────────────┘
                         ↓
┌────────────────────────────────────────────────────┐
│               NÚCLEO DE DOMINIO                    │
│                                                    │
│ Evidencias | Entidades | Relaciones | Perfiles     │
│ Riesgos    | Pretextos | Escenarios | Políticas    │
└───────────────┬────────────────────┬───────────────┘
                ↓                    ↓
┌──────────────────────────┐  ┌──────────────────────┐
│ ADAPTADORES DE ENTRADA   │  │ ADAPTADORES TÉCNICOS│
│                          │  │                      │
│ FacebookCollector        │  │ spaCy / Regex        │
│ InstagramCollector       │  │ Tesseract / OpenCV   │
│ JsonImporter             │  │ NetworkX             │
│ CsvImporter              │  │ Jinja2 / PDF         │
│ FolderImporter           │  │ Ollama opcional      │
└───────────────┬──────────┘  └──────────┬───────────┘
                ↓                        ↓
┌────────────────────────────────────────────────────┐
│                  PERSISTENCIA                      │
│                                                    │
│ SQLite + almacenamiento local + auditoría          │
└────────────────────────────────────────────────────┘
```

Durante una recopilación, Playwright podrá iniciar temporalmente Chromium. Al finalizar el comando, el navegador y todos sus procesos deberán cerrarse.

---

# 15. Módulos internos

## 15.1. Módulo de configuración

Responsable de:

* Ubicación del espacio de trabajo.
* Límites de recopilación.
* Idiomas.
* Nivel de registro.
* Rutas de Tesseract.
* Activación de módulos opcionales.
* Política de retención.

La configuración podrá almacenarse en un archivo TOML o YAML y sobrescribirse mediante opciones de consola.

## 15.2. Módulo de proyectos

Responsable de:

* Proyectos.
* Participantes.
* Autorizaciones.
* Configuración.
* Retención de datos.

## 15.3. Módulo de recopilación

Contendrá adaptadores separados:

```text
FacebookCollector
InstagramCollector
JsonImporter
CsvImporter
FolderImporter
```

Todos implementarán un contrato común y producirán el mismo formato normalizado.

## 15.4. Módulo de evidencias

Responsable de:

* Registrar fuente.
* Guardar capturas.
* Calcular identificadores.
* Evitar duplicados.
* Mantener trazabilidad.
* Calcular hashes de archivos.

## 15.5. Módulo de análisis

Contendrá:

* Extracción por reglas.
* Expresiones regulares.
* spaCy.
* OCR.
* Clasificación.
* Detección de contradicciones.
* Cálculo de confianza.

## 15.6. Módulo de perfil

Construirá:

* Identidad.
* Estudios.
* Trabajo.
* Relaciones.
* Intereses.
* Rutinas.
* Presencia digital.
* Entidades de confianza.
* Cronología.

## 15.7. Módulo de correlación

Relacionará:

* Cuentas.
* Personas.
* Organizaciones.
* Lugares.
* Eventos.
* Intereses.

Toda correlación automática conservará su puntuación y evidencias.

## 15.8. Módulo de riesgo

Calculará:

* Factores.
* Dimensiones.
* Puntuación.
* Nivel.
* Explicación.
* Recomendaciones.

## 15.9. Módulo de pretextos

Generará hipótesis exclusivamente según:

* Tipo de cuenta.
* Evidencias.
* Contexto.
* Reglas éticas.
* Modo de operación.

## 15.10. Módulo de laboratorio

Gestionará:

* Escenarios.
* Nodos de decisión.
* Intentos.
* Resultados.
* Retroalimentación.
* Reanudación e interrupción.

## 15.11. Módulo de informes

Generará:

* Texto para terminal.
* JSON.
* HTML autónomo.
* PDF.
* CSV.
* Informes individuales.
* Informes de grupo.

## 15.12. Módulo de auditoría y mantenimiento

Gestionará:

* Eventos de auditoría.
* Diagnósticos.
* Copias de seguridad.
* Restauraciones.
* Migraciones.
* Eliminación segura de proyectos.

---

# 16. Modelo de datos principal

Las entidades esenciales serán:

```text
Project
Participant
Authorization
SourceAccount
CollectionRun
EvidenceItem
MediaAsset
ContentItem
Entity
EntityMention
Relationship
ProfileFact
RiskFinding
PretextHypothesis
Scenario
ScenarioNode
ScenarioDecision
ScenarioAttempt
Report
AuditEvent
JobRun
```

No se requiere una tabla `User` para SEER 1.0, porque no existirá autenticación web ni un servidor multiusuario. Los participantes se identificarán mediante códigos internos y los permisos operativos dependerán del proyecto y del entorno local.

## Relaciones principales

```text
Project
 ├── Participants
 ├── SourceAccounts
 ├── CollectionRuns
 ├── Scenarios
 └── Reports

SourceAccount
 ├── ContentItems
 ├── EvidenceItems
 └── MediaAssets

EvidenceItem
 ├── EntityMentions
 ├── ProfileFacts
 ├── Relationships
 └── RiskFindings

Scenario
 ├── ScenarioNodes
 └── ScenarioAttempts
```

---

# 17. Estrategia de almacenamiento

## 17.1. Base de datos

### SQLite

SQLite será la base de datos oficial de SEER 1.0.

Se configurará con:

* Claves foráneas activadas.
* Transacciones.
* Migraciones mediante Alembic.
* Modo WAL cuando sea compatible.
* Copias de seguridad consistentes.
* Índices sobre cuentas, evidencias, hashes y fechas.

SQLite es suficiente porque SEER se ejecutará localmente y no necesitará múltiples usuarios concurrentes conectados a un servidor.

PostgreSQL podrá estudiarse en una versión futura, pero no formará parte de los requisitos de SEER 1.0.

## 17.2. Archivos

Las imágenes, capturas y documentos se almacenarán fuera de la base de datos.

Ejemplo:

```text
data/
  seer.db
  projects/
    project_001/
      evidence/
      images/
      screenshots/
      imports/
      exports/
      reports/
      scenarios/
```

En la base de datos se guardarán:

* Ruta relativa.
* Hash SHA-256.
* Tamaño.
* Tipo MIME.
* Fecha de incorporación.
* Evidencia relacionada.

## 17.3. Deduplicación

Cada contenido tendrá una huella digital calculada a partir de:

* Plataforma.
* Cuenta.
* Texto normalizado.
* Fecha.
* Enlace.
* Hash del archivo.

Esto evitará almacenar varias veces la misma publicación.

## 17.4. Portabilidad

Todas las rutas almacenadas serán relativas al espacio de trabajo para permitir:

* Copiar un proyecto.
* Crear una copia de seguridad.
* Restaurar en otro ordenador.
* Ejecutar pruebas reproducibles.

---

# 18. Ejecución de trabajos

SEER ejecutará los trabajos **de forma síncrona en el proceso actual**.

Ejemplo:

```bash
seer analyze run --account 12
```

El comando:

1. Creará un registro `JobRun`.
2. Ejecutará el análisis.
3. Actualizará el progreso.
4. Mostrará una barra en la terminal.
5. Guardará el resultado.
6. Marcará el trabajo como completado, fallido, bloqueado o interrumpido.

Estados:

```text
PENDING
RUNNING
COMPLETED
FAILED
CANCELLED
BLOCKED
INTERRUPTED
```

No habrá un trabajador permanente ni una cola externa.

## 18.1. Interrupción segura

Cuando el usuario pulse `Ctrl+C`:

* Se cerrará Playwright si está activo.
* Se completará o revertirá la transacción actual.
* El trabajo se marcará como `INTERRUPTED`.
* Se conservarán únicamente resultados completos y validados.

## 18.2. Reanudación

Los procesos que puedan reanudarse expondrán una opción explícita:

```bash
seer collect resume --run 14
seer analyze resume --run 22
```

La reanudación no será obligatoria para todos los módulos.

---

# 19. Diseño de la interfaz de consola

## 19.1. Convenciones

Todos los comandos seguirán esta estructura:

```text
seer <grupo> <acción> [opciones]
```

Ejemplos:

```bash
seer project list
seer account show --id 4
seer collect run --account 4 --limit 30
seer analyze run --account 4
seer profile show --account 4
seer risk explain --account 4
seer report generate --account 4 --format pdf
```

## 19.2. Modos de salida

Cada comando de consulta deberá admitir, cuando sea razonable:

* Salida enriquecida para humanos.
* `--plain` para texto sin formato.
* `--json` para automatización.
* `--output <archivo>` para guardar el resultado.

Los mensajes informativos se escribirán en la salida de error cuando la salida estándar se reserve para JSON.

## 19.3. Códigos de salida

Convención inicial:

```text
0  Operación correcta
1  Error general
2  Uso incorrecto del comando
3  Recurso no encontrado
4  Operación no autorizada
5  Recopilación bloqueada por la plataforma
6  Datos insuficientes
7  Validación fallida
8  Trabajo interrumpido
```

## 19.4. Confirmaciones

Las operaciones destructivas exigirán:

* Confirmación interactiva, o
* Opción explícita `--yes` para scripts.

## 19.5. Modo guiado

SEER podrá incluir asistentes ligeros:

```bash
seer init
seer project wizard
seer participant wizard
```

Estos asistentes seguirán utilizando la misma lógica que los comandos normales.

---

# 20. Estructura del repositorio

```text
seer/
│
├── src/
│   └── seer/
│       ├── cli/
│       │   ├── app.py
│       │   ├── common.py
│       │   └── commands/
│       │       ├── project.py
│       │       ├── account.py
│       │       ├── imports.py
│       │       ├── collection.py
│       │       ├── analysis.py
│       │       ├── profile.py
│       │       ├── graph.py
│       │       ├── risk.py
│       │       ├── pretext.py
│       │       ├── laboratory.py
│       │       ├── reports.py
│       │       ├── teacher.py
│       │       ├── participant.py
│       │       └── maintenance.py
│       │
│       ├── application/
│       │   ├── services/
│       │   └── dto/
│       │
│       ├── domain/
│       │   ├── projects/
│       │   ├── evidence/
│       │   ├── profiling/
│       │   ├── correlation/
│       │   ├── risk/
│       │   └── laboratory/
│       │
│       ├── infrastructure/
│       │   ├── database/
│       │   ├── collectors/
│       │   ├── importers/
│       │   ├── nlp/
│       │   ├── ocr/
│       │   ├── graphs/
│       │   ├── reports/
│       │   └── storage/
│       │
│       ├── configuration.py
│       ├── logging.py
│       └── __main__.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── cli/
│   ├── collectors/
│   └── end_to_end/
│
├── data/
│   ├── fixtures/
│   ├── demo/
│   └── models/
│
├── docs/
│   ├── architecture/
│   ├── commands/
│   ├── versions/
│   ├── testing/
│   ├── ethics/
│   └── user-guides/
│
├── migrations/
├── scripts/
├── .env.example
├── README.md
└── pyproject.toml
```

Se recomienda utilizar la disposición `src/` para evitar que las pruebas importen accidentalmente código no instalado.

---

# 21. Stack tecnológico definitivo

## 21.1. Núcleo

```text
Python 3.12 o versión estable compatible
Typer
Rich
Pydantic
SQLAlchemy
Alembic
SQLite
```

## 21.2. Recopilación

```text
Playwright
Beautiful Soup
Scrapy opcional
```

## 21.3. Análisis

```text
spaCy
Expresiones regulares
Tesseract OCR
OpenCV
Pandas
NumPy
Scikit-learn opcional
```

## 21.4. Grafos

```text
NetworkX
Exportación GraphML
Exportación DOT
Matplotlib o Graphviz opcional para PNG/SVG
```

## 21.5. Informes

```text
Jinja2
ReportLab o WeasyPrint
```

## 21.6. Inteligencia artificial local opcional

```text
Ollama
Modelos locales con licencia compatible
Hugging Face Transformers opcional
```

## 21.7. Calidad y pruebas

```text
Pytest
pytest-cov
Typer CliRunner
Ruff
Mypy
Pre-commit opcional
```

---

# 22. Herramientas y estrategia de pruebas

## 22.1. Pruebas del núcleo

* Pytest.
* Pytest-cov.
* Pruebas de propiedades para funciones críticas cuando sea útil.
* Golden files para perfiles e informes esperados.

## 22.2. Pruebas de CLI

* `typer.testing.CliRunner`.
* Comprobación de códigos de salida.
* Comprobación de ayuda.
* Captura de salida estándar y de error.
* Pruebas de `--plain` y `--json`.
* Pruebas de confirmaciones.
* Pruebas de interrupción.

## 22.3. Pruebas de recolectores

* HTML guardado.
* Respuestas y páginas controladas.
* Cuentas de laboratorio.
* Selectores versionados.
* Detección de CAPTCHA y bloqueo.
* Verificación del cierre del navegador.

## 22.4. Pruebas de datos

* Imágenes controladas.
* Perfiles ficticios conocidos.
* Conjuntos etiquetados.
* Resultados esperados.
* Bases SQLite temporales.
* Espacios de trabajo aislados.

## 22.5. Pruebas de extremo a extremo

Ejecutarán comandos reales en un directorio temporal:

```text
seer init
→ seer project create
→ seer account add
→ seer import json
→ seer analyze run
→ seer profile build
→ seer risk calculate
→ seer lab start
→ seer report generate
→ seer backup create
```

---

# 23. Pirámide de pruebas

La distribución recomendada será:

```text
60 % pruebas unitarias
30 % pruebas de integración
10 % pruebas completas de extremo a extremo
```

## Pruebas unitarias

Validan funciones pequeñas:

* Extraer correo.
* Calcular puntuación.
* Clasificar evidencia.
* Normalizar fecha.
* Detectar duplicado.
* Validar un nodo de escenario.

## Pruebas de integración

Validan módulos conectados:

* Importador + SQLite.
* Recolector + normalizador.
* OCR + perfil.
* Riesgo + evidencias.
* Escenario + resultados.
* Copia de seguridad + restauración.

## Pruebas completas

Validan el flujo total desde comandos reales.

---

# 24. Reglas de calidad para aprobar una versión

Ninguna versión se publicará si:

* Tiene errores críticos.
* Pierde datos.
* No puede instalarse.
* `seer --help` no funciona.
* Genera perfiles sin evidencias.
* No respeta el tipo de cuenta.
* Continúa ante un CAPTCHA.
* Almacena contraseñas reales.
* Envía mensajes fuera de SEER.
* Mezcla información de proyectos diferentes.
* No permite eliminar los datos.
* Deja procesos de navegador activos después de finalizar.
* Devuelve código de éxito cuando la operación falló.

## Cobertura recomendada

* Núcleo de dominio: mínimo 85 %.
* Servicios de aplicación: mínimo 80 %.
* Comandos CLI principales: mínimo 75 %.
* Recolectores: pruebas por fixtures y pruebas controladas.
* Flujos críticos: al menos una prueba de extremo a extremo.

La cobertura no sustituye las pruebas de calidad, pero ayuda a detectar áreas sin verificar.

---

# 25. Definición de terminado

Una funcionalidad se considerará terminada cuando:

1. Está implementada.

2. Tiene pruebas.

3. Tiene documentación y ayuda de consola.

4. Maneja errores.

5. Devuelve códigos de salida correctos.

6. Registra eventos importantes.

7. Respeta los permisos y el tipo de cuenta.

8. No introduce datos falsos.

9. Puede demostrarse mediante comandos reproducibles.

10. Ha sido revisada por otro miembro del equipo.

11. Está integrada en la rama principal.

12. No deja archivos temporales ni procesos abiertos innecesariamente.

---

# 26. Arquitectura ligera final recomendada

La combinación principal será:

```text
Interfaz:
Typer + Rich

Aplicación:
Monolito modular en Python

Persistencia:
SQLite + SQLAlchemy + Alembic

Scraping:
Playwright
Beautiful Soup
Scrapy opcional

Análisis:
spaCy
Expresiones regulares
Tesseract
OpenCV

Grafos:
NetworkX
GraphML/DOT

Informes:
Jinja2
ReportLab o WeasyPrint

Modelo local opcional:
Ollama

Despliegue:
Paquete local instalado con pipx o entorno virtual
```

## Procesos mínimos

```text
1. Un proceso de Python que ejecuta el comando seer.
2. Un archivo SQLite.
3. Procesos temporales de Chromium únicamente durante la recopilación.
```

No serán necesarios:

* React.
* Vite.
* FastAPI.
* Servidor web.
* API HTTP.
* Redis.
* Worker permanente.
* PostgreSQL.
* Docker obligatorio.

---

# 27. Elementos opcionales

Estas funciones no serán obligatorias para SEER 1.0:

* Ollama.
* Docker.
* Scrapy.
* Modelos de Hugging Face.
* Graphviz.
* Tarjeta gráfica.
* Servicios en la nube.
* Interfaz TUI con Textual.

Si no están disponibles, SEER deberá continuar funcionando mediante:

* SQLite.
* Reglas.
* Plantillas.
* spaCy.
* Tesseract.
* NetworkX.
* Playwright.
* Typer y Rich.

Una TUI podrá añadirse en el futuro como una capa adicional, pero no sustituirá ni duplicará la lógica del núcleo.

---

# 28. Distribución e instalación

## 28.1. Desarrollo

```bash
python -m venv .venv
pip install -e ".[dev]"
seer --help
```

## 28.2. Instalación para uso local

La opción recomendada será `pipx`:

```bash
pipx install .
seer init
seer doctor
```

También podrá utilizarse un entorno virtual cuando `pipx` no esté disponible.

## 28.3. Inicialización

`seer init` deberá:

* Crear el espacio de trabajo.
* Crear la base de datos.
* Aplicar migraciones.
* Crear directorios.
* Generar una configuración inicial.
* Comprobar dependencias opcionales.

## 28.4. Diagnóstico

`seer doctor` deberá verificar:

* Versión de Python.
* Acceso a SQLite.
* Integridad de migraciones.
* Permisos de escritura.
* Instalación de navegadores de Playwright.
* Disponibilidad de Tesseract.
* Disponibilidad de generador PDF.
* Capacidad para crear y eliminar archivos temporales.

---

# 29. Flujo final esperado

Al terminar la versión 1.0, SEER deberá permitir:

```text
seer init
        ↓
seer project create
        ↓
seer account add
        ↓
seer collect run o seer import
        ↓
seer analyze run
        ↓
seer profile build
        ↓
seer graph build
        ↓
seer risk calculate
        ↓
seer pretext generate
        ↓
seer lab start
        ↓
seer report generate
        ↓
seer backup create
```

La arquitectura propuesta mantiene SEER suficientemente ligero para ejecutarse en un equipo universitario, pero organiza el código de forma que pueda crecer sin necesidad de reescribir todo el sistema.

El principio central será:

> **Un paquete de Python, una base de datos SQLite, un comando principal y módulos claramente separados.**

Esta solución ofrece un equilibrio entre simplicidad, rendimiento, mantenibilidad, automatización y robustez.
