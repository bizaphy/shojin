"""Formas gramaticales que sabe producir el conjugador.

Qué hay aquí:
- Forma               → define la lista cerrada de formas (ます, ない, て...) con Enum.
- Forma.etiqueta      → devuelve el nombre legible de la forma para mostrarlo en pantalla.
- ETIQUETAS           → tabla que asocia cada Forma con su nombre legible.

Python puro: este archivo no importa FastAPI, SQLAlchemy ni nada de infraestructura.
"""

from enum import Enum


class Forma(str, Enum):
    MASU = "masu"
    MASU_NEGATIVA = "masu_negativa"
    MASU_PASADA = "masu_pasada"
    NEGATIVA = "negativa"
    PASADA = "pasada"
    PASADA_NEGATIVA = "pasada_negativa"
    TE = "te"
    POTENCIAL = "potencial"
    VOLITIVA = "volitiva"
    PASIVA = "pasiva"
    CAUSATIVA = "causativa"
    CONDICIONAL_BA = "condicional_ba"

    @property  # para llamar sin parentesis
    def etiqueta(self) -> str:
        return ETIQUETAS[self]


ETIQUETAS: dict[Forma, str] = {
    Forma.MASU: "Formal (〜ます)",
    Forma.MASU_NEGATIVA: "Formal negativa (〜ません)",
    Forma.MASU_PASADA: "Formal pasada (〜ました)",
    Forma.NEGATIVA: "Negativa (〜ない)",
    Forma.PASADA: "Pasada (〜た)",
    Forma.PASADA_NEGATIVA: "Pasada negativa (〜なかった)",
    Forma.TE: "Forma て",
    Forma.POTENCIAL: "Potencial (poder hacer)",
    Forma.VOLITIVA: "Volitiva (hagamos)",
    Forma.PASIVA: "Pasiva",
    Forma.CAUSATIVA: "Causativa (hacer que)",
    Forma.CONDICIONAL_BA: "Condicional 〜ば",
}
