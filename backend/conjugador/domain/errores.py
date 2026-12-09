"""Errores del dominio: reglas del japonés que se rompieron. No saben nada de HTTP.

Verbo.crear() los lanza mientras RepositorioVerbosJson lee verbos.json al arrancar:
si los datos traen un verbo inválido, el servidor no arranca (no se traduce a un 400).
"""


class ErrorDeDominio(Exception):
    """Base de todos los errores de reglas de negocio."""


class VerboInvalido(ErrorDeDominio):
    """El verbo no cumple las reglas mínimas (por ejemplo, no termina en fila う)."""
