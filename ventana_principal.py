import os
import tkinter as tk
from tkinter import ttk, messagebox

from contacto import Contacto
from archivo_contactos import ArchivoContactos, ContactoExistenteError, ContactoNoEncontradoError


class VentanaPrincipal(tk.Tk):
    """Formulario con los botones Create, Read, Update y Delete para manejar
    los contactos guardados en el archivo de texto."""

    def __init__(self, ruta_archivo: str):
        super().__init__()
        self._archivo = ArchivoContactos(ruta_archivo)
        self.title("Contactos de amigos - CRUD con archivo de texto")
        self.geometry("600x470")
        self.resizable(False, False)

        self._nombre = tk.StringVar()
        self._numero = tk.StringVar()

        # ----- Formulario -----
        formulario = ttk.LabelFrame(self, text="Datos del contacto", padding=12)
        formulario.pack(fill="x", padx=12, pady=(12, 6))
        ttk.Label(formulario, text="Nombre:").grid(row=0, column=0, sticky="w", pady=4)
        self._campo_nombre = ttk.Entry(formulario, textvariable=self._nombre, width=35)
        self._campo_nombre.grid(row=0, column=1, sticky="w", pady=4, padx=(10, 0))
        ttk.Label(formulario, text="Número:").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(formulario, textvariable=self._numero, width=35).grid(row=1, column=1, sticky="w", pady=4, padx=(10, 0))

        # ----- Botones CRUD -----
        botones = ttk.Frame(self)
        botones.pack(pady=6)
        ttk.Button(botones, text="Create", width=11, command=self._crear).pack(side="left", padx=5)
        ttk.Button(botones, text="Read", width=11, command=self._leer).pack(side="left", padx=5)
        ttk.Button(botones, text="Update", width=11, command=self._actualizar).pack(side="left", padx=5)
        ttk.Button(botones, text="Delete", width=11, command=self._eliminar).pack(side="left", padx=5)
        ttk.Button(botones, text="Limpiar", width=11, command=self._limpiar).pack(side="left", padx=5)

        # ----- Tabla con los contactos del archivo -----
        marco_tabla = ttk.LabelFrame(self, text="Contactos guardados en el archivo", padding=8)
        marco_tabla.pack(fill="both", expand=True, padx=12, pady=(6, 4))
        self._tabla = ttk.Treeview(marco_tabla, columns=("nombre", "numero"), show="headings", height=9)
        self._tabla.heading("nombre", text="NOMBRE")
        self._tabla.heading("numero", text="NÚMERO")
        self._tabla.column("nombre", width=260)
        self._tabla.column("numero", width=200)
        barra = ttk.Scrollbar(marco_tabla, orient="vertical", command=self._tabla.yview)
        self._tabla.configure(yscrollcommand=barra.set)
        self._tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        # Al hacer clic en una fila, sus datos pasan al formulario
        self._tabla.bind("<<TreeviewSelect>>", self._seleccionar_fila)

        self._estado = tk.StringVar()
        ttk.Label(self, textvariable=self._estado, foreground="#555555").pack(anchor="w", padx=14, pady=(0, 8))

        self._leer(mostrar_mensaje=False)

    # ---------- Validación de los campos ----------
    def _leer_campos(self, pedir_numero=True):
        """Valida el formulario y devuelve (nombre, numero)."""
        nombre = self._nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "Debe escribir el nombre del contacto", parent=self)
            return None
        if Contacto.SEPARADOR in nombre:
            messagebox.showerror("Error", f"El nombre no puede contener el carácter '{Contacto.SEPARADOR}'", parent=self)
            return None
        if not pedir_numero:
            return nombre, None
        texto = self._numero.get().strip()
        if not texto.isdigit():
            messagebox.showerror("Error", "El número debe contener solo dígitos", parent=self)
            return None
        return nombre, int(texto)

    # ---------- CREATE ----------
    def _crear(self):
        datos = self._leer_campos()
        if datos is None:
            return
        nombre, numero = datos
        try:
            self._archivo.crear_contacto(Contacto(nombre, numero))
        except ContactoExistenteError:
            messagebox.showerror("Error", f"El contacto '{nombre}' ya existe.\nUse Update para cambiar su número.", parent=self)
            return
        messagebox.showinfo("Create", f"Contacto '{nombre}' guardado en el archivo", parent=self)
        self._limpiar()
        self._leer(mostrar_mensaje=False)

    # ---------- READ ----------
    def _leer(self, mostrar_mensaje=True):
        """Lee el archivo y muestra todos los contactos en la tabla.
        Si hay un nombre escrito, además busca ese contacto."""
        contactos = self._archivo.leer_contactos()
        self._tabla.delete(*self._tabla.get_children())
        for c in contactos:
            self._tabla.insert("", "end", values=(c.get_nombre(), c.get_numero()))
        self._estado.set(f"Archivo: {os.path.basename(self._archivo.get_ruta())}  ·  {len(contactos)} contacto(s)")
        if not mostrar_mensaje:
            return
        nombre = self._nombre.get().strip()
        if nombre:
            c = self._archivo.buscar_contacto(nombre)
            if c is None:
                messagebox.showwarning("Read", f"No se encontró el contacto '{nombre}'", parent=self)
            else:
                self._numero.set(str(c.get_numero()))
                messagebox.showinfo("Read", f"Contacto encontrado:\n\nNombre: {c.get_nombre()}\nNúmero: {c.get_numero()}", parent=self)
        else:
            messagebox.showinfo("Read", f"Se leyeron {len(contactos)} contacto(s) del archivo", parent=self)

    # ---------- UPDATE ----------
    def _actualizar(self):
        datos = self._leer_campos()
        if datos is None:
            return
        nombre, numero = datos
        try:
            self._archivo.actualizar_contacto(nombre, numero)
        except ContactoNoEncontradoError:
            messagebox.showerror("Error", f"No existe el contacto '{nombre}'", parent=self)
            return
        messagebox.showinfo("Update", f"Número de '{nombre}' actualizado a {numero}", parent=self)
        self._limpiar()
        self._leer(mostrar_mensaje=False)

    # ---------- DELETE ----------
    def _eliminar(self):
        datos = self._leer_campos(pedir_numero=False)
        if datos is None:
            return
        nombre = datos[0]
        if self._archivo.buscar_contacto(nombre) is None:
            messagebox.showerror("Error", f"No existe el contacto '{nombre}'", parent=self)
            return
        if not messagebox.askyesno("Delete", f"¿Seguro que desea eliminar el contacto '{nombre}'?", parent=self):
            return
        self._archivo.eliminar_contacto(nombre)
        messagebox.showinfo("Delete", f"Contacto '{nombre}' eliminado del archivo", parent=self)
        self._limpiar()
        self._leer(mostrar_mensaje=False)

    # ---------- Otros ----------
    def _seleccionar_fila(self, _evento=None):
        seleccion = self._tabla.selection()
        if seleccion:
            nombre, numero = self._tabla.item(seleccion[0], "values")
            self._nombre.set(nombre)
            self._numero.set(numero)

    def _limpiar(self):
        self._nombre.set("")
        self._numero.set("")
        self._tabla.selection_remove(*self._tabla.selection())
        self._campo_nombre.focus_set()
