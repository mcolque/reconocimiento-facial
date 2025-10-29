# Sistema de Reconocimiento Facial para Control de Asistencia

Este proyecto implementa un **sistema de control de asistencia basado en reconocimiento facial**, desarrollado en **Python**.
Está diseñado para una **fábrica textil**, donde permite registrar **entradas, salidas, ausencias e intentos de acceso no autorizados** de los empleados.


---

## Funcionalidades principales

* Detección y reconocimiento facial en tiempo real con cámara web.
* Registro automático de **entradas y salidas**.
* Generación de reportes CSV:

  * `asistencia.csv`
  * `reporte_intentos_fallidos.csv`
  * `reporte_tiempo_trabajado.csv`
  * `reporte_ausentes.csv`
* Registro de **nuevos empleados** con captura fotográfica.
* Administración de **zonas autorizadas** y roles.
* Interfaz gráfica (Tkinter) intuitiva y fácil de usar.

---

## Tecnologías utilizadas

* **Python 3**
* `opencv-python (cv2)` → manejo de cámara, procesamiento y análisis de imágenes en tiempo real.

* `face_recognition` → reconocimiento y codificación de rostros; compara imágenes para identificar personas.

* `os` → interactuar con el sistema de archivos (leer carpetas, crear rutas, borrar archivos, etc.).

* `numpy` → cálculos numéricos, vectores y matrices; útil para distancias faciales y procesamiento de imágenes.

* `datetime` → manejo de fechas y horas, para registrar entradas y salidas del personal.

* `csv` → leer y escribir archivos CSV, usado para reportes de asistencia y registros.

* `tkinter` → crear interfaces gráficas (ventanas, botones, formularios) en Python.

* `tkinter.messagebox` → mostrar mensajes emergentes (alertas, confirmaciones) en la GUI.

* `threading` → ejecutar tareas en paralelo; útil para que la cámara funcione sin bloquear la interfaz.

* `sys` → interactuar con el sistema, por ejemplo salir del programa o capturar argumentos de línea de comandos.

---

## Instalación (Windows/Linux)

### 1. Clonar el repositorio
* cd C:\Users\TuUsuario\Documentos\Proyectos
* git clone https://github.com/mcolque/reconocimiento-facial.git
* cd reconocimiento-facial

### 2. Crear y activar entorno virtual
* python -m venv venv
* venv\Scripts\activate

### 3. (Opcional) Actualizar pip y wheel
* pip install --upgrade pip
* pip install wheel

### 4. Instalar dependencias
* pip install opencv-python face_recognition numpy

### 5. Ejecutar el asistente
* python asistente-entrenador-voz.py

### 6. Desactivar entorno
deactivate

