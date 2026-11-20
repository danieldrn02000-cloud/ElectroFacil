import unittest
from unittest.mock import Mock
from types import SimpleNamespace
from fastapi import HTTPException
from app.application.use_cases.miscelaneos.sugerencias_UC.Crear import Crear
from app.domain.ports.miscelaneos.sugerencias_repository import SugerenciaRepository
from app.domain.policies.lenguaje_sugerencia import validar_lenguaje_sugerencia, LenguajeSugerenciaInapropiado


class LenguajeSugerenciasTests(unittest.TestCase):
    def test_palabras_expresiones_y_variantes_se_rechazan_antes_de_persistir(self):
        textos=['Son unos pendejos', 'Qué servicio tan PENDEJO', 'Eres un imbécil',
            'Chinga tu madre', 'chinga\ntu madre', 'no\t tienes   madre',
            'p3nd3j0', 'p.e.n.d.e.j.o', 'p e n d e j o', 'p\u200bendejo',
            'ｐｅｎｄｅｊｏ', 'pinche atención', 'No mames', 'Eres un güey']
        repo=Mock(spec=SugerenciaRepository)
        for texto in textos:
            with self.subTest(texto=texto),self.assertRaises(LenguajeSugerenciaInapropiado):
                Crear(repo).ejecutar(texto,rol_responsable='cliente')
        repo.crear.assert_not_called()

    def test_criticas_y_palabras_validas_no_se_bloquean_por_fragmentos(self):
        textos=['La atención fue mala y el pedido llegó tarde.',
            'La tarjeta madre está dañada.', 'La disputa no se resolvió.',
            'La reputación de la tienda podría mejorar.', 'La computadora se apaga.',
            'Me gustaría que abrieran más temprano.', 'Hay que acumular más existencias.',
            'El documento está incompleto y el precio es alto.']
        for texto in textos:
            with self.subTest(texto=texto):validar_lenguaje_sugerencia(texto)

    def test_conserva_texto_aceptado_con_acentos_y_sin_identidad_en_entidad(self):
        repo=Mock(spec=SugerenciaRepository)
        repo.crear.side_effect=lambda entidad:entidad
        resultado=Crear(repo).ejecutar('  ¡Atención rápida!\nMás variedad, por favor.  ',rol_responsable='cliente')
        self.assertEqual(resultado.opinion,'¡Atención rápida!\nMás variedad, por favor.')
        self.assertEqual(set(vars(resultado)),{'opinion','fecha','id'})
        repo.crear.assert_called_once()

    def test_rechazo_no_bloquea_un_envio_corregido(self):
        repo=Mock(spec=SugerenciaRepository)
        with self.assertRaises(LenguajeSugerenciaInapropiado):
            Crear(repo).ejecutar('Eres un pendejo',rol_responsable='cliente')
        Crear(repo).ejecutar('La atención necesita mejorar.',rol_responsable='cliente')
        repo.crear.assert_called_once()

    def test_permisos_y_limites_siguen_aplicando(self):
        repo=Mock(spec=SugerenciaRepository)
        for rol in ['administrador','trabajador']:
            with self.assertRaises(PermissionError):Crear(repo).ejecutar('Texto normal',rol_responsable=rol)
        for texto in ['   ','a'*5001]:
            with self.assertRaises(ValueError):Crear(repo).ejecutar(texto,rol_responsable='cliente')
        repo.crear.assert_not_called()

    def test_ruta_devuelve_rechazo_identificable_y_tono_rojo_sin_guardar(self):
        from app.adapters.inbound.api.routes.miscelaneos.sugerencias_router import crear
        from app.application.dto.schemas.miscelaneos.sugerencia_request import SugerenciaRequest
        db=Mock()
        with self.assertRaises(HTTPException) as fallo:
            crear(SugerenciaRequest(opinion='Son unos pendejos'),db=db,identidad=SimpleNamespace(rol='cliente'))
        self.assertEqual(fallo.exception.status_code,422)
        self.assertEqual(fallo.exception.detail['codigo'],'SUGERENCIA_LENGUAJE_INAPROPIADO')
        self.assertEqual(fallo.exception.detail['tono'],'peligro')
        self.assertNotIn('pendejos',fallo.exception.detail['mensaje'])
        db.add.assert_not_called();db.commit.assert_not_called()
