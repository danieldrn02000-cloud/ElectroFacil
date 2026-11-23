import re
import unicodedata
from pathlib import Path

from better_profanity import Profanity


class LenguajeSugerenciaInapropiado(ValueError):
    def __init__(self):
        super().__init__('Tu sugerencia contiene lenguaje inapropiado. Modifica las palabras o expresiones ofensivas para poder enviarla.')


def _normalizar(texto):
    texto = unicodedata.normalize('NFKD', unicodedata.normalize('NFKC', texto).casefold())
    texto = ''.join(c for c in texto if not unicodedata.combining(c) and unicodedata.category(c) != 'Cf')

    # Recuperar palabras escritas letra por letra; conservar separados los términos normales.
    texto = re.sub(r'(?<!\w)(?:[a-z0-9][.\s_*-]+){2,}[a-z0-9](?!\w)',
                    lambda m: re.sub(r'[.\s_*-]+', '', m.group()), texto)
    return ' '.join(texto.split())


_ruta = Path(__file__).with_name('palabras_inapropiadas_mx.txt')

_terminos = sorted({_normalizar(linea.strip()) for linea in _ruta.read_text(encoding='utf-8').splitlines()
                    if linea.strip() and not linea.lstrip().startswith('#')})
_filtro = Profanity(_terminos)


# se valida conforme al texto
def validar_lenguaje_sugerencia(texto):   
    # La normalización solo se usa para detectar; nunca guardar una opinión alterada o censurada.
    if _filtro.contains_profanity(_normalizar(texto)):
        raise LenguajeSugerenciaInapropiado()
