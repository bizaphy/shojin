"""Formas gramaticales que sabe producir el conjugador."""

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

    @property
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
