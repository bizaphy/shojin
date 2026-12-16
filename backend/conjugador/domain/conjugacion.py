"""Reglas de conjugación. El corazón del dominio: solo recibe datos y devuelve datos."""

from dataclasses import dataclass, replace

from .formas import Forma
from .verbo import TipoVerbo, Verbo


@dataclass(frozen=True)
class Conjugacion:
    escritura: str  # 書いて
    lectura: str  # かいて
    regla: str  # explicación en español de qué regla se aplicó


# ── Godan: la última kana se mueve por las filas あ, い, う, え, お ──
FILAS_GODAN: dict[str, tuple[str, str, str, str, str]] = {
    "う": ("わ", "い", "う", "え", "お"),  # あ → わ: 会わない, no 会あない
    "く": ("か", "き", "く", "け", "こ"),
    "ぐ": ("が", "ぎ", "ぐ", "げ", "ご"),
    "す": ("さ", "し", "す", "せ", "そ"),
    "つ": ("た", "ち", "つ", "て", "と"),
    "ぬ": ("な", "に", "ぬ", "ね", "の"),
    "ぶ": ("ば", "び", "ぶ", "べ", "ぼ"),
    "む": ("ま", "み", "む", "め", "も"),
    "る": ("ら", "り", "る", "れ", "ろ"),
}
A, I, U, E, O = range(5)

# Forma て de godan según la última kana (la forma た sale cambiando て→た, で→だ)
TE_GODAN: dict[str, str] = {
    "う": "って",
    "つ": "って",
    "る": "って",
    "む": "んで",
    "ぶ": "んで",
    "ぬ": "んで",
    "く": "いて",
    "ぐ": "いで",
    "す": "して",
}

# Forma → (fila de la última kana, sufijo)
SUFIJOS_GODAN: dict[Forma, tuple[int, str]] = {
    Forma.MASU: (I, "ます"),
    Forma.MASU_NEGATIVA: (I, "ません"),
    Forma.MASU_PASADA: (I, "ました"),
    Forma.NEGATIVA: (A, "ない"),
    Forma.PASADA_NEGATIVA: (A, "なかった"),
    Forma.POTENCIAL: (E, "る"),
    Forma.VOLITIVA: (O, "う"),
    Forma.PASIVA: (A, "れる"),
    Forma.CAUSATIVA: (A, "せる"),
    Forma.CONDICIONAL_BA: (E, "ば"),
}
