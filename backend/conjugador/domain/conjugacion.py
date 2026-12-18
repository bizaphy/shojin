"""Reglas de conjugación. El corazón del dominio: solo recibe datos y devuelve datos.

Qué hay aquí:
- Conjugacion         → molde inmutable con el resultado: escritura, lectura y regla aplicada.
- CAMBIO_VOCAL_GODAN  → tabla con las 5 versiones (a, i, u, e, o) de la última kana de un godan.
- A, I, U, E, O       → índices (0 a 4) para elegir la vocal dentro de CAMBIO_VOCAL_GODAN.
- TE_GODAN            → tabla de la forma て de godan según su última kana (la た sale de ahí).
- SUFIJOS_GODAN       → tabla que dice, para cada Forma, a qué vocal cambiar la kana y qué sufijo agregar.
- SUFIJOS_ICHIDAN     → tabla del sufijo que se pega a un ichidan después de quitarle る.
- FORMAS_SURU         → tabla del reemplazo completo de する para cada Forma (できる en la potencial).
- SURU_COMO_GODAN_SU  → excepciones: する de un kanji que se conjugan como godan en す (愛する → 愛さない).
- FORMAS_KURU         → tabla con la lectura de la raíz 来 (き, こ o く) y el sufijo para cada Forma.
- conjugar()          → única función pública: según el tipo de verbo, deriva a la función que corresponde.
- _cambiar_final()    → herramienta común: quita N caracteres del final y pega otros, en escritura y lectura.
- _conjugar_ichidan() → quita る y pega el sufijo de SUFIJOS_ICHIDAN.
- _conjugar_suru()    → reemplaza する con FORMAS_SURU; si está en SURU_COMO_GODAN_SU, lo conjuga como godan.
- _conjugar_kuru()    → deja el kanji 来 y cambia solo la lectura de la raíz con FORMAS_KURU.
- _conjugar_godan()   → cambia la vocal de la última kana; て y た usan TE_GODAN; excepciones ある y 行く.

Python puro: este archivo no importa FastAPI, SQLAlchemy ni nada de infraestructura.
"""

from dataclasses import dataclass, replace

from .formas import Forma
from .verbo import TipoVerbo, Verbo


@dataclass(frozen=True)
class Conjugacion:
    escritura: str  # 書いて
    lectura: str  # かいて
    regla: str  # explicación en español de qué regla se aplicó


# ── Godan: para conjugar se cambia la VOCAL de la última kana (la consonante se mantiene) ──
# 書く (ka-ku): la última kana es く (ku). Se cambia la silaba que termina en u por otra silaba con distinta vocal:
#   く → か (ka) → 書かない     く → き (ki) → 書きます     く → け (ke) → 書ける
# Cada fila de la tabla: última kana del verbo → sus 5 versiones en orden a, i, u, e, o.
# Para elegir una versión se usan los índices A, I, U, E, O (definidos abajo):
#   CAMBIO_VOCAL_GODAN["く"][A] → "か"
# En la guía esta tabla se llama FILAS_GODAN (por las "filas" あ, い, う, え, お del silabario).
CAMBIO_VOCAL_GODAN: dict[str, tuple[str, str, str, str, str]] = {
    "う": ("わ", "い", "う", "え", "お"),  # 会う (encontrarse) → 会わない; あ → わ, no 会あない
    "く": ("か", "き", "く", "け", "こ"),  # 書く (escribir) → 書かない
    "ぐ": ("が", "ぎ", "ぐ", "げ", "ご"),  # 泳ぐ (nadar) → 泳がない
    "す": ("さ", "し", "す", "せ", "そ"),  # 話す (hablar) → 話さない
    "つ": ("た", "ち", "つ", "て", "と"),  # 待つ (esperar) → 待たない
    "ぬ": ("な", "に", "ぬ", "ね", "の"),  # 死ぬ (morir) → 死なない
    "ぶ": ("ば", "び", "ぶ", "べ", "ぼ"),  # 遊ぶ (jugar) → 遊ばない
    "む": ("ま", "み", "む", "め", "も"),  # 飲む (beber) → 飲まない
    "る": ("ら", "り", "る", "れ", "ろ"),  # 帰る (volver) → 帰らない
}
A, I, U, E, O = range(5)  # A=0, I=1, U=2, E=3, O=4: posición de cada vocal en la tupla

# Forma て de godan según la última kana
# !!!!(la forma た sale cambiando て→た, で→だ)
TE_GODAN: dict[str, str] = {
    "う": "って",  # 会う → 会って
    "つ": "って",  # 待つ → 待って
    "る": "って",  # 帰る → 帰って
    "む": "んで",  # 飲む → 飲んで
    "ぶ": "んで",  # 遊ぶ → 遊んで
    "ぬ": "んで",  # 死ぬ → 死んで
    "く": "いて",  # 書く → 書いて
    "ぐ": "いで",  # 泳ぐ → 泳いで
    "す": "して",  # 話す → 話して
}

# Forma → (vocal a la que cambia la última kana, sufijo). Ejemplos con 書く (escribir)
SUFIJOS_GODAN: dict[Forma, tuple[int, str]] = {
    Forma.MASU: (I, "ます"),  # 書きます (escribo, formal)
    Forma.MASU_NEGATIVA: (I, "ません"),  # 書きません (no escribo, formal)
    Forma.MASU_PASADA: (I, "ました"),  # 書きました (escribí, formal)
    Forma.NEGATIVA: (A, "ない"),  # 書かない (no escribo)
    Forma.PASADA_NEGATIVA: (A, "なかった"),  # 書かなかった (no escribí)
    Forma.POTENCIAL: (E, "る"),  # 書ける (puedo escribir)
    Forma.VOLITIVA: (O, "う"),  # 書こう (escribamos)
    Forma.PASIVA: (A, "れる"),  # 書かれる (ser escrito)
    Forma.CAUSATIVA: (A, "せる"),  # 書かせる (hacer que escriba)
    Forma.CONDICIONAL_BA: (E, "ば"),  # 書けば (si escribo)
}

# ── Ichidan: se quita る y se agrega el sufijo. Ejemplos con 食べる (comer) ──
SUFIJOS_ICHIDAN: dict[Forma, str] = {
    Forma.MASU: "ます",  # 食べます (como, formal)
    Forma.MASU_NEGATIVA: "ません",  # 食べません (no como, formal)
    Forma.MASU_PASADA: "ました",  # 食べました (comí, formal)
    Forma.NEGATIVA: "ない",  # 食べない (no como)
    Forma.PASADA: "た",  # 食べた (comí)
    Forma.PASADA_NEGATIVA: "なかった",  # 食べなかった (no comí)
    Forma.TE: "て",  # 食べて
    Forma.POTENCIAL: "られる",  # 食べられる (puedo comer)
    Forma.VOLITIVA: "よう",  # 食べよう (comamos)
    Forma.PASIVA: "られる",  # 食べられる (ser comido; igual que la potencial)
    Forma.CAUSATIVA: "させる",  # 食べさせる (hacer que coma)
    Forma.CONDICIONAL_BA: "れば",  # 食べれば (si como)
}

# ── する: se reemplaza する completo. Ejemplos con 勉強する (estudiar) ──
FORMAS_SURU: dict[Forma, str] = {
    Forma.MASU: "します",  # 勉強します (estudio, formal)
    Forma.MASU_NEGATIVA: "しません",  # 勉強しません (no estudio, formal)
    Forma.MASU_PASADA: "しました",  # 勉強しました (estudié, formal)
    Forma.NEGATIVA: "しない",  # 勉強しない (no estudio)
    Forma.PASADA: "した",  # 勉強した (estudié)
    Forma.PASADA_NEGATIVA: "しなかった",  # 勉強しなかった (no estudié)
    Forma.TE: "して",  # 勉強して
    Forma.POTENCIAL: "できる",  # 勉強できる (puedo estudiar; する cambia por completo)
    Forma.VOLITIVA: "しよう",  # 勉強しよう (estudiemos)
    Forma.PASIVA: "される",  # 勉強される (ser estudiado)
    Forma.CAUSATIVA: "させる",  # 勉強させる (hacer que estudie)
    Forma.CONDICIONAL_BA: "すれば",  # 勉強すれば (si estudio)
}

# する de un solo kanji que se conjugan como godan en す: 愛する → 愛さない (no 愛しない)
SURU_COMO_GODAN_SU = frozenset({"愛する", "訳する", "略する"})

# ── 来る: el kanji no cambia, pero su lectura sí (き, こ o く). Ejemplos con 来る (venir) ──
# Cada valor: (cómo se lee la raíz 来, sufijo)
FORMAS_KURU: dict[Forma, tuple[str, str]] = {
    Forma.MASU: ("き", "ます"),  # 来ます (きます, vengo, formal)
    Forma.MASU_NEGATIVA: ("き", "ません"),  # 来ません (きません, no vengo, formal)
    Forma.MASU_PASADA: ("き", "ました"),  # 来ました (きました, vine, formal)
    Forma.NEGATIVA: ("こ", "ない"),  # 来ない (こない, no vengo)
    Forma.PASADA: ("き", "た"),  # 来た (きた, vine)
    Forma.PASADA_NEGATIVA: ("こ", "なかった"),  # 来なかった (こなかった, no vine)
    Forma.TE: ("き", "て"),  # 来て (きて)
    Forma.POTENCIAL: ("こ", "られる"),  # 来られる (こられる, puedo venir)
    Forma.VOLITIVA: ("こ", "よう"),  # 来よう (こよう, vengamos)
    Forma.PASIVA: ("こ", "られる"),  # 来られる (こられる)
    Forma.CAUSATIVA: ("こ", "させる"),  # 来させる (こさせる, hacer que venga)
    Forma.CONDICIONAL_BA: ("く", "れば"),  # 来れば (くれば, si vengo)
}


def conjugar(verbo: Verbo, forma: Forma) -> Conjugacion:
    if verbo.tipo is TipoVerbo.ICHIDAN:
        return _conjugar_ichidan(verbo, forma)  # privadas
    if verbo.tipo is TipoVerbo.SURU:
        return _conjugar_suru(verbo, forma)
    if verbo.tipo is TipoVerbo.KURU:
        return _conjugar_kuru(verbo, forma)
    return _conjugar_godan(verbo, forma)


def _cambiar_final(verbo: Verbo, quitar: int, agregar: str, regla: str) -> Conjugacion:
    """Quita `quitar` caracteres del final y agrega `agregar`, en escritura y lectura."""
    return Conjugacion(
        escritura=verbo.forma_diccionario[:-quitar] + agregar,
        lectura=verbo.kana[:-quitar] + agregar,
        regla=regla,
    )


def _conjugar_ichidan(verbo: Verbo, forma: Forma) -> Conjugacion:
    sufijo = SUFIJOS_ICHIDAN[forma]
    return _cambiar_final(verbo, 1, sufijo, f"Ichidan: se quita る y se agrega {sufijo}.")


def _conjugar_suru(verbo: Verbo, forma: Forma) -> Conjugacion:
    # Algunos する de un solo kanji se conjugan como el godan en す:
    # 愛する → 愛さない, 愛せる (no 愛しない, 愛できる)
    if verbo.forma_diccionario in SURU_COMO_GODAN_SU:
        como_godan = replace(
            verbo, forma_diccionario=verbo.forma_diccionario[:-1], kana=verbo.kana[:-1], tipo=TipoVerbo.GODAN
        )
        resultado = _conjugar_godan(como_godan, forma)
        regla = f"{verbo.forma_diccionario} se conjuga como el godan {como_godan.forma_diccionario}. " + resultado.regla
        return replace(resultado, regla=regla)

    reemplazo = FORMAS_SURU[forma]
    return _cambiar_final(verbo, 2, reemplazo, f"Irregular する: する pasa a {reemplazo}.")


def _conjugar_kuru(verbo: Verbo, forma: Forma) -> Conjugacion:
    raiz, sufijo = FORMAS_KURU[forma]
    return Conjugacion(
        escritura=verbo.forma_diccionario[:-1] + sufijo,  # 来る → 来 + ない
        lectura=verbo.kana[:-2] + raiz + sufijo,  # くる → こ + ない
        regla=f"Irregular 来る: la raíz se lee {raiz} y se agrega {sufijo}.",
    )


def _conjugar_godan(verbo: Verbo, forma: Forma) -> Conjugacion:
    final = verbo.kana[-1]

    # Excepción: ある no tiene あらない; su negativa es ない
    if verbo.forma_diccionario == "ある" and forma in (Forma.NEGATIVA, Forma.PASADA_NEGATIVA):
        sufijo = "ない" if forma is Forma.NEGATIVA else "なかった"
        return Conjugacion(sufijo, sufijo, f"Excepción: la negativa de ある es {sufijo}.")

    if forma in (Forma.TE, Forma.PASADA):
        te = TE_GODAN[final]
        # Excepción: 行く hace 行って, no 行いて
        if verbo.forma_diccionario.endswith("行く") and verbo.kana.endswith("いく"):
            te = "って"
            regla = "Excepción: 行く hace 行って (no 行いて)."
        else:
            regla = f"Godan en {final}: {final} → {te}."
        if forma is Forma.PASADA:
            te = te[:-1] + ("だ" if te.endswith("で") else "た")
            regla += " Para el pasado, て → た (で → だ)."
        return _cambiar_final(verbo, 1, te, regla)

    fila, sufijo = SUFIJOS_GODAN[forma]
    nueva = CAMBIO_VOCAL_GODAN[final][fila]
    regla = f"Godan en {final}: {final} → {nueva} y se agrega {sufijo}."
    if final == "う" and fila == A:
        regla += " Ojo: う pasa a わ, no a あ."
    return _cambiar_final(verbo, 1, nueva + sufijo, regla)
