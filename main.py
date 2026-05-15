import flet as ft
import sqlite3
import os
import signal
import sys
from alumnos import agregar_alumno, listar_alumnos, modificar_alumno, eliminar_alumno, crear_tabla

def main(page: ft.Page):
    # Cimientos de la página
    page.title = "SiGesA 2026 - INSTITUTO DR. FACUNDO DE ZUVIRIA N° 8.037"
    page.window_width = 1100
    page.window_height = 850
    page.bgcolor = "#94D2F4"
    
    # Conexión a la base de datos
    conexion = sqlite3.connect("gestion_alumnos.db", check_same_thread=False)
    crear_tabla(conexion)

    panel_derecho = ft.Column(expand=True, scroll="auto", spacing=15)

    def aviso(texto):
        def cerrar(e):
            page.dialog.open = False
            page.update()
        page.dialog = ft.AlertDialog(title=ft.Text(texto), actions=[ft.TextButton("Ok", on_click=cerrar)])
        page.dialog.open = True
        page.update()

    def limpiar_panel(e=None):
        panel_derecho.controls.clear()
        panel_derecho.controls.append(ft.Container(content=ft.Text("MENÚ DE ADMINISTRACIÓN DE ALUMNOS", weight=ft.FontWeight.BOLD, color=ft.Colors.BLACK), padding=50))
        page.update()

    def buscar_alumno_db(dni_v):
        cursor = conexion.cursor()
        # CAST asegura que la búsqueda sea exitosa sin importar si es número o texto
        cursor.execute("SELECT * FROM alumnos WHERE CAST(dni AS TEXT) = ?", (str(dni_v).strip(),))
        return cursor.fetchone()

    # --- 1. ALTA DE ALUMNO ---
    def vista_alta(e):
        panel_derecho.controls.clear()
        dni = ft.TextField(label="DNI", width=300)
        campos = ft.Column(visible=False, controls=[
            ft.TextField(label="Nombre"), ft.TextField(label="Apellido"),
            ft.TextField(label="Nacimiento (DD/MM/AAAA)"), ft.TextField(label="Dirección"),
            ft.TextField(label="Teléfono"), ft.TextField(label="Email")
        ])
        btn_g = ft.ElevatedButton("GUARDAR REGISTRO", visible=False, on_click=lambda _: [
            agregar_alumno(conexion, dni.value, campos.controls[0].value, campos.controls[1].value, 
                           campos.controls[2].value, campos.controls[3].value, 
                           campos.controls[4].value, campos.controls[5].value),
            aviso("ALUMNO REGISTRADO CORRECTAMENTE"), limpiar_panel()
        ])
        def verificar(e):
            if not dni.value: return
            if buscar_alumno_db(dni.value): aviso("Este DNI ya existe.")
            else:
                campos.visible = btn_g.visible = True; dni.disabled = True; page.update()
        
        panel_derecho.controls.extend([
            ft.Text("ALTA DE ALUMNO", size=25, weight="bold"), 
            ft.Row([dni, ft.ElevatedButton("VERIFICAR DNI", on_click=verificar)]),
            campos, ft.Row([btn_g, ft.TextButton("CANCELAR", on_click=limpiar_panel)])
        ])
        page.update()

    # --- 2. MODIFICAR ALUMNO ---
    def vista_modificar(e):
        panel_derecho.controls.clear()
        dni_m = ft.TextField(label="DNI A BUSCAR PARA MODIFICAR", width=300)
        def cargar(e):
            res = buscar_alumno_db(dni_m.value)
            if not res: return aviso("NO SE ENCONTRÓ EL ALUMNO.")
            # ÍNDICES CORREGIDOS: 0:dni, 1:nom, 2:ape, 3:nac, 4:dir, 5:tel, 6:email
            n = ft.TextField(label="Nombre", value=str(res[2]))
            a = ft.TextField(label="Apellido", value=str(res[3]))
            na = ft.TextField(label="Nacimiento", value=str(res[4]))
            d = ft.TextField(label="Dirección", value=str(res[5]))
            t = ft.TextField(label="Teléfono", value=str(res[6]))
            em = ft.TextField(label="Email", value=str(res[7]))
            
            def update(e):
                modificar_alumno(conexion, res[0], n.value, a.value, na.value, d.value, t.value, em.value)
                aviso("DATOS ACTUALIZADOS"); limpiar_panel()
            
            panel_derecho.controls.clear()
            panel_derecho.controls.extend([
                ft.Text(f"EDITANDO DNI: {res[1]}", size=20, weight="bold"), n, a, na, d, t, em,
                ft.Row([ft.ElevatedButton("GUARDAR CAMBIOS", on_click=update), ft.TextButton("CANCELAR", on_click=limpiar_panel)])
            ])
            page.update()
        panel_derecho.controls.extend([
            ft.Text("MODIFICAR ALUMNO", size=25, weight="bold"), dni_m, 
            ft.Row([ft.ElevatedButton("BUSCAR ALUMNO", on_click=cargar), ft.TextButton("CANCELAR", on_click=limpiar_panel)])
        ])
        page.update()

    # --- 3. ELIMINAR (7 CAMPOS VISIBLES) ---
    def vista_eliminar(e):
        panel_derecho.controls.clear()
        dni_e = ft.TextField(label="DNI PARA ELIMINAR", width=300)
        def confirmar_baja(e):
            res = buscar_alumno_db(dni_e.value)
            if not res: return aviso("ALUMNO NO ENCONTRADO")
            panel_derecho.controls.clear()
            panel_derecho.controls.extend([
                ft.Text("¿CONFIRMA ELIMINAR ESTE REGISTRO?", color="red", size=22, weight="bold"),
                ft.Container(padding=20, bgcolor="#87DBF0", border_radius=10, content=ft.Column([
                    ft.Text(f"DNI: {res[1]}", weight="bold"),
                    ft.Text(f"NOMBRE: {res[2]} {res[3]}"),
                    ft.Text(f"NACIMIENTO: {res[4]}"),
                    ft.Text(f"DIRECCIÓN: {res[5]}"),
                    ft.Text(f"TELÉFONO: {res[6]}"),
                    ft.Text(f"EMAIL: {res[7]}")
                ])),
                ft.Row([
                    ft.ElevatedButton("ELIMINAR AHORA", bgcolor="red", color="white", 
                                     on_click=lambda _: [eliminar_alumno(conexion, res[0]), aviso("Eliminado"), limpiar_panel()]),
                    ft.TextButton("CANCELAR", on_click=limpiar_panel)
                ])
            ])
            page.update()
        panel_derecho.controls.extend([
            ft.Text("ELIMINAR ALUMNO", size=25, weight="bold"), dni_e, 
            ft.Row([ft.ElevatedButton("BUSCAR", on_click=confirmar_baja), ft.TextButton("CANCELAR", on_click=limpiar_panel)])
        ])
        page.update()

    # --- 4. LISTADO COMPLETO ---
    def vista_listar(e):
        panel_derecho.controls.clear()
        datos = listar_alumnos(conexion)
        panel_derecho.controls.append(ft.Text("LISTADO GENERAL DE ALUMNOS", size=25, weight="bold"))
        for a in datos:
            panel_derecho.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Text(f"{a[1]} {a[2]}", weight="bold", size=16, color="blue"),
                        ft.Text(f"DNI: {a[0]} | Nac: {a[3]}", size=13),
                        ft.Text(f"Tel: {a[5]} | Dir: {a[4]}", size=13),
                        ft.Text(f"Email: {a[6]}", size=12, italic=True)
                    ]),
                    padding=15, bgcolor="#74F4B4", border_radius=10
                )
            )
        panel_derecho.controls.append(ft.ElevatedButton("CERRAR LISTA", on_click=limpiar_panel))
        page.update()

    # --- SALIDA SEGURA (ELIMINA EL CUELGUE) ---
    def salir_total(e):
        try:
            conexion.close()
            
            print(f"CONEXION CERRADA CORRECTAMENTE: {err}")
        except Exception as err:
            print(f"ERROR AL CERRAR LA CONEXION: {err}")
            #pass
        sys.exit(0)

    # Menú Lateral con todas las opciones
    menu = ft.Container(width=230, bgcolor="#EE6868", padding=20, content=ft.Column([
        ft.Text("SiGesA 2026", size=28, weight="bold", color="black"),
        ft.Divider(),
        ft.TextButton("AGREGAR ALUMNO", on_click=vista_alta),
        ft.TextButton("MODIFICAR ALUMNO", on_click=vista_modificar),
        ft.TextButton("LISTAR ALUMNOS", on_click=vista_listar),
        ft.TextButton("ELIMINAR ALUMNO", on_click=vista_eliminar),
        ft.Container(height=300),
        ft.ElevatedButton("SALIR", on_click=salir_total, bgcolor="blue", color="black", width=200)
    ]))

    page.add(ft.Row([menu, ft.VerticalDivider(width=1), panel_derecho], expand=True))
    limpiar_panel()

if __name__ == "__main__":
    ft.app(target=main)