class Contacto:
    """Representa un contacto (amigo) con su nombre y su número de teléfono."""

    SEPARADOR = "!"   # carácter que separa el nombre del número en el archivo

    def __init__(self, nombre: str, numero: int):
        self._nombre = nombre
        self._numero = numero

    def get_nombre(self) -> str:
        return self._nombre

    def set_nombre(self, nombre: str) -> None:
        self._nombre = nombre

    def get_numero(self) -> int:
        return self._numero

    def set_numero(self, numero: int) -> None:
        self._numero = numero

    def a_linea(self) -> str:
        """Convierte el contacto a una línea del archivo: 'nombre!numero'."""
        return f"{self._nombre}{Contacto.SEPARADOR}{self._numero}"

    @staticmethod
    def desde_linea(linea: str) -> "Contacto":
        """Crea un contacto a partir de una línea del archivo 'nombre!numero'."""
        nombre, numero = linea.strip().split(Contacto.SEPARADOR)
        return Contacto(nombre, int(numero))

    def __str__(self):
        return f"{self._nombre} - {self._numero}"
