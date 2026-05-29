import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

class VentanaAdmin:
    def __init__(self, id_usuario, ventana_login):
        self.id_usuario = id_usuario
        self.login = ventana_login
        
        self.root = tk.Toplevel()
        self.root.title("Panel de Control - Administrador (Soporte)")
        self.root.geometry("500x500")
        self.root.configure(bg="#2c3e50") 

        
        self.root.protocol("WM_DELETE_WINDOW", self.regresar_al_login)

        # Interfaz del Menú Principal
        self.main_frame = tk.Frame(self.root, bg="#2c3e50")
        self.main_frame.pack(expand=True)

        tk.Label(self.main_frame, text="MENÚ DE ADMINISTRACIÓN", 
                 font=("Arial", 16, "bold"), fg="white", bg="#2c3e50").pack(pady=20)

        
        tk.Button(self.main_frame, text="GESTIONAR EVENTOS", font=("Arial", 10, "bold"),
                  width=30, height=2, bg="#3498db", fg="white",
                  command=self.abrir_eventos).pack(pady=10)

       
        tk.Button(self.main_frame, text="GESTIONAR EMPLEADOS", font=("Arial", 10, "bold"),
                  width=30, height=2, bg="#2ecc71", fg="white",
                  command=self.abrir_empleados).pack(pady=10)

        
        tk.Button(self.main_frame, text="VER VENTAS TOTALES", font=("Arial", 10, "bold"),
                  width=30, height=2, bg="#f1c40f", fg="black",
                  command=self.abrir_ventas).pack(pady=10)

        # Botón: Salir
        tk.Button(self.main_frame, text="CERRAR SESIÓN", font=("Arial", 10),
                  width=15, bg="#e74c3c", fg="white",
                  command=self.regresar_al_login).pack(pady=30)

    # --- Función de Conexión---
    def conectar(self):
       
        return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    # --- MÓDULO DE EVENTOS ---
    def abrir_eventos(self):
        v_cart = tk.Toplevel(self.root)
        v_cart.title("Gestión de Cartelera y Eventos")
        v_cart.geometry("1100x700")
        v_cart.configure(bg="#2c3e50")

        
        self.mapa_recintos = {}
        self.mapa_artistas = {}

        # --- FORMULARIO DE REGISTRO ---
        f = tk.LabelFrame(v_cart, text=" Registrar Nuevo Evento / Película ", padx=15, pady=15, 
                         bg="#2c3e50", fg="white", font=("Arial", 10, "bold"))
        f.pack(pady=15, fill="x", padx=30)

        
        tk.Label(f, text="Nombre del Evento:", bg="#2c3e50", fg="white").grid(row=0, column=0, sticky="w", pady=5)
        e_nombre = tk.Entry(f, width=35); e_nombre.grid(row=0, column=1, padx=5)

        tk.Label(f, text="Fecha (AAAA-MM-DD):", bg="#2c3e50", fg="white").grid(row=0, column=2, sticky="w", pady=5)
        e_fecha = tk.Entry(f, width=25); e_fecha.grid(row=0, column=3, padx=5)

        
        tk.Label(f, text="Hora (HH:MM:SS):", bg="#2c3e50", fg="white").grid(row=1, column=0, sticky="w", pady=5)
        e_hora = tk.Entry(f, width=35); e_hora.grid(row=1, column=1, padx=5)

        tk.Label(f, text="Recinto / Sede:", bg="#2c3e50", fg="white").grid(row=1, column=2, sticky="w", pady=5)
        combo_recinto = ttk.Combobox(f, state="readonly", width=22)
        combo_recinto.grid(row=1, column=3, padx=5)

        
        tk.Label(f, text="Artista / Elenco:", bg="#2c3e50", fg="white").grid(row=2, column=0, sticky="w", pady=5)
        combo_artista = ttk.Combobox(f, state="readonly", width=32)
        combo_artista.grid(row=2, column=1, padx=5, sticky="w")


        # --- TABLA DE EVENTOS ---
        t_frame = tk.LabelFrame(v_cart, text=" Eventos en Cartelera ", padx=10, pady=10,
                                bg="#2c3e50", fg="white", font=("Arial", 10, "bold"))
        t_frame.pack(pady=10, fill="both", expand=True, padx=30)

        columnas = ("id", "nombre", "fecha", "hora", "recinto", "artista")
        tabla_ev = ttk.Treeview(t_frame, columns=columnas, show="headings")
        
        tabla_ev.heading("id", text="ID")
        tabla_ev.heading("nombre", text="Título del Evento / Película")
        tabla_ev.heading("fecha", text="Fecha")
        tabla_ev.heading("hora", text="Hora")
        tabla_ev.heading("recinto", text="Recinto")
        tabla_ev.heading("artista", text="Artista")

        tabla_ev.column("id", width=50, anchor="center")
        tabla_ev.column("nombre", width=250)
        tabla_ev.column("fecha", width=100, anchor="center")
        tabla_ev.column("hora", width=90, anchor="center")
        tabla_ev.column("recinto", width=180)
        tabla_ev.column("artista", width=180)

        scroll = ttk.Scrollbar(t_frame, orient="vertical", command=tabla_ev.yview)
        tabla_ev.configure(yscrollcommand=scroll.set)
        
        tabla_ev.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")


        # --- LÓGICA DE LLENADO ---
        def cargar_dropdowns():
            try:
                db = self.conectar()
                cur = db.cursor(dictionary=True)
                
                # Cargar Recintos
                cur.execute("SELECT id, nombre FROM recinto")
                recintos = cur.fetchall()
                self.mapa_recintos = {r['nombre']: r['id'] for r in recintos}
                combo_recinto['values'] = list(self.mapa_recintos.keys())
                
                # Cargar Artistas
                cur.execute("SELECT id, nombre FROM artista")
                artistas = cur.fetchall()
                self.mapa_artistas = {a['nombre']: a['id'] for a in artistas}
                combo_artista['values'] = list(self.mapa_artistas.keys())
                
                db.close()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudieron cargar catálogos: {e}")

        def cargar_tabla_eventos():
            for idx in tabla_ev.get_children():
                tabla_ev.delete(idx)
            
            try:
                db = self.conectar()
                cur = db.cursor(dictionary=True)
                
                query = """
                    SELECT e.id, e.nombre, e.fecha, e.hora, r.nombre AS recinto, a.nombre AS artista
                    FROM evento e
                    JOIN recinto r ON e.id_recinto = r.id
                    JOIN artista a ON e.id_artista = a.id
                    ORDER BY e.fecha ASC
                """
                cur.execute(query)
                for ev in cur.fetchall():
                    tabla_ev.insert("", "end", values=(
                        ev['id'], ev['nombre'], ev['fecha'], ev['hora'], ev['recinto'], ev['artista']
                    ))
                db.close()
            except Exception as e:
                messagebox.showerror("Error", f"Error al listar cartelera: {e}")


        # --- LÓGICA DE INSERT Y DELETE ---
        def guardar_evento():
           
            nom_recinto = combo_recinto.get()
            nom_artista = combo_artista.get()

            if not e_nombre.get() or not e_fecha.get() or not nom_recinto or not nom_artista:
                messagebox.showwarning("Campos incompletos", "Por favor llene todos los campos del formulario.")
                return

            id_recinto = self.mapa_recintos[nom_recinto]
            id_artista = self.mapa_artistas[nom_artista]

            try:
                db = self.conectar()
                cur = db.cursor()
                
                
                sql_ins = "INSERT INTO evento (nombre, fecha, hora, id_recinto, id_artista) VALUES (%s, %s, %s, %s, %s)"
                cur.execute(sql_ins, (e_nombre.get(), e_fecha.get(), e_hora.get(), id_recinto, id_artista))
                
                id_nuevo_evento = cur.lastrowid

                
                sql_asientos = """
                    INSERT INTO asiento_evento (id_evento, id_asiento, status)
                    SELECT %s, id, 'disponible' FROM asiento WHERE id_recinto = %s
                """
                cur.execute(sql_asientos, (id_nuevo_evento, id_recinto))
                
                db.commit()
                db.close()
                
                messagebox.showinfo("Éxito", f"'{e_nombre.get()}' añadido a la cartelera con sus asientos correspondientes.")
                
                
                e_nombre.delete(0, tk.END); e_fecha.delete(0, tk.END); e_hora.delete(0, tk.END)
                combo_recinto.set(""); combo_artista.set("")
                cargar_tabla_eventos()
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar el evento: {e}")

        def eliminar_evento():
            item_seleccionado = tabla_ev.selection()
            if not item_seleccionado:
                messagebox.showwarning("Selección vacía", "Por favor, seleccione un evento de la tabla.")
                return
            
            valores = tabla_ev.item(item_seleccionado)['values']
            id_evento = valores[0]
            nombre_ev = valores[1]

            if messagebox.askyesno("Confirmar", f"¿Seguro que desea eliminar '{nombre_ev}'? Esto borrará sus boletos vendidos."):
                try:
                    db = self.conectar()
                    cur = db.cursor()
                    
                    cur.execute("DELETE FROM asiento_evento WHERE id_evento = %s", (id_evento,))
                    cur.execute("DELETE FROM boleto WHERE id_evento = %s", (id_evento,))
                    cur.execute("DELETE FROM evento WHERE id = %s", (id_evento,))
                    db.commit()
                    db.close()
                    
                    messagebox.showinfo("Borrado", "Evento removido satisfactoriamente.")
                    cargar_tabla_eventos()
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo eliminar el evento: {e}")


        # --- PANEL DE BOTONES ---
        b_frame = tk.Frame(v_cart, bg="#2c3e50")
        b_frame.pack(pady=10)

        tk.Button(b_frame, text="Agregar a Cartelera", bg="#2ecc71", fg="white", font=("Arial", 10, "bold"),
                  command=guardar_evento, padx=15, pady=5).pack(side="left", padx=10)
                  
        tk.Button(b_frame, text="Eliminar Seleccionado", bg="#e74c3c", fg="white", font=("Arial", 10, "bold"),
                  command=eliminar_evento, padx=15, pady=5).pack(side="left", padx=10)

        # Carga inicial de datos al abrir la interfaz
        cargar_dropdowns()
        cargar_tabla_eventos()
    # --- MÓDULO DE EMPLEADOS ---
    def abrir_empleados(self):
        v_emp = tk.Toplevel(self.root)
        v_emp.title("Gestión de Personal e Inventario de Empleados")
        v_emp.geometry("1000x700") 
        v_emp.configure(bg="#2c3e50")

        # --- FORMULARIO DE REGISTRO ---
        f = tk.LabelFrame(v_emp, text=" Registrar Empleado Nuevo ", padx=15, pady=15, 
                         bg="#2c3e50", fg="white", font=("Arial", 10, "bold"))
        f.pack(pady=15, fill="x", padx=30)

        
        tk.Label(f, text="Nombre:", bg="#2c3e50", fg="white").grid(row=0, column=0, sticky="w", pady=5)
        e_nom = tk.Entry(f, width=25); e_nom.grid(row=0, column=1, padx=5)

        tk.Label(f, text="Correo:", bg="#2c3e50", fg="white").grid(row=0, column=2, sticky="w", pady=5)
        e_cor = tk.Entry(f, width=25); e_cor.grid(row=0, column=3, padx=5)

        
        tk.Label(f, text="Pass:", bg="#2c3e50", fg="white").grid(row=1, column=0, sticky="w", pady=5)
        e_pass = tk.Entry(f, show="*", width=25); e_pass.grid(row=1, column=1, padx=5)

        tk.Label(f, text="Sueldo:", bg="#2c3e50", fg="white").grid(row=1, column=2, sticky="w", pady=5)
        e_sueldo = tk.Entry(f, width=25); e_sueldo.grid(row=1, column=3, padx=5)

        
        tk.Label(f, text="Teléfono:", bg="#2c3e50", fg="white").grid(row=2, column=0, sticky="w", pady=5)
        e_tel = tk.Entry(f, width=25); e_tel.grid(row=2, column=1, padx=5)

        tk.Label(f, text="Tipo:", bg="#2c3e50", fg="white").grid(row=2, column=2, sticky="w", pady=5)
        c_tipo = ttk.Combobox(f, values=["dulceria", "soporte"], state="readonly", width=22)
        c_tipo.grid(row=2, column=3, padx=5)
        c_tipo.set("dulceria")

        
        tk.Label(f, text="Dirección:", bg="#2c3e50", fg="white").grid(row=3, column=0, sticky="w", pady=5)
        e_dir = tk.Entry(f, width=68); e_dir.grid(row=3, column=1, columnspan=3, padx=5, sticky="w")


        # ---TABLA---
        t_frame = tk.LabelFrame(v_emp, text=" Personal Registrado ", padx=10, pady=10,
                                bg="#2c3e50", fg="white", font=("Arial", 10, "bold"))
        t_frame.pack(pady=10, fill="both", expand=True, padx=30)

        
        columnas = ("id", "nombre", "correo", "tipo", "sueldo", "telefono", "direccion")
        tabla_emp = ttk.Treeview(t_frame, columns=columnas, show="headings")
        
        tabla_emp.heading("id", text="ID Emp")
        tabla_emp.heading("nombre", text="Nombre")
        tabla_emp.heading("correo", text="Correo Electrónico")
        tabla_emp.heading("tipo", text="Área / Tipo")
        tabla_emp.heading("sueldo", text="Sueldo")
        tabla_emp.heading("telefono", text="Teléfono")
        tabla_emp.heading("direccion", text="Dirección")

        tabla_emp.column("id", width=60, anchor="center")
        tabla_emp.column("nombre", width=150)
        tabla_emp.column("correo", width=180)
        tabla_emp.column("tipo", width=100, anchor="center")
        tabla_emp.column("sueldo", width=90, anchor="e")
        tabla_emp.column("telefono", width=100, anchor="center")
        tabla_emp.column("direccion", width=200)

        
        scroll = ttk.Scrollbar(t_frame, orient="vertical", command=tabla_emp.yview)
        tabla_emp.configure(yscrollcommand=scroll.set)
        
        tabla_emp.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")


        # --- LOGICA DE DATOS ---
        def cargar_empleados():
           
            for i in tabla_emp.get_children():
                tabla_emp.delete(i)
            
            try:
                db = self.conectar()
                cur = db.cursor(dictionary=True)
               
                query = """
                    SELECT e.id, e.nombre, u.correo, u.tipo, e.sueldo, e.telefono, e.direccion 
                    FROM empleados e
                    JOIN usuario u ON e.id_usuario = u.id
                    ORDER BY e.id DESC
                """
                cur.execute(query)
                for emp in cur.fetchall():
                    tabla_emp.insert("", "end", values=(
                        emp['id'], 
                        emp['nombre'], 
                        emp['correo'], 
                        emp['tipo'].upper(), 
                        f"${emp['sueldo']:.2f}", 
                        emp['telefono'], 
                        emp['direccion']
                    ))
                db.close()
            except Exception as e:
                messagebox.showerror("Error de carga", f"No se pudieron consultar los empleados: {e}")

        def registrar():
            if not e_nom.get() or not e_cor.get() or not e_sueldo.get():
                messagebox.showwarning("Campos vacíos", "Por favor llena los datos obligatorios.")
                return

            try:
                db = self.conectar()
                cur = db.cursor()
                
                
                cur.execute("""
                    INSERT INTO usuario (nombre, correo, contrasena, tipo) 
                    VALUES (%s, %s, %s, %s)
                """, (e_nom.get(), e_cor.get(), e_pass.get(), c_tipo.get()))
                
                id_u = cur.lastrowid
                
                
                id_puesto = 1 if c_tipo.get() == "dulceria" else 2
                cur.execute("""
                    INSERT INTO empleados (id_usuario, id_puesto, nombre, sueldo, direccion, telefono) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (id_u, id_puesto, e_nom.get(), e_sueldo.get(), e_dir.get(), e_tel.get()))
                
                db.commit()
                db.close()
                
                messagebox.showinfo("Éxito", "Empleado registrado correctamente.")
                
                
                for entry in [e_nom, e_cor, e_pass, e_sueldo, e_tel, e_dir]:
                    entry.delete(0, tk.END)
                
                
                cargar_empleados()

            except Exception as e:
                messagebox.showerror("Error", f"Error al registrar: {e}")

        
        tk.Button(f, text="💾 GUARDAR EN BASE DE DATOS", bg="#2ecc71", fg="white", 
                  font=("Arial", 10, "bold"), command=registrar, padx=20).grid(row=4, column=0, columnspan=4, pady=15)

       
        cargar_empleados()
        def registrar():
            
            if not e_nom.get() or not e_cor.get() or not e_sueldo.get():
                messagebox.showwarning("Campos vacíos", "Por favor llena los datos obligatorios.")
                return

            try:
                db = self.conectar()
                cur = db.cursor()
                
                
                cur.execute("""
                    INSERT INTO usuario (nombre, correo, contrasena, tipo) 
                    VALUES (%s, %s, %s, %s)
                """, (e_nom.get(), e_cor.get(), e_pass.get(), c_tipo.get()))
                
                id_u = cur.lastrowid
                
                if c_tipo.get() == "dulceria":
                    id_puesto = 1
                elif c_tipo.get() == "soporte":
                    id_puesto = 2
                
                
                cur.execute("""
                    INSERT INTO empleados (id_usuario, id_puesto, nombre, sueldo, direccion, telefono) 
                    VALUES (%s, 1, %s, %s, %s, %s)
                """, (id_u, e_nom.get(), e_sueldo.get(), e_dir.get(), e_tel.get()))
                
                db.commit()
                db.close()
                messagebox.showinfo("Éxito", "Empleado registrado correctamente.")
                
               
                for entry in [e_nom, e_cor, e_pass, e_sueldo, e_tel, e_dir]:
                    entry.delete(0, tk.END)

            except Exception as e:
                messagebox.showerror("Error", f"Error al registrar: {e}")

        
        tk.Button(f, text="GUARDAR EN BASE DE DATOS", bg="#2ecc71", fg="white", 
                  font=("Arial", 10, "bold"), command=registrar, padx=20).grid(row=4, column=0, columnspan=4, pady=20)

    # ---MÓDULO DE VENTAS---
    def abrir_ventas(self):
        v_vnt = tk.Toplevel(self.root)
        v_vnt.title("Historial de Ventas")
        v_vnt.geometry("600x450")

        tabla = ttk.Treeview(v_vnt, columns=("ID", "Empleado", "Fecha", "Total"), show="headings")
        tabla.heading("ID", text="ID"); tabla.column("ID", width=50)
        tabla.heading("Empleado", text="Vendedor")
        tabla.heading("Fecha", text="Fecha")
        tabla.heading("Total", text="Total")
        tabla.pack(fill="both", expand=True, padx=10, pady=10)

        try:
            db = self.conectar()
            cur = db.cursor(dictionary=True)
            cur.execute("""
                SELECT v.id, e.nombre, v.fecha, v.total 
                FROM venta_dulceria v 
                JOIN empleados e ON v.id_empleado = e.id
                ORDER BY v.fecha DESC
            """)
            for r in cur.fetchall():
                tabla.insert("", "end", values=(r['id'], r['nombre'], r['fecha'], f"${r['total']:.2f}"))
            db.close()
        except Exception as e:
            messagebox.showerror("Error", f"Fallo al cargar ventas: {e}")

    
    def regresar_al_login(self):
        if messagebox.askyesno("Salir", "¿Deseas cerrar sesión?"):
            self.root.destroy()
            self.login.deiconify()