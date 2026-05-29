import tkinter as tk
from tkinter import messagebox
import mysql.connector
from cliente import VentanaCliente 
from admin import VentanaAdmin
from dulceria import VentanaDulceria
import os
from dotenv import load_dotenv

load_dotenv()

def conectar_db():
        return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

def validar_login():
    correo = entry_correo.get()
    clave = entry_password.get()

    try:
        conn = conectar_db() 
        cursor = conn.cursor(dictionary=True)
        
        # Buscamos al usuario
        cursor.execute("SELECT id, nombre, tipo FROM usuario WHERE correo=%s AND contrasena=%s", 
                       (correo, clave))
        user = cursor.fetchone()

        if user:
            id_usuario_logueado = user['id']
            tipo_detectado = str(user['tipo']).lower().strip()

            # --- CLIENTE ---
            if tipo_detectado == 'cliente':
                root.withdraw() # Escondemos el login
                # Pasamos el ID del usuario y la ventana principal 
                VentanaCliente(id_usuario_logueado, root)

            # --- SOPORTE ---
            elif tipo_detectado == 'soporte':
                root.withdraw()
                # Pasamos el ID del usuario y la ventana principal 
                VentanaAdmin(id_usuario_logueado, root)

            # --- DULCERÍA ---
            elif tipo_detectado == 'dulceria':
                # Buscamos el ID en la tabla empleados para no romper las FK
                cursor.execute("SELECT id FROM empleados WHERE id_usuario = %s", 
                               (id_usuario_logueado,))
                datos_empleado = cursor.fetchone()

                if datos_empleado:
                    id_real_empleado = datos_empleado['id']
                    root.withdraw()
                    # Pasamos el ID del empleado y la ventana principal 
                    VentanaDulceria(id_real_empleado, root)
                else:
                    messagebox.showerror("Error de Perfil", 
                        "Este usuario no está registrado en la tabla de empleados.")
            
            else:
                messagebox.showwarning("Acceso", f"El tipo '{tipo_detectado}' no tiene panel.")
        
        else:
            messagebox.showerror("Login", "Correo o contraseña incorrectos")

        conn.close()

    except Exception as e:
        messagebox.showerror("Error de Conexión", f"No se pudo conectar a la base de datos: {e}")

def abrir_ventana_registro():
    ventana_reg = tk.Toplevel(root)
    ventana_reg.title("Crear Cuenta")
    ventana_reg.geometry("350x450")

    tk.Label(ventana_reg, text="Registro de Cliente", font=("Arial", 12, "bold")).pack(pady=10)

    
    tk.Label(ventana_reg, text="Nombre:").pack()
    ent_nom = tk.Entry(ventana_reg, width=30); ent_nom.pack(pady=5)

    tk.Label(ventana_reg, text="Correo:").pack()
    ent_cor = tk.Entry(ventana_reg, width=30); ent_cor.pack(pady=5)

    tk.Label(ventana_reg, text="Contraseña:").pack()
    ent_con = tk.Entry(ventana_reg, width=30, show="*"); ent_con.pack(pady=5)

    tk.Label(ventana_reg, text="Teléfono:").pack()
    ent_tel = tk.Entry(ventana_reg, width=30); ent_tel.pack(pady=5)

    def guardar():
        if not ent_nom.get() or not ent_cor.get() or not ent_con.get():
            messagebox.showwarning("Datos faltantes", "Nombre, Correo y Clave son obligatorios")
            return
        try:
            conn = conectar_db()
            cursor = conn.cursor()
            sql = "INSERT INTO usuario (nombre, correo, contrasena, telefono, tipo) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(sql, (ent_nom.get(), ent_cor.get(), ent_con.get(), ent_tel.get(), 'cliente'))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Cuenta creada. Ya puedes iniciar sesión.")
            ventana_reg.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo registrar: {e}")

    tk.Button(ventana_reg, text="REGISTRARSE", command=guardar, bg="#2196F3", fg="white", width=15).pack(pady=20)

# --- GUI Login ---
root = tk.Tk()
root.title("INICIO DE SESION")
root.geometry("400x400")
root.configure(bg="#2c3e50")
tk.Label(root, text="INICIO DE SESION:",font=("Arial",20,"bold"),fg="white", bg="#2c3e50").pack(pady=(40,0))

tk.Label(root, text="CORREO:",fg="white", bg="#2c3e50").pack(pady=(20,0))
entry_correo = tk.Entry(root, width=30); entry_correo.pack(pady=5)

tk.Label(root, text="CONTRASEÑA:", fg="white", bg="#2c3e50").pack()
entry_password = tk.Entry(root, width=30, show="*"); entry_password.pack(pady=5)

tk.Button(root, text="INGRESAR", command=validar_login, bg="green", fg="white", width=20).pack(pady=20)
tk.Button(root, text="Crear cuenta nueva", command=abrir_ventana_registro, fg="white", bg="#2c3e50", bd=0).pack()

root.mainloop()