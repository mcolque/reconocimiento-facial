import cv2
import face_recognition
import os
import numpy as np
from datetime import datetime
import csv

# ============================================================
# CONFIGURACION GLOBAL
# ============================================================
RUTA_BASE_EMPLEADOS = "data/base_empleados.csv"
RUTA_FOTOS_EMPLEADOS = "data/empleados/"
RUTA_ASISTENCIA = "reports/asistencia.csv"
RUTA_INTENTOS_FALLIDOS = "reports/reporte_intentos_fallidos.csv"
RUTA_TIEMPO_TRABAJADO = "reports/reporte_tiempo_trabajado.csv"
RUTA_AUSENTES = "reports/reporte_ausentes.csv"

HORA_LIMITE_TARDANZA = datetime.strptime("08:30:00", "%H:%M:%S").time()
HORA_LIMITE_AUSENCIA = datetime.strptime("20:00:00", "%H:%M:%S").time()

# Estructura jerarquica de la fabrica
ESTRUCTURA_FABRICA = {
    "Administracion": {
        "roles": ["Administrador"],
        "zonas": ["Oficina Administrativa", "Oficina de Supervision", "Area de Produccion", "Puesto de Seguridad", "Comedor"]
    },
    "Produccion": {
        "roles": ["Supervisor", "Operario"],
        "zonas": ["Area de Produccion", "Oficina de Supervision", "Comedor"]
    },
    "Seguridad": {
        "roles": ["Seguridad"],
        "zonas": ["Puesto de Seguridad", "Area de Produccion", "Oficina Administrativa", "Oficina de Supervision", "Comedor"]
    },
    "Mantenimiento": {
        "roles": ["Limpieza"],
        "zonas": ["Area de Produccion", "Comedor", "Puesto de Seguridad"]
    }
}

ZONAS_DISPONIBLES = ["Oficina Administrativa", "Oficina de Supervision", "Area de Produccion", "Puesto de Seguridad", "Comedor"]
ZONA_ACTUAL = "Area de Produccion"


# ============================================================
# GESTION DE ZONAS
# ============================================================
def cambiar_zona_actual(nueva_zona):
    """Cambia la zona actual del sistema."""
    global ZONA_ACTUAL
    if nueva_zona in ZONAS_DISPONIBLES:
        ZONA_ACTUAL = nueva_zona
        print(f"[OK] Zona cambiada a: {ZONA_ACTUAL}")
        return True
    print(f"[ERROR] '{nueva_zona}' no es una zona valida")
    return False


def seleccionar_zona_menu():
    """Permite seleccionar una zona desde el menu."""
    print("\n" + "="*60)
    print("SELECCIONAR ZONA")
    print("="*60)
    
    for i, zona in enumerate(ZONAS_DISPONIBLES, 1):
        marcador = "[*]" if zona == ZONA_ACTUAL else "[ ]"
        print(f"{i}. {zona} {marcador}")
    
    print("="*60)
    
    try:
        opcion = input("\nSeleccione una zona (numero) o Enter para mantener actual: ").strip()
        
        if opcion == "":
            print(f"[OK] Se mantiene la zona: {ZONA_ACTUAL}")
            return ZONA_ACTUAL
        
        indice = int(opcion) - 1
        if 0 <= indice < len(ZONAS_DISPONIBLES):
            cambiar_zona_actual(ZONAS_DISPONIBLES[indice])
            return ZONAS_DISPONIBLES[indice]
        
        print("[ERROR] Opcion invalida. Se mantiene la zona actual.")
        return ZONA_ACTUAL
    except ValueError:
        print("[ERROR] Entrada invalida. Se mantiene la zona actual.")
        return ZONA_ACTUAL


# ============================================================
# CARGA Y CODIFICACION
# ============================================================
def cargar_empleados():
    """Carga los empleados desde el archivo CSV."""
    try:
        with open(RUTA_BASE_EMPLEADOS, 'r', encoding='utf-8') as f:
            empleados = list(csv.DictReader(f))
        print(f"[OK] {len(empleados)} empleados cargados correctamente")
        return empleados
    except FileNotFoundError:
        print(f"[ERROR] No se encontro el archivo {RUTA_BASE_EMPLEADOS}")
        return []
    except Exception as e:
        print(f"[ERROR] Error al cargar empleados: {e}")
        return []


def preparar_datos_empleados(empleados):
    """Prepara imagenes, nombres y zonas autorizadas de los empleados."""
    imagenes, nombres, zonas = [], [], []
    
    for empleado in empleados:
        img = cv2.imread(empleado['imagen'])
        if img is not None:
            imagenes.append(img)
            nombres.append(empleado['nombre'].upper())
            zonas.append(empleado.get('zonas_autorizadas', '').split(';'))
        else:
            print(f"[ADVERTENCIA] No se pudo cargar la imagen de {empleado['nombre']}")
    
    return imagenes, nombres, zonas


def codificar_rostros(imagenes):
    """Genera las codificaciones faciales de las imagenes."""
    codificaciones = []
    for img in imagenes:
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        codigos = face_recognition.face_encodings(img_rgb)
        if codigos:
            codificaciones.append(codigos[0])
    return codificaciones


# ============================================================
# REGISTRO Y ARCHIVOS
# ============================================================
def crear_archivo_csv(ruta, encabezados):
    """Crea un archivo CSV con encabezados si no existe."""
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if not os.path.exists(ruta):
        with open(ruta, "w", newline='', encoding='utf-8') as f:
            csv.writer(f).writerow(encabezados)


def leer_csv(ruta):
    """Lee todos los registros de un archivo CSV."""
    if os.path.exists(ruta):
        with open(ruta, 'r', encoding='utf-8') as f:
            return list(csv.DictReader(f))
    return []


def guardar_csv(ruta, registros, encabezados):
    """Guarda registros en un archivo CSV."""
    with open(ruta, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=encabezados)
        writer.writeheader()
        writer.writerows(registros)


def registrar_asistencia(nombre, zona):
    """Registra la entrada o salida de un empleado."""
    encabezados = ["nombre", "zona", "fecha", "hora_entrada", "hora_salida", "tardanza"]
    crear_archivo_csv(RUTA_ASISTENCIA, encabezados)
    
    fecha_actual = datetime.now().strftime("%Y-%m-%d")
    hora_actual = datetime.now().strftime("%H:%M:%S")
    registros = leer_csv(RUTA_ASISTENCIA)
    
    # Buscar registro existente sin salida
    for registro in registros:
        if (registro['nombre'] == nombre and registro['zona'] == zona and 
            registro['fecha'] == fecha_actual and not registro['hora_salida']):
            registro['hora_salida'] = hora_actual
            print(f"[SALIDA] {nombre} en {zona} a las {hora_actual}")
            guardar_csv(RUTA_ASISTENCIA, registros, encabezados)
            return
    
    # Crear nueva entrada
    tardanza = "Si" if datetime.now().time() > HORA_LIMITE_TARDANZA else "No"
    registros.append({
        'nombre': nombre, 'zona': zona, 'fecha': fecha_actual,
        'hora_entrada': hora_actual, 'hora_salida': '', 'tardanza': tardanza
    })
    print(f"[ENTRADA] {nombre} en {zona} a las {hora_actual}")
    guardar_csv(RUTA_ASISTENCIA, registros, encabezados)


def registrar_intento_fallido(nombre, zona):
    """Registra un intento de acceso no autorizado."""
    encabezados = ["nombre", "fecha", "hora", "zona_intentada"]
    crear_archivo_csv(RUTA_INTENTOS_FALLIDOS, encabezados)
    
    with open(RUTA_INTENTOS_FALLIDOS, "a", newline='', encoding='utf-8') as f:
        csv.writer(f).writerow([nombre, datetime.now().strftime("%Y-%m-%d"), 
                                datetime.now().strftime("%H:%M:%S"), zona])
    
    print(f"[INTENTO FALLIDO] {nombre} intento ingresar a {zona}")


# ============================================================
# REPORTES
# ============================================================
def calcular_tiempo_trabajado(hora_entrada, hora_salida):
    """Calcula el tiempo trabajado entre entrada y salida."""
    if not hora_entrada or not hora_salida:
        return "00:00:00"
    
    try:
        diff = datetime.strptime(hora_salida, "%H:%M:%S") - datetime.strptime(hora_entrada, "%H:%M:%S")
        horas, resto = divmod(diff.seconds, 3600)
        minutos, segundos = divmod(resto, 60)
        return f"{horas:02}:{minutos:02}:{segundos:02}"
    except:
        return "00:00:00"


def generar_reportes():
    """Genera los reportes de horas trabajadas y empleados ausentes."""
    if not os.path.exists(RUTA_ASISTENCIA):
        print("[ADVERTENCIA] No hay registros de asistencia para generar reportes.")
        return
    
    # Generar reporte de tiempo trabajado
    registros = leer_csv(RUTA_ASISTENCIA)
    
    for registro in registros:
        registro['tiempo_trabajado'] = calcular_tiempo_trabajado(
            registro.get('hora_entrada'), registro.get('hora_salida'))
    
    if registros:
        guardar_csv(RUTA_TIEMPO_TRABAJADO, registros, list(registros[0].keys()))
        print("[OK] Reporte de horas trabajadas generado correctamente.")
    
    # Generar reporte de ausentes
    hora_actual = datetime.now().time()
    
    # Solo generar reporte de ausentes si ya paso la hora limite
    if hora_actual < HORA_LIMITE_AUSENCIA:
        print(f"[INFO] El reporte de ausentes se genera despues de las {HORA_LIMITE_AUSENCIA.strftime('%H:%M:%S')}")
        print(f"[INFO] Hora actual: {hora_actual.strftime('%H:%M:%S')}")
        return
    
    if not os.path.exists(RUTA_BASE_EMPLEADOS):
        print("[ADVERTENCIA] No se puede generar reporte de ausentes sin empleados registrados.")
        return
    
    empleados = cargar_empleados()
    fecha_actual = datetime.now().strftime("%Y-%m-%d")
    
    # Obtener empleados que SI asistieron hoy
    empleados_presentes = set()
    for registro in registros:
        if registro['fecha'] == fecha_actual:
            empleados_presentes.add(registro['nombre'])
    
    # Identificar ausentes
    ausentes = []
    for empleado in empleados:
        nombre = empleado['nombre'].upper()
        if nombre not in empleados_presentes:
            zonas_autorizadas = empleado.get('zonas_autorizadas', '').split(';')
            # Crear un registro por cada zona autorizada
            for zona in zonas_autorizadas:
                if zona.strip():  # Ignorar zonas vacias
                    ausentes.append({
                        'nombre': nombre,
                        'zona': zona.strip(),
                        'fecha': fecha_actual
                    })
    
    # Guardar reporte de ausentes
    if ausentes:
        encabezados = ['nombre', 'zona', 'fecha']
        guardar_csv(RUTA_AUSENTES, ausentes, encabezados)
        print(f"[OK] Reporte de ausentes generado correctamente. Total ausentes: {len(set(a['nombre'] for a in ausentes))}")
    else:
        print("[INFO] No hay empleados ausentes hoy.")


# ============================================================
# REGISTRO DE EMPLEADOS
# ============================================================
def capturar_foto_empleado():
    """Captura una foto del empleado usando la camara."""
    camara = cv2.VideoCapture(0)
    
    if not camara.isOpened():
        print("[ERROR] No se pudo acceder a la camara")
        return None
    
    print("\n[CAMARA] Presione 'c' para CAPTURAR - 'q' para CANCELAR\n")
    foto_capturada = None
    
    while True:
        exito, frame = camara.read()
        if not exito:
            break
        
        frame_limpio = frame.copy()
        frame_chico = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        frame_rgb = cv2.cvtColor(frame_chico, cv2.COLOR_BGR2RGB)
        ubicaciones = face_recognition.face_locations(frame_rgb)
        
        # Dibujar rectangulos
        frame_visual = frame.copy()
        for y1, x2, y2, x1 in ubicaciones:
            y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4
            cv2.rectangle(frame_visual, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        # Mostrar informacion en pantalla
        cv2.putText(frame_visual, f"Rostros detectados: {len(ubicaciones)}", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame_visual, "Presione 'c' para CAPTURAR - 'q' para CANCELAR", 
                    (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        cv2.imshow("Captura de Foto", frame_visual)
        
        tecla = cv2.waitKey(1) & 0xFF
        
        if tecla == ord('c'):
            if len(ubicaciones) == 1:
                foto_capturada = frame_limpio
                print("[OK] Foto capturada correctamente")
                break
            elif len(ubicaciones) == 0:
                print("[ADVERTENCIA] No se detecto ningun rostro. Intente nuevamente.")
            else:
                print(f"[ADVERTENCIA] Se detectaron {len(ubicaciones)} rostros. Debe haber solo UNO.")
        elif tecla == ord('q'):
            print("[CANCELADO] Captura cancelada")
            break
    
    camara.release()
    cv2.destroyAllWindows()
    return foto_capturada


def validar_foto_empleado(foto):
    """Valida que la foto contenga un rostro codificable."""
    if foto is None:
        return False
    
    foto_rgb = cv2.cvtColor(foto, cv2.COLOR_BGR2RGB)
    codificaciones = face_recognition.face_encodings(foto_rgb)
    
    if not codificaciones:
        print("[ERROR] No se pudo codificar el rostro en la foto")
        return False
    
    print("[OK] Rostro detectado y codificado correctamente")
    return True


def seleccionar_opcion(opciones, titulo):
    """Funcion generica para seleccionar de una lista."""
    print(f"\n--- {titulo} ---")
    for i, opcion in enumerate(opciones, 1):
        print(f"{i}. {opcion}")
    
    while True:
        try:
            opcion = input(f"\nSeleccione {titulo.lower()} (numero): ").strip()
            indice = int(opcion) - 1
            if 0 <= indice < len(opciones):
                print(f"[OK] {titulo} seleccionado: {opciones[indice]}")
                return opciones[indice]
            print("[ERROR] Opcion invalida. Intente nuevamente.")
        except ValueError:
            print("[ERROR] Debe ingresar un numero.")


def seleccionar_zonas_multiples(zonas):
    """Permite seleccionar multiples zonas."""
    print("\n--- SELECCIONAR ZONAS AUTORIZADAS ---")
    for i, zona in enumerate(zonas, 1):
        print(f"{i}. {zona}")
    
    print("\nIngrese los numeros separados por comas (ej: 1,3,5)")
    
    while True:
        opcion = input("\nZona(s): ").strip()
        if not opcion:
            print("[ERROR] Debe seleccionar al menos una zona.")
            continue
        
        try:
            if ',' in opcion:
                indices = [int(x.strip()) - 1 for x in opcion.split(',')]
                zonas_sel = [zonas[i] for i in indices if 0 <= i < len(zonas)]
                if zonas_sel:
                    zonas_str = ';'.join(set(zonas_sel))
                    print(f"\n[OK] Zonas autorizadas: {zonas_str}")
                    return zonas_str
            else:
                indice = int(opcion) - 1
                if 0 <= indice < len(zonas):
                    print(f"\n[OK] Zonas autorizadas: {zonas[indice]}")
                    return zonas[indice]
            print("[ERROR] Opcion invalida.")
        except (ValueError, IndexError):
            print("[ERROR] Formato invalido.")


def registrar_nuevo_empleado():
    """Registra un nuevo empleado en el sistema."""
    print("\n" + "="*60)
    print("REGISTRAR NUEVO EMPLEADO")
    print("="*60 + "\n")
    
    # Seleccionar datos
    departamento = seleccionar_opcion(list(ESTRUCTURA_FABRICA.keys()), "DEPARTAMENTO")
    rol = seleccionar_opcion(ESTRUCTURA_FABRICA[departamento]["roles"], "ROL")
    zonas = seleccionar_zonas_multiples(ESTRUCTURA_FABRICA[departamento]["zonas"])
    
    nombre = input("\nIngrese nombre completo: ").strip()
    if not nombre:
        print("[ERROR] El nombre no puede estar vacio")
        return False
    
    print("\n[INFO] Datos ingresados:")
    print(f"  - Nombre: {nombre.upper()}")
    print(f"  - Departamento: {departamento}")
    print(f"  - Rol: {rol}")
    print(f"  - Zonas: {zonas}")
    print("\n[ADVERTENCIA] Si cancela la captura de foto, todos estos datos se descartaran")
    
    # Capturar y validar foto
    print("\n[CAMARA] Preparando camara para captura...")
    foto = capturar_foto_empleado()
    
    if foto is None:
        print("[CANCELADO] Captura cancelada. No se guardaron los datos del empleado.")
        return False
    
    if not validar_foto_empleado(foto):
        print("[ERROR] La foto no es valida. No se guardaron los datos del empleado.")
        return False
    
    # Guardar imagen
    apellido = nombre.strip().split()[-1].lower()
    apellido = ''.join(c for c in apellido if c.isalnum())
    nombre_archivo = f"{apellido}.jpg"
    os.makedirs(RUTA_FOTOS_EMPLEADOS, exist_ok=True)
    ruta_completa = os.path.join(RUTA_FOTOS_EMPLEADOS, nombre_archivo)
    cv2.imwrite(ruta_completa, foto)
    
    # Agregar al CSV
    encabezados = ["departamento", "rol", "nombre", "imagen", "zonas_autorizadas"]
    crear_archivo_csv(RUTA_BASE_EMPLEADOS, encabezados)
    
    with open(RUTA_BASE_EMPLEADOS, 'a', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow([departamento, rol, nombre, ruta_completa, zonas])
    
    # Resumen
    print("\n" + "="*60)
    print("[OK] EMPLEADO REGISTRADO EXITOSAMENTE")
    print("="*60)
    print(f"Nombre: {nombre.upper()}")
    print(f"Departamento: {departamento}")
    print(f"Rol: {rol}")
    print(f"Zonas: {zonas}")
    print(f"Foto: {ruta_completa}")
    print("="*60 + "\n")
    
    return True


# ============================================================
# RECONOCIMIENTO FACIAL
# ============================================================
def procesar_reconocimiento(codificaciones_conocidas, nombres, zonas_autorizadas, es_entrada):
    """Procesa el reconocimiento facial para entrada o salida."""
    camara = cv2.VideoCapture(0)
    
    if not camara.isOpened():
        print("[ERROR] No se pudo acceder a la camara")
        return
    
    tipo = "ENTRADA" if es_entrada else "SALIDA"
    print(f"\n[CAMARA] Registrando {tipo} - Zona: {ZONA_ACTUAL}\n")
    
    while True:
        exito, frame = camara.read()
        if not exito:
            break
        
        # Detectar rostros
        frame_chico = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        frame_rgb = cv2.cvtColor(frame_chico, cv2.COLOR_BGR2RGB)
        ubicaciones = face_recognition.face_locations(frame_rgb)
        codificaciones = face_recognition.face_encodings(frame_rgb, ubicaciones)
        
        puede_confirmar = False
        empleado_detectado = None
        es_no_autorizado = False  # Nueva bandera para identificar acceso no autorizado
        
        # Mensaje por defecto cuando no hay rostros detectados
        if len(ubicaciones) == 0:
            mensaje = "No se detecta ningun rostro - Presione 'q' para CANCELAR"
        else:
            mensaje = "Presione 'q' para CANCELAR"
        
        for cod_rostro, ubicacion in zip(codificaciones, ubicaciones):
            coincidencias = face_recognition.compare_faces(codificaciones_conocidas, cod_rostro)
            distancias = face_recognition.face_distance(codificaciones_conocidas, cod_rostro)
            indice = np.argmin(distancias)
            
            if coincidencias[indice]:
                nombre = nombres[indice]
                zonas_perm = zonas_autorizadas[indice]
                empleado_detectado = nombre
                
                # Verificar permisos
                zona_autorizada = ZONA_ACTUAL in zonas_perm
                fecha_actual = datetime.now().strftime("%Y-%m-%d")
                registros = leer_csv(RUTA_ASISTENCIA)
                
                tiene_entrada = any(r['nombre'] == nombre and r['zona'] == ZONA_ACTUAL and 
                                   r['fecha'] == fecha_actual and not r['hora_salida'] 
                                   for r in registros)
                
                if es_entrada:
                    if tiene_entrada:
                        # Ya tiene entrada - NO es un intento fallido de acceso
                        color, nombre_display = (0, 0, 255), f"{nombre} - YA TIENE ENTRADA"
                        mensaje = "Presione 'q' para SALIR"
                        es_no_autorizado = False
                    elif zona_autorizada:
                        # Autorizado - puede registrar entrada
                        color, nombre_display = (0, 255, 0), nombre
                        mensaje = "Presione 'c' para CONFIRMAR - 'q' para CANCELAR"
                        puede_confirmar = True
                        es_no_autorizado = False
                    else:
                        # NO autorizado para esta zona - SI es intento fallido
                        color, nombre_display = (0, 0, 255), f"{nombre} - NO AUTORIZADO"
                        mensaje = "Presione 'q' para SALIR"
                        es_no_autorizado = True
                else:  # Salida
                    if not zona_autorizada:
                        # NO autorizado para esta zona - SI es intento fallido
                        color, nombre_display = (0, 0, 255), f"{nombre} - ZONA NO AUTORIZADA"
                        mensaje = "Presione 'q' para SALIR"
                        es_no_autorizado = True
                    elif tiene_entrada:
                        # Tiene entrada - puede registrar salida
                        color, nombre_display = (0, 255, 0), nombre
                        mensaje = "Presione 'c' para CONFIRMAR - 'q' para CANCELAR"
                        puede_confirmar = True
                        es_no_autorizado = False
                    else:
                        # Sin entrada - NO es un intento fallido de acceso
                        color, nombre_display = (0, 0, 255), f"{nombre} - SIN ENTRADA HOY"
                        mensaje = "Presione 'q' para SALIR"
                        es_no_autorizado = False
            else:
                # Persona desconocida detectada - SI es intento fallido
                color, nombre_display = (0, 0, 255), "DESCONOCIDO"
                mensaje = "Persona desconocida - Presione 'q' para SALIR"
                empleado_detectado = "DESCONOCIDO"
                es_no_autorizado = True
            
            # Dibujar rectangulo
            y1, x2, y2, x1 = ubicacion
            y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.rectangle(frame, (x1, y2-35), (x2, y2), color, cv2.FILLED)
            cv2.putText(frame, nombre_display, (x1+6, y2-6),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        cv2.putText(frame, mensaje, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.imshow(f"Registrar {tipo}", frame)
        
        tecla = cv2.waitKey(1) & 0xFF
        
        if tecla == ord('c') and puede_confirmar and empleado_detectado:
            registrar_asistencia(empleado_detectado, ZONA_ACTUAL)
            break
        elif tecla == ord('q'):
            # Solo registrar intento fallido si es un problema de autorizacion
            if empleado_detectado and es_no_autorizado:
                registrar_intento_fallido(empleado_detectado, ZONA_ACTUAL)
            print("[CANCELADO] Registro cancelado")
            break
    
    camara.release()
    cv2.destroyAllWindows()
    print()


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================
def mostrar_menu():
    """Muestra el menu principal del sistema."""
    print("\n" + "="*60)
    print("SISTEMA DE RECONOCIMIENTO FACIAL EMPRESARIAL")
    print("="*60)
    print(f"[ZONA ACTUAL] {ZONA_ACTUAL}")
    print("="*60)
    print("1. Registrar entrada")
    print("2. Registrar salida")
    print("3. Cambiar zona")
    print("4. Registrar nuevo empleado")
    print("5. Generar reportes (horas trabajadas y ausentes)")
    print("6. Salir")
    print("="*60)


def main():
    """Funcion principal del programa."""
    codificaciones_conocidas, nombres, zonas_autorizadas = [], [], []
    sistema_iniciado = False
    
    while True:
        mostrar_menu()
        opcion = input("\nSeleccione una opcion: ").strip()
        
        if opcion in ["1", "2"]:
            if not sistema_iniciado:
                print("\n[CARGANDO] Iniciando sistema...")
                empleados = cargar_empleados()
                
                if not empleados:
                    print("[ERROR] No se pudieron cargar empleados.")
                    continue
                
                imagenes, nombres, zonas_autorizadas = preparar_datos_empleados(empleados)
                
                if not imagenes:
                    print("[ERROR] No se cargaron imagenes validas.")
                    continue
                
                print("[PROCESANDO] Codificando rostros...")
                codificaciones_conocidas = codificar_rostros(imagenes)
                print(f"[OK] {len(codificaciones_conocidas)} rostros codificados")
                sistema_iniciado = True
            
            procesar_reconocimiento(codificaciones_conocidas, nombres, zonas_autorizadas, opcion == "1")
            
        elif opcion == "3":
            seleccionar_zona_menu()
            input("\nPresione Enter para continuar...")
            
        elif opcion == "4":
            if registrar_nuevo_empleado():
                print("[ACTUALIZANDO] Recargando sistema con nuevo empleado...")
                empleados = cargar_empleados()
                imagenes, nombres, zonas_autorizadas = preparar_datos_empleados(empleados)
                codificaciones_conocidas = codificar_rostros(imagenes)
                sistema_iniciado = True
                print("[OK] Sistema actualizado correctamente")
            input("\nPresione Enter para continuar...")
        
        elif opcion == "5":
            print("\n[REPORTES] Generando reportes...")
            generar_reportes()
            input("\nPresione Enter para continuar...")
        
        elif opcion == "6":
            print("\n[OK] Cerrando sistema...")
            print("Hasta luego!\n")
            break
        
        else:
            print("\n[ERROR] Opcion invalida. Intente nuevamente.")
            input("\nPresione Enter para continuar...")


if __name__ == "__main__":
    main()