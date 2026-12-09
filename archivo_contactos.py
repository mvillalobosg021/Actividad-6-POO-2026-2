import os

from contacto import Contacto


class ContactoExistenteError(Exception):
    """Se lanza al intentar crear un contacto con un nombre que ya existe."""


class ContactoNoEncontradoError(Exception):
    """Se lanza al intentar actualizar o eliminar un contacto que no existe."""


class ArchivoContactos:
    """Maneja el archivo de texto donde se guardan los contactos.
    Cada línea del archivo tiene el formato  nombre!numero
    y aquí se implementan las operaciones CRUD: Create, Read, Update y Delete."""

    def __init__(self, ruta: str):
        self._ruta = ruta
        # Si el archivo no existe, se crea vacío
        if not os.path.exists(self._ruta):
            open(self._ruta, "w", encoding="utf-8").close()

    def get_ruta(self) -> str:
        return self._ruta

    # ---------- READ ----------
    def leer_contactos(self) -> list[Contacto]:
        """Lee todas las líneas del archivo y devuelve la lista de contactos."""
        contactos = []
        with open(self._ruta, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                if linea.strip():
                    contactos.append(Contacto.desde_linea(linea))
        return contactos

    def buscar_contacto(self, nombre: str) -> Contacto | None:
        """Devuelve el contacto con ese nombre (sin distinguir mayúsculas) o None."""
        for c in self.leer_contactos():
            if c.get_nombre().lower() == nombre.lower():
                return c
        return None

    # ---------- CREATE ----------
    def crear_contacto(self, contacto: Contacto) -> None:
        """Agrega el contacto al final del archivo, si su nombre no existe ya."""
        if self.buscar_contacto(contacto.get_nombre()) is not None:
            raise ContactoExistenteError(contacto.get_nombre())
        with open(self._ruta, "a", encoding="utf-8") as archivo:
            archivo.write(contacto.a_linea() + "\n")

    # ---------- UPDATE ----------
    def actualizar_contacto(self, nombre: str, nuevo_numero: int) -> None:
        """Cambia el número del contacto. Igual que en el material guía, se copia
        el archivo a uno temporal cambiando la línea del contacto y luego se
        reemplaza el archivo original por el temporal."""
        contactos = self.leer_contactos()
        encontrado = False
        for c in contactos:
            if c.get_nombre().lower() == nombre.lower():
                c.set_numero(nuevo_numero)
                encontrado = True
        if not encontrado:
            raise ContactoNoEncontradoError(nombre)
        self._reescribir(contactos)

    # ---------- DELETE ----------
    def eliminar_contacto(self, nombre: str) -> None:
        """Elimina el contacto copiando al archivo temporal todas las líneas
        menos la del contacto, y reemplazando el original."""
        contactos = self.leer_contactos()
        restantes = [c for c in contactos if c.get_nombre().lower() != nombre.lower()]
        if len(restantes) == len(contactos):
            raise ContactoNoEncontradoError(nombre)
        self._reescribir(restantes)

    def _reescribir(self, contactos: list[Contacto]) -> None:
        temporal = self._ruta + ".tmp"
        with open(temporal, "w", encoding="utf-8") as archivo:
            for c in contactos:
                archivo.write(c.a_linea() + "\n")
        os.replace(temporal, self._ruta)   # el temporal reemplaza al original
