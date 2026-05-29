import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

class VentanaDulceria:
    def __init__(self, id_empleado, ventana_login):
        
        self.id_empleado = id_empleado
        self.login = ventana_login 
        self.carrito = [] 
        
        
        self.root = tk.Toplevel()
        self.root.title("Punto de Venta - Dulcería")
        self.root.geometry("800x650")

        
        self.root.protocol("WM_DELETE_WINDOW", self.regresar_al_login)

        
        header_frame = tk.Frame(self.root)
        header_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(header_frame, text=f"Empleado : {self.id_empleado}", font=("Arial", 9, "italic")).pack(side="left")
        
        tk.Button(header_frame, text="CERRAR SESIÓN", bg="#f44336", fg="white", font=("Arial", 9, "bold"),
                  command=self.regresar_al_login).pack(side="right")

        
        frame_seleccion = tk.LabelFrame(self.root, text="Panel de Ventas", padx=10, pady=10)
        frame_seleccion.pack(pady=10, fill="x", padx=20)

        tk.Label(frame_seleccion, text="Producto:").grid(row=0, column=0, padx=5)
        self.cb_productos = ttk.Combobox(frame_seleccion, state="readonly", width=30)
        self.cb_productos.grid(row=0, column=1, padx=5)

        tk.Label(frame_seleccion, text="Cantidad:").grid(row=0, column=2, padx=5)
        self.ent_cantidad = tk.Entry(frame_seleccion, width=10)
        self.ent_cantidad.insert(0, "1")
        self.ent_cantidad.grid(row=0, column=3, padx=5)

        tk.Button(frame_seleccion, text="Agregar al Carrito", bg="#2196F3", fg="white",
                  command=self.agregar_al_carrito).grid(row=0, column=4, padx=10)

        # --- Tabla del Detalle de Venta ---
        self.tabla_carrito = ttk.Treeview(self.root, columns=("ID", "Nombre", "Precio", "Cant", "Subtotal"), show="headings")
        self.tabla_carrito.heading("ID", text="ID"); self.tabla_carrito.column("ID", width=50)
        self.tabla_carrito.heading("Nombre", text="Producto"); self.tabla_carrito.column("Nombre", width=200)
        self.tabla_carrito.heading("Precio", text="Precio Unit."); self.tabla_carrito.column("Precio", width=100)
        self.tabla_carrito.heading("Cant", text="Cant."); self.tabla_carrito.column("Cant", width=50)
        self.tabla_carrito.heading("Subtotal", text="Subtotal"); self.tabla_carrito.column("Subtotal", width=100)
        self.tabla_carrito.pack(pady=10, fill="both", expand=True, padx=20)

        
        self.lbl_total = tk.Label(self.root, text="TOTAL: $0.00", font=("Arial", 18, "bold"), fg="#2E7D32")
        self.lbl_total.pack(pady=10)

        tk.Button(self.root, text="FINALIZAR VENTA", bg="#4CAF50", fg="white", font=("Arial", 12, "bold"),
                  command=self.finalizar_venta, width=25, height=2).pack(pady=20)

        # Carga inicial de datos
        self.dict_productos = {}
        self.cargar_productos()

    def conectar(self):
        return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    def cargar_productos(self):
        try:
            conn = self.conectar()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT id, nombre, precio, stock FROM producto")
            productos = cursor.fetchall()
            
            nombres = []
            self.dict_productos = {}
            for p in productos:
                nombres.append(p['nombre'])
                self.dict_productos[p['nombre']] = p
            
            self.cb_productos['values'] = nombres
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar inventario: {e}")

    def agregar_al_carrito(self):
        nombre_prod = self.cb_productos.get()
        if not nombre_prod: return

        try:
            cantidad = int(self.ent_cantidad.get())
            prod = self.dict_productos[nombre_prod]
            
            if cantidad > prod['stock']:
                messagebox.showwarning("Sin Stock", f"Solo quedan {prod['stock']} unidades.")
                return

            subtotal = prod['precio'] * cantidad
            self.tabla_carrito.insert("", "end", values=(prod['id'], prod['nombre'], f"${prod['precio']:.2f}", cantidad, f"${subtotal:.2f}"))
            self.carrito.append({'id': prod['id'], 'cantidad': cantidad, 'subtotal': subtotal})
            self.actualizar_total()
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser un número entero.")

    def actualizar_total(self):
        total = sum(item['subtotal'] for item in self.carrito)
        self.lbl_total.config(text=f"TOTAL: ${total:.2f}")

    def finalizar_venta(self):
        if not self.carrito:
            messagebox.showwarning("Atención", "No hay productos en la venta actual.")
            return

        total_venta = sum(item['subtotal'] for item in self.carrito)
        fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        try:
            conn = self.conectar()
            cursor = conn.cursor()

            
            sql_venta = "INSERT INTO venta_dulceria (id_empleado, fecha, total) VALUES (%s, %s, %s)"
            cursor.execute(sql_venta, (self.id_empleado, fecha_actual, total_venta))
            
            
            for item in self.carrito:
                cursor.execute("UPDATE producto SET stock = stock - %s WHERE id = %s", 
                               (item['cantidad'], item['id']))

            conn.commit()
            conn.close()
            
            messagebox.showinfo("Éxito", "Venta guardada correctamente.")
            self.limpiar_interfaz()
            self.cargar_productos() 

        except Exception as e:
            messagebox.showerror("Error de Base de Datos", f"Error al procesar: {e}")

    def limpiar_interfaz(self):
        self.carrito = []
        for item in self.tabla_carrito.get_children():
            self.tabla_carrito.delete(item)
        self.lbl_total.config(text="TOTAL: $0.00")
        self.cb_productos.set('')
        self.ent_cantidad.delete(0, tk.END)
        self.ent_cantidad.insert(0, "1")

    def regresar_al_login(self):
        """Función crítica para la navegación: Cierra esta ventana y muestra el Login"""
        if messagebox.askyesno("Cerrar Sesión", "¿Estás seguro de que deseas salir?"):
            self.root.destroy()
            self.login.deiconify() 