import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

class VentanaCliente:
    def __init__(self, id_usuario, ventana_login):
        self.id_usuario = id_usuario
        self.login = ventana_login
        self.asiento_seleccionado = None
        self.evento_actual_id = None
        
        
        self.root = tk.Toplevel()
        self.root.title("Cine Arena - Compra de Boletos")
        self.root.geometry("1100x750")
        self.root.configure(bg="#2c3e50")

        # --- ENCABEZADO ---
        header = tk.Frame(self.root, bg="#1a252f", height=60)
        header.pack(fill="x")
        tk.Button(header, text="Mis Boletos", bg="#e67e22", fg="white", font=("Arial", 10, "bold"),
          command=self.abrir_mis_boletos).pack(side="right", padx=10, pady=10)
        
        tk.Button(header, text="← Cerrar Sesión / Salir", bg="#34495e", fg="white", font=("Arial", 10, "bold"),
          command=self.regresar_al_login).pack(side="left", padx=10, pady=10)
        
        tk.Label(header, text="SELECCIÓN DE ASIENTOS", font=("Arial", 16, "bold"), 
                 bg="#1a252f", fg="#ecf0f1").pack(pady=10)

        # --- SELECCIÓN DE EVENTO ---
        form_frame = tk.Frame(self.root, bg="#2c3e50")
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Elija un evento para ver disponibilidad:", 
                 bg="#2c3e50", fg="white", font=("Arial", 10)).pack()
        
        self.combo_eventos = ttk.Combobox(form_frame, state="readonly", width=50)
        self.combo_eventos.pack(pady=5)
        self.combo_eventos.bind("<<ComboboxSelected>>", self.cargar_datos_asientos)

        # --- ÁREA DEL MAPA ---
        self.container = tk.Frame(self.root, bg="#2c3e50")
        self.container.pack(fill="both", expand=True, padx=20)

        self.canvas = tk.Canvas(self.container, bg="#34495e", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#34495e")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="center")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # --- BOTÓN COMPRA ---
        self.footer = tk.Frame(self.root, bg="#2c3e50", pady=20)
        self.footer.pack(fill="x")

        self.lbl_info = tk.Label(self.footer, text="Ningún asiento seleccionado", 
                                 bg="#2c3e50", fg="#f1c40f", font=("Arial", 11, "bold"))
        self.lbl_info.pack()

        self.btn_confirmar = tk.Button(self.footer, text="CONFIRMAR COMPRA", bg="#2ecc71", fg="white",
                                       font=("Arial", 12, "bold"), width=25, state="disabled",
                                       command=self.procesar_compra)
        self.btn_confirmar.pack(pady=10)

        self.cargar_lista_eventos()

    def conectar(self):
        return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    def cargar_lista_eventos(self):
        try:
            db = self.conectar()
            cur = db.cursor(dictionary=True)
            cur.execute("SELECT id, nombre FROM evento")
            self.eventos_data = cur.fetchall()
            self.combo_eventos['values'] = [e['nombre'] for e in self.eventos_data]
            db.close()
        except Exception as e:
            messagebox.showerror("Error", f"Fallo al conectar: {e}")

    def cargar_datos_asientos(self, event):
        nombre_evento = self.combo_eventos.get()
       
        self.evento_actual_id = next(e['id'] for e in self.eventos_data if e['nombre'] == nombre_evento)
        
        try:
            db = self.conectar()
            cur = db.cursor(dictionary=True)
            
            query = """
                SELECT ae.id AS id_ae, a.id AS id_fisico, a.fila, a.numero, ae.status 
                FROM asiento_evento ae
                JOIN asiento a ON ae.id_asiento = a.id
                WHERE ae.id_evento = %s
                ORDER BY a.fila, a.numero
            """
            cur.execute(query, (self.evento_actual_id,))
            asientos = cur.fetchall()
            db.close()
            
            self.dibujar_mapa(asientos)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el mapa: {e}")

    def dibujar_mapa(self, lista_asientos):
        
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        for asiento in lista_asientos:
            
            f = ord(asiento['fila']) - 65 
            c = asiento['numero'] - 1     

            
            if asiento['status'] == 'disponible':
                color = "#2ecc71" 
                estado = "normal"
            else:
                color = "#e74c3c"
                estado = "disabled"

            btn = tk.Button(self.scrollable_frame, text=f"{asiento['fila']}{asiento['numero']}",
                            width=6, height=2, bg=color, fg="white", state=estado,
                            font=("Arial", 8, "bold"),
                            command=lambda a=asiento: self.seleccionar_asiento(a))
            btn.grid(row=f, column=c, padx=3, pady=3)

    def seleccionar_asiento(self, asiento):
        self.asiento_seleccionado = asiento
        self.lbl_info.config(text=f"Asiento Seleccionado: {asiento['fila']}{asiento['numero']}")
        self.btn_confirmar.config(state="normal")

    def procesar_compra(self):
        if not self.asiento_seleccionado: return

        if messagebox.askyesno("Confirmar", "¿Deseas completar la compra?"):
            try:
                db = self.conectar()
                cur = db.cursor()
                
                #Actualizar estado
                cur.execute("UPDATE asiento_evento SET status = 'ocupado' WHERE id = %s", 
                            (self.asiento_seleccionado['id_ae'],))
                
                #Registrar en tabla BOLETO
                sql_boleto = "INSERT INTO boleto (id_evento, id_asiento, id_usuario) VALUES (%s, %s, %s)"
                cur.execute(sql_boleto, (self.evento_actual_id, self.asiento_seleccionado['id_fisico'], self.id_usuario))
                
                db.commit()
                db.close()
                
                messagebox.showinfo("Éxito", "¡Compra finalizada!")
                self.btn_confirmar.config(state="disabled")
                self.cargar_datos_asientos(None) # Refrescar mapa
                
            except Exception as e:
                messagebox.showerror("Error", f"La transacción falló: {e}")

    def abrir_mis_boletos(self):
        v_boletos = tk.Toplevel(self.root)
        v_boletos.title("Mis Boletos Adquiridos")
        v_boletos.geometry("1000x500")  
        v_boletos.configure(bg="#2c3e50")

        # --- ENCABEZADO ---
        tk.Label(v_boletos, text="MIS BOLETOS COMPRADOS", font=("Arial", 16, "bold"), 
                 bg="#2c3e50", fg="#ecf0f1").pack(pady=15)

        # --- TABLA ---
        t_frame = tk.Frame(v_boletos, bg="#2c3e50")
        t_frame.pack(fill="both", expand=True, padx=20, pady=10)

        
        columnas = ("id_boleto", "evento", "artista", "recinto", "asiento", "fecha_evento", "fecha_compra")
        tabla_mis_boletos = ttk.Treeview(t_frame, columns=columnas, show="headings")
        
        
        tabla_mis_boletos.heading("id_boleto", text="ID Ticket")
        tabla_mis_boletos.heading("evento", text="Evento / Función")
        tabla_mis_boletos.heading("artista", text="Artista / Elenco")
        tabla_mis_boletos.heading("recinto", text="Recinto / Sede")
        tabla_mis_boletos.heading("asiento", text="Asiento")
        tabla_mis_boletos.heading("fecha_evento", text="Fecha del Evento") # Nueva columna visual
        tabla_mis_boletos.heading("fecha_compra", text="Fecha de Pago")

        
        tabla_mis_boletos.column("id_boleto", width=70, anchor="center")
        tabla_mis_boletos.column("evento", width=160)
        tabla_mis_boletos.column("artista", width=130)
        tabla_mis_boletos.column("recinto", width=130)
        tabla_mis_boletos.column("asiento", width=60, anchor="center")
        tabla_mis_boletos.column("fecha_evento", width=140, anchor="center") # Configuración nueva columna
        tabla_mis_boletos.column("fecha_compra", width=140, anchor="center")

        
        scroll = ttk.Scrollbar(t_frame, orient="vertical", command=tabla_mis_boletos.yview)
        tabla_mis_boletos.configure(yscrollcommand=scroll.set)
        
        tabla_mis_boletos.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # --- LÓGICA DE CONSULTA DE BOLETOS ---
        try:
            db = self.conectar()
            cur = db.cursor(dictionary=True)
            
            
            query = """
                SELECT 
                    b.id AS id_boleto, 
                    e.nombre AS evento, 
                    art.nombre AS artista, 
                    r.nombre AS recinto, 
                    CONCAT(a.fila, a.numero) AS asiento, 
                    e.fecha AS fecha_evento,
                    e.hora AS hora_evento,
                    b.fecha_compra
                FROM boleto b
                JOIN evento e ON b.id_evento = e.id
                JOIN artista art ON e.id_artista = art.id
                JOIN recinto r ON e.id_recinto = r.id
                JOIN asiento a ON b.id_asiento = a.id
                WHERE b.id_usuario = %s
                ORDER BY b.id DESC
            """
            cur.execute(query, (self.id_usuario,))
            boletos = cur.fetchall()
            db.close()

            
            for b in boletos:
                
                f_evento_str = f"{b['fecha_evento']} a las {b['hora_evento']}" if b['fecha_evento'] else "No asignada"
                
                
                f_pago_str = b['fecha_compra'].strftime('%Y-%m-%d %H:%M') if b['fecha_compra'] else "No registrada"
                
                tabla_mis_boletos.insert("", "end", values=(
                    b['id_boleto'],
                    b['evento'],
                    b['artista'],
                    b['recinto'],
                    b['asiento'],
                    f_evento_str, 
                    f_pago_str
                ))

            if not boletos:
                tk.Label(v_boletos, text="Aún no tienes boletos comprados.", 
                         font=("Arial", 11, "italic"), bg="#2c3e50", fg="#f1c40f").pack(pady=10)

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo consultar tu historial de boletos: {e}")

        # Botón para cerrar
        tk.Button(v_boletos, text="Cerrar Ventana", bg="#34495e", fg="white", 
                  command=v_boletos.destroy, font=("Arial", 10, "bold"), pady=5).pack(pady=15)

    def regresar_al_login(self):
        
        self.root.destroy()
        
        
        if self.login:
            self.login.deiconify()  
if __name__ == "__main__":
    
    root = tk.Tk()
    root.withdraw()
    app = VentanaCliente(id_usuario=1, ventana_login=None)
    root.mainloop()