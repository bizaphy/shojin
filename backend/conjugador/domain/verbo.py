"""Entidad Verbo y su clasificación (godan, ichidan, する, 来る).

Qué hay aquí:
- Nivel y TipoVerbo   → define listas cerradas de opciones con Enum.
- Constantes          → define tablas de consulta para validar y clasificar verbos.
- clasificar()        → decide el tipo de verbo (godan, ichidan, する, 来る) según filtros en orden.
- Verbo               → molde inmutable con los 6 datos de un verbo.
- Verbo.crear()       → valida los datos (lanza VerboInvalido si fallan) y calcula el tipo con clasificar().

Python puro: este archivo no importa FastAPI, SQLAlchemy ni nada de infraestructura.
"""

from dataclasses import dataclass
from enum import Enum

# del mismo paquete
from .errores import VerboInvalido


class Nivel(str, Enum):
    N5 = "n5"
    N4 = "n4"
    N3 = "n3"


class TipoVerbo(str, Enum):
    GODAN = "godan"  # 書く, 飲む, 帰る...: la última kana cambia de fila
    ICHIDAN = "ichidan"  # 食べる, 見る...: se quita る y se agrega el sufijo
    SURU = "suru"  # する y compuestos (勉強する)
    KURU = "kuru"  # 来る: cambia la lectura de la raíz (く/き/こ)


# Kana con las que puede terminar un verbo en forma de diccionario (fila う)
FINALES_VALIDOS = frozenset("うくぐすつぬぶむる")

# Si la kana antes de る es de fila い o え, el verbo "parece" ichidan
KANA_FILA_I_E = frozenset("いきぎしじちぢにひびぴみりえけげせぜてでねへべぺめれ")

# Godan que parecen ichidan. Se busca por kanji y no por kana porque
# 帰る/変える (かえる) y 切る/着る (きる) se leen igual y son de tipos distintos.
GODAN_QUE_PARECEN_ICHIDAN = frozenset(
    {
        "帰る",
        "切る",
        "知る",
        "入る",
        "走る",
        "滑る",
        "散る",
        "握る",
        "減る",
        "要る",
        "限る",
        "喋る",
        "蹴る",
        "参る",
        "焦る",
        "茂る",
        "照る",
        "練る",
        "混じる",
        "陥る",
    }
)


def clasificar(forma_diccionario: str, kana: str) -> TipoVerbo:
    """Decide el tipo de verbo a partir de su forma de diccionario y su lectura."""
    if forma_diccionario.endswith("来る") and kana.endswith("くる"):
        return TipoVerbo.KURU
    if forma_diccionario.endswith("する"):
        return TipoVerbo.SURU
    if not kana.endswith("る") or len(kana) < 2:
        return TipoVerbo.GODAN
    if forma_diccionario in GODAN_QUE_PARECEN_ICHIDAN:
        return TipoVerbo.GODAN
    if kana[-2] in KANA_FILA_I_E:
        return TipoVerbo.ICHIDAN
    return TipoVerbo.GODAN


# molde -- "un Verbo (objeto, instancia), cuando exista, tendrá estos 6 datos"
# @dataclass genera __init__ a partir de los campos; frozen=True = inmutable
@dataclass(frozen=True)
class Verbo:
    forma_diccionario: str  # 書く (con kanji)
    kana: str  # かく
    romaji: str  # kaku
    significado: str
    nivel: Nivel
    tipo: TipoVerbo

    # controles, metodo fabrica @classmethod: se llama sobre la clase (Verbo.crear(...)), no sobre un objeto y recibe cls, no self.
    @classmethod
    def crear(cls, forma_diccionario: str, kana: str, romaji: str, significado: str, nivel: Nivel) -> "Verbo":
        """Valida los datos y clasifica el verbo. Es la única forma de construir uno."""
        if not forma_diccionario or not kana:
            raise VerboInvalido("El verbo necesita escritura y lectura.")
        if kana[-1] not in FINALES_VALIDOS:
            raise VerboInvalido(f"{forma_diccionario}: la lectura debe terminar en fila う.")
        if forma_diccionario[-1] != kana[-1]:
            raise VerboInvalido(f"{forma_diccionario}: escritura y lectura deben terminar igual.")
        return cls(
            forma_diccionario=forma_diccionario,
            kana=kana,
            romaji=romaji,
            significado=significado,
            nivel=nivel,
            tipo=clasificar(forma_diccionario, kana),
        )
