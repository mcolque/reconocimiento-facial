import tkinter as tk
from tkinter import messagebox
import threading
import sys
import os


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend import main

# ============================================================
# CENTRAR VENTANAS
# ============================================================
def centrar_ventana(ventana, ancho, alto):
    """Centrar ventana en la pantalla"""
    ventana.update_idletasks()
    pantalla_ancho = ventana.winfo_screenwidth()
    pantalla_alto = ventana.winfo_screenheight()
    x = (pantalla_ancho // 2) - (ancho // 2)
    y = (pantalla_alto // 2) - (alto // 2)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")



# ============================================================
# FUNCIONES DE INTERFAZ
# ============================================================

def ejecutar_reconocimiento(es_entrada):
    """Lanza el reconocimiento facial (entrada o salida) en un hilo separado."""
    def tarea():
        try:
            if not main.ZONA_ACTUAL:
                messagebox.showwarning("Zona no seleccionada", "Seleccione una zona antes de continuar.")
                return

            empleados = main.cargar_empleados()
            if not empleados:
                messagebox.showerror("Error", "No se pudieron cargar empleados.")
                return

            imagenes, nombres, zonas = main.preparar_datos_empleados(empleados)
            if not imagenes:
                messagebox.showerror("Error", "No se cargaron imágenes válidas.")
                return

            codificaciones = main.codificar_rostros(imagenes)
            if not codificaciones:
                messagebox.showerror("Error", "No se pudieron codificar rostros.")
                return

            main.procesar_reconocimiento(codificaciones, nombres, zonas, es_entrada)

        except Exception as e:
            messagebox.showerror("Error inesperado", str(e))

    threading.Thread(target=tarea).start()


def cambiar_zona():
    ventana_zona = tk.Toplevel(root)
    ventana_zona.title("Seleccionar Zona")
    centrar_ventana(ventana_zona, 300, 300)

    tk.Label(ventana_zona, text="Seleccione una zona:").pack(pady=10)
    lista_zonas = tk.Listbox(ventana_zona)
    for zona in main.ZONAS_DISPONIBLES:
        lista_zonas.insert(tk.END, zona)
    lista_zonas.pack(pady=10, fill=tk.BOTH, expand=True)

    frame_botones = tk.Frame(ventana_zona)
    frame_botones.pack(pady=10)

    tk.Button(frame_botones, text="Seleccionar", command=lambda: [main.cambiar_zona_actual(lista_zonas.get(lista_zonas.curselection())),
                                                                  lbl_zona.config(text=f"Zona actual: {main.ZONA_ACTUAL}"),
                                                                  ventana_zona.destroy()]).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_botones, text="Cancelar", command=ventana_zona.destroy).pack(side=tk.LEFT, padx=5)

    


def registrar_empleado():
    """Registrar nuevo empleado desde la interfaz Tkinter sin salir de la GUI."""
    def registrar_empleado_gui():
        empleado_data = {}
        ventanas_abiertas = []

        def cancelar_registro():
            """Cancelar todo el registro y cerrar todas las ventanas abiertas."""
            for v in ventanas_abiertas:
                try:
                    v.destroy()
                except:
                    pass
            tk.messagebox.showinfo("Cancelado", "Registro de empleado cancelado.")

        def seleccionar_departamento():
            ventana_departamento = tk.Toplevel(root)
            ventanas_abiertas.append(ventana_departamento)
            ventana_departamento.title("Departamento")
            centrar_ventana(ventana_departamento, 300, 300)

            tk.Label(ventana_departamento, text="Seleccione un Departamento:").pack(pady=10)
            lista_departamentos = tk.Listbox(ventana_departamento)
            for dep in main.ESTRUCTURA_FABRICA.keys():
                lista_departamentos.insert(tk.END, dep)
            lista_departamentos.pack(pady=10, fill=tk.BOTH, expand=True)

            frame_botones = tk.Frame(ventana_departamento)
            frame_botones.pack(pady=10)
            
            tk.Button(frame_botones, text="Seleccionar", command=lambda: confirmar_departamento()).pack(side=tk.LEFT, padx=5)
            tk.Button(frame_botones, text="Cancelar", command=cancelar_registro).pack(side=tk.LEFT, padx=5)

            def confirmar_departamento():
                try:
                    dep = lista_departamentos.get(lista_departamentos.curselection())
                    empleado_data['departamento'] = dep
                    ventana_departamento.destroy()
                    seleccionar_rol(dep)
                except:
                    tk.messagebox.showerror("Error", "Debe seleccionar un departamento.")

        def seleccionar_rol(departamento):
            ventana_rol = tk.Toplevel(root)
            ventanas_abiertas.append(ventana_rol)
            ventana_rol.title("Rol")
            centrar_ventana(ventana_rol, 300, 300)


            tk.Label(ventana_rol, text="Seleccione un Rol:").pack(pady=10)
            lista_roles = tk.Listbox(ventana_rol)
            for rol in main.ESTRUCTURA_FABRICA[departamento]["roles"]:
                lista_roles.insert(tk.END, rol)
            lista_roles.pack(pady=10)

            frame_botones = tk.Frame(ventana_rol)
            frame_botones.pack(pady=10)

            tk.Button(frame_botones, text="Volver", command=lambda: [ventana_rol.destroy(), seleccionar_departamento()]).pack(side=tk.LEFT, padx=5)
            tk.Button(frame_botones, text="Seleccionar", command=lambda: confirmar_rol()).pack(side=tk.LEFT, padx=5)
            tk.Button(frame_botones, text="Cancelar", command=cancelar_registro).pack(side=tk.LEFT, padx=5)

            def confirmar_rol():
                try:
                    seleccionado = lista_roles.get(lista_roles.curselection())
                    empleado_data['rol'] = seleccionado
                    ventana_rol.destroy()
                    seleccionar_zonas(departamento)
                except:
                    tk.messagebox.showerror("Error", "Debe seleccionar un rol.")

        def seleccionar_zonas(departamento):
            ventana_zonas = tk.Toplevel(root)
            ventanas_abiertas.append(ventana_zonas)
            ventana_zonas.title("Zonas")
            centrar_ventana(ventana_zonas, 300, 300)


            tk.Label(ventana_zonas, text="Seleccione una o más de una zona:").pack(pady=10)
            lista_zonas = tk.Listbox(ventana_zonas, selectmode=tk.MULTIPLE)
            for z in main.ESTRUCTURA_FABRICA[departamento]["zonas"]:
                lista_zonas.insert(tk.END, z)
            lista_zonas.pack(pady=10, fill=tk.BOTH, expand=True)

            frame_botones = tk.Frame(ventana_zonas)
            frame_botones.pack(pady=10)

            tk.Button(frame_botones, text="Volver", command=lambda: [ventana_zonas.destroy(), seleccionar_rol(departamento)]).pack(side=tk.LEFT, padx=5)
            tk.Button(frame_botones, text="Seleccionar", command=lambda: confirmar_zonas()).pack(side=tk.LEFT, padx=5)
            tk.Button(frame_botones, text="Cancelar", command=cancelar_registro).pack(side=tk.LEFT, padx=5)

            def confirmar_zonas():
                seleccion = [lista_zonas.get(i) for i in lista_zonas.curselection()]
                if not seleccion:
                    tk.messagebox.showerror("Error", "Debe seleccionar al menos una zona.")
                    return
                empleado_data['zonas'] = ';'.join(seleccion)
                ventana_zonas.destroy()
                ingresar_nombre()

        def ingresar_nombre():
            ventana_nombre = tk.Toplevel(root)
            ventanas_abiertas.append(ventana_nombre)
            ventana_nombre.title("Nombre")
            ventana_nombre.geometry("300x300")
            centrar_ventana(ventana_nombre, 300, 300)

            tk.Label(ventana_nombre, text="Ingrese nombre completo del empleado:").pack(pady=10)
            entrada_nombre = tk.Entry(ventana_nombre, width=40)
            entrada_nombre.pack(pady=5)

            frame_botones = tk.Frame(ventana_nombre)
            frame_botones.pack(pady=10)

            tk.Button(frame_botones, text="Volver", command=lambda: [ventana_nombre.destroy(), seleccionar_zonas(empleado_data['departamento'])]).pack(side=tk.LEFT, padx=5)
            tk.Button(frame_botones, text="Confirmar", command=lambda: confirmar_nombre()).pack(side=tk.LEFT, padx=5)
            tk.Button(frame_botones, text="Cancelar", command=cancelar_registro).pack(side=tk.LEFT, padx=5)

            def confirmar_nombre():
                nombre = entrada_nombre.get().strip()
                if not nombre:
                    tk.messagebox.showerror("Error", "El nombre no puede estar vacío.")
                    return
                empleado_data['nombre'] = nombre
                ventana_nombre.destroy()
                capturar_foto()

        def capturar_foto():
            tk.messagebox.showinfo("Foto", "Se abrirá la cámara para capturar la foto.\nPresione 'c' para capturar - 'q' para cancelar.")
            foto = main.capturar_foto_empleado()
            if foto is None:
                tk.messagebox.showwarning("Cancelado", "No se capturó ninguna foto. Registro cancelado.")
                return
            if not main.validar_foto_empleado(foto):
                tk.messagebox.showerror("Error", "La foto no es válida. Registro cancelado.")
                return

            apellido = empleado_data['nombre'].strip().split()[-1].lower()
            apellido = ''.join(c for c in apellido if c.isalnum())
            nombre_archivo = f"{apellido}.jpg"
            os.makedirs(main.RUTA_FOTOS_EMPLEADOS, exist_ok=True)
            ruta_completa = os.path.join(main.RUTA_FOTOS_EMPLEADOS, nombre_archivo)
            import cv2
            cv2.imwrite(ruta_completa, foto)
            empleado_data['imagen'] = ruta_completa

            encabezados = ["departamento", "rol", "nombre", "imagen", "zonas_autorizadas"]
            main.crear_archivo_csv(main.RUTA_BASE_EMPLEADOS, encabezados)
            import csv
            with open(main.RUTA_BASE_EMPLEADOS, 'a', newline='', encoding='utf-8') as f:
                csv.writer(f).writerow([empleado_data['departamento'], empleado_data['rol'], empleado_data['nombre'],
                                        empleado_data['imagen'], empleado_data['zonas']])
            tk.messagebox.showinfo("Éxito", f"Empleado {empleado_data['nombre']} registrado correctamente.")

        seleccionar_departamento()

    import threading
    threading.Thread(target=registrar_empleado_gui).start()





def generar_reporte():
    """Genera el reporte de horas trabajadas."""
    main.generar_reportes()
    messagebox.showinfo("Reporte generado", "El reporte de horas trabajadas fue generado correctamente.")


def salir():
    """Cierra la aplicación."""
    if messagebox.askyesno("Salir", "¿Desea salir del sistema?"):
        root.destroy()


# ============================================================
# INTERFAZ PRINCIPAL
# ============================================================

root = tk.Tk()
root.title("FABRICA DE TEXTIL")
centrar_ventana(root, 500, 550)
root.resizable(False, False)

titulo = tk.Label(root, text="SISTEMA DE RECONOCIMIENTO FACIAL", font=("Arial", 14, "bold"))
titulo.pack(pady=20)

lbl_zona = tk.Label(root, text=f"Zona actual: {main.ZONA_ACTUAL}", font=("Arial", 11))
lbl_zona.pack(pady=10)

frame_botones = tk.Frame(root)
frame_botones.pack(pady=20)

btn_entrada = tk.Button(frame_botones, text="Registrar ENTRADA", width=25, height=2, bg="#81C784", font=("Arial", 10, "bold"),
                        command=lambda: ejecutar_reconocimiento(True))
btn_entrada.grid(row=0, column=0, padx=10, pady=10)

btn_salida = tk.Button(frame_botones, text="Registrar SALIDA", width=25, height=2, bg="#64B5F6", font=("Arial", 10, "bold"),
                       command=lambda: ejecutar_reconocimiento(False))
btn_salida.grid(row=1, column=0, padx=10, pady=10)

btn_zona = tk.Button(frame_botones, text="Cambiar ZONA", width=25, height=2, bg="#BA68C8", font=("Arial", 10, "bold"),
                     command=cambiar_zona)
btn_zona.grid(row=2, column=0, padx=10, pady=10)

btn_empleado = tk.Button(frame_botones, text="Registrar NUEVO EMPLEADO", width=25, height=2, bg="#FFD54F", font=("Arial", 10, "bold"),
                         command=registrar_empleado)
btn_empleado.grid(row=3, column=0, padx=10, pady=10)

btn_reporte = tk.Button(frame_botones, text="Generar REPORTES\n(horas trabajadas y ausentes)", width=25, height=2, bg="#FF8A65", font=("Arial", 10, "bold"),
                        command=generar_reporte)
btn_reporte.grid(row=4, column=0, padx=10, pady=10)

btn_salir = tk.Button(root, text="Salir del Sistema", width=20, height=2, bg="#C0392B", fg="white", font=("Arial", 10, "bold"),
                      command=salir)
btn_salir.pack(pady=20)

root.mainloop()
