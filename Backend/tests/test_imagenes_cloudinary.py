"""Sin credenciales reales: validación, sustitución transaccional y límites del almacén."""
from io import BytesIO
import os
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from PIL import Image
from pypdf import PdfWriter
from fastapi import HTTPException, UploadFile
from app.adapters.outbound.archivos.imagenes_cloudinary import DocumentosCloudinary, ImagenesCloudinary, IconosCloudinary, ErrorCloudinary
from app.application.use_cases.catalogo.producto_useCases.GuardarDocumento import GuardarDocumento
from app.application.use_cases.catalogo.producto_useCases.GuardarImagen import GuardarImagen
os.environ.setdefault('DATABASE_URL','sqlite:///:memory:')
from app.adapters.inbound.api.routes.catalogo import producto_router, categoria_router


class CloudinaryTests(unittest.TestCase):
    def setUp(self):
        entorno = patch.dict(os.environ, {'CLOUDINARY_CLOUD_NAME':'qa-cloud', 'CLOUDINARY_API_KEY':'qa-key',
            'CLOUDINARY_API_SECRET':'qa-secret','CLOUDINARY_FOLDER':'electrofacil','CLOUDINARY_URL':''})
        entorno.start(); self.addCleanup(entorno.stop)
        subida = patch('cloudinary.uploader.upload', side_effect=self.respuesta)
        self.subir=subida.start(); self.addCleanup(subida.stop)
        borrado=patch('cloudinary.uploader.destroy', return_value={'result':'ok'})
        self.borrar=borrado.start(); self.addCleanup(borrado.stop)
        archivo=BytesIO(); Image.new('RGB',(10,12),'red').save(archivo,format='PNG')
        self.png=archivo.getvalue()
        self.anterior='https://res.cloudinary.com/qa-cloud/image/upload/v123/electrofacil/productos/'+'a'*32+'.webp'
        self.almacen=ImagenesCloudinary()

    def respuesta(self, archivo, **opciones):
        self.datos_subidos=archivo.read()
        return {'public_id':opciones['public_id'], 'secure_url':
            f'https://res.cloudinary.com/qa-cloud/image/upload/v123/{opciones["public_id"]}.{opciones["format"]}'}

    @staticmethod
    def crear_pdf(con_password=False):
        escritor = PdfWriter()
        escritor.add_blank_page(width=100, height=100)
        escritor.add_blank_page(width=200, height=200)
        if con_password:
            escritor.encrypt('qa')
        with BytesIO() as salida:
            escritor.write(salida)
            return salida.getvalue()

    def test_endpoint_pdf_subido_a_cloudinary_y_referencia_anterior_retirada_tras_commit(self):
        contenido = self.crear_pdf()
        archivo = UploadFile(file=BytesIO(contenido), filename='ficha.pdf')
        repo = Mock()
        id_anterior = 'electrofacil/documentos/' + 'a' * 32
        url_anterior = f'https://res.cloudinary.com/qa-cloud/image/upload/v123/{id_anterior}.pdf'

        def confirmar(id_producto, referencia):
            self.borrar.assert_not_called()
            return {'id': id_producto, 'doc_tecnico_url': referencia}, url_anterior

        repo.actualizar_documento.side_effect = confirmar
        with patch.object(producto_router, 'PostgresRepository', return_value=repo):
            producto = producto_router.guardar_documento(1, archivo, db=Mock(),
                                                          identidad=SimpleNamespace(rol='trabajador'))

        self.assertRegex(producto['doc_tecnico_url'],
                         r'^https://res.cloudinary.com/qa-cloud/image/upload/v123/electrofacil/documentos/[0-9a-f]{32}\.pdf$')
        self.assertEqual(self.datos_subidos, contenido)
        self.assertEqual(self.subir.call_args.kwargs['resource_type'], 'image')
        self.assertEqual(self.subir.call_args.kwargs['format'], 'pdf')
        self.assertEqual(self.borrar.call_args.args, (id_anterior,))
        self.assertTrue(archivo.file.closed)

    def test_pdf_invalido_o_cifrado_no_llega_a_cloudinary(self):
        for contenido in [b'no es PDF', b'%PDF-1.5\n', self.crear_pdf(con_password=True)]:
            with self.subTest(contenido=contenido[:10]), self.assertRaises(ValueError):
                DocumentosCloudinary().guardar(contenido)
        self.subir.assert_not_called()

    def test_error_bd_en_pdf_retira_el_nuevo_y_ninguna_referencia_ajena(self):
        repo = Mock()
        repo.actualizar_documento.side_effect = RuntimeError('BD')
        almacen = DocumentosCloudinary()
        with self.assertRaisesRegex(RuntimeError, 'BD'):
            GuardarDocumento(repo, almacen).ejecutar(1, self.crear_pdf(), rol_responsable='trabajador')
        almacen.eliminar('/media/documentos/' + 'a' * 32 + '.pdf')
        almacen.eliminar('https://res.cloudinary.com/otra-cuenta/image/upload/v123/electrofacil/documentos/' + 'a' * 32 + '.pdf')
        self.borrar.assert_called_once()
        self.assertEqual(self.borrar.call_args.args[0], self.subir.call_args.kwargs['public_id'])

    def test_foto_normalizada_y_subida_firmada_en_memoria(self):
        url=self.almacen.guardar(self.png)
        self.assertRegex(url,r'^https://res.cloudinary.com/qa-cloud/image/upload/v123/electrofacil/productos/[0-9a-f]{32}\.webp$')
        with Image.open(BytesIO(self.datos_subidos)) as imagen:
            self.assertEqual(imagen.format,'WEBP'); self.assertEqual(imagen.size,(10,12)); self.assertFalse(imagen.getexif())
        opciones=self.subir.call_args.kwargs
        self.assertEqual(opciones['api_secret'],'qa-secret'); self.assertFalse(opciones['overwrite'])
        self.assertEqual(opciones['timeout'],20)

    def test_svg_estatico_y_rechazo_antes_de_subir(self):
        url=IconosCloudinary().guardar(b'<svg xmlns="http://www.w3.org/2000/svg"><circle cx="5" cy="5" r="3"/></svg>')
        self.assertIn('/iconos/',url); self.assertTrue(url.endswith('.svg'))
        for datos in [b'', b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>',
                      b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>', b'<!DOCTYPE svg><svg/>']:
            with self.assertRaises(ValueError): IconosCloudinary().guardar(datos)
        with self.assertRaises(ValueError): self.almacen.guardar(b'esto no es una foto')
        self.assertEqual(self.subir.call_count,1)

    def test_configuracion_incompleta_y_url_alternativa(self):
        with patch.dict(os.environ,{'CLOUDINARY_API_SECRET':''}):
            with self.assertRaises(ErrorCloudinary) as error: self.almacen.guardar(self.png)
        self.assertEqual(error.exception.estado_http,503); self.subir.assert_not_called()
        with patch.dict(os.environ,{'CLOUDINARY_CLOUD_NAME':'','CLOUDINARY_API_KEY':'','CLOUDINARY_API_SECRET':'',
                                     'CLOUDINARY_URL':'cloudinary://qa-key:qa-secret@qa-cloud'}):
            self.assertTrue(ImagenesCloudinary().guardar(self.png).startswith('https://'))

    def test_fallo_proveedor_no_expone_secretos_ni_actualiza_referencia(self):
        self.subir.side_effect=RuntimeError('respuesta privada qa-secret')
        repo=Mock(); repo.obtener_por_id.return_value=object()
        with self.assertLogs('app.adapters.outbound.archivos.imagenes_cloudinary',level='ERROR') as logs:
            with self.assertRaises(ErrorCloudinary) as error:
                GuardarImagen(repo,self.almacen).ejecutar(1,self.png,rol_responsable='trabajador')
        self.assertNotIn('qa-secret',str(error.exception)); self.assertNotIn('qa-secret',''.join(logs.output))
        self.assertEqual(error.exception.codigo,'CLOUDINARY_SUBIDA_FALLIDA')
        repo.actualizar_imagen.assert_not_called(); self.borrar.assert_not_called()

    def test_sustituir_elimina_anterior_solo_despues_del_commit(self):
        repo=Mock(); repo.obtener_por_id.return_value=object()
        def commit(id, referencia):
            self.borrar.assert_not_called()
            return {'id':id,'imagen_url':referencia}, self.anterior
        repo.actualizar_imagen.side_effect=commit
        producto=GuardarImagen(repo,self.almacen).ejecutar(1,self.png,rol_responsable='administrador')
        self.assertNotEqual(producto['imagen_url'],self.anterior)
        self.assertEqual(self.borrar.call_args.args[0],'electrofacil/productos/'+'a'*32)

    def test_fallo_bd_retira_solo_la_nueva_y_preserva_anterior(self):
        repo=Mock(); repo.obtener_por_id.return_value=object(); repo.actualizar_imagen.side_effect=RuntimeError('BD')
        with self.assertRaisesRegex(RuntimeError,'BD'):
            GuardarImagen(repo,self.almacen).ejecutar(1,self.png,rol_responsable='trabajador')
        self.assertEqual(self.borrar.call_args.args[0],self.subir.call_args.kwargs['public_id'])
        self.assertNotEqual(self.borrar.call_args.args[0],'electrofacil/productos/'+'a'*32)

    def test_limpieza_fallida_no_invalida_actualizacion_confirmada(self):
        repo=Mock(); repo.obtener_por_id.return_value=object(); repo.actualizar_imagen.return_value=({'id':1},self.anterior)
        self.borrar.side_effect=RuntimeError('proveedor caído')
        with self.assertLogs(level='WARNING'):
            self.assertEqual(GuardarImagen(repo,self.almacen).ejecutar(1,self.png,rol_responsable='trabajador'),{'id':1})

    def test_no_elimina_urls_ajenas_ni_archivos_locales(self):
        for referencia in [None,'/media/productos/'+'a'*32+'.webp',self.anterior.replace('qa-cloud','otra-cuenta'),
                           self.anterior.replace('/electrofacil/','/otra-app/'),self.anterior+'?x=1',
                           self.anterior.replace('res.cloudinary.com','example.test'), 'https://[invalido']:
            self.almacen.eliminar(referencia)
        self.borrar.assert_not_called()
        self.almacen.eliminar(self.anterior); self.borrar.assert_called_once()

    def test_respuesta_invalida_nunca_se_guarda_y_limpia_su_propio_id(self):
        self.subir.side_effect=lambda archivo,**opciones:{'public_id':opciones['public_id'],'secure_url':'https://example.test/ajena.webp'}
        with self.assertRaises(ErrorCloudinary): self.almacen.guardar(self.png)
        self.assertEqual(self.borrar.call_args.args[0],self.subir.call_args.kwargs['public_id'])

    def test_permisos_y_existencia_antes_de_subida(self):
        repo=Mock();repo.obtener_por_id.return_value=None
        with self.assertRaises(PermissionError): GuardarImagen(repo,self.almacen).ejecutar(1,self.png,rol_responsable='cliente')
        with self.assertRaises(LookupError): GuardarImagen(repo,self.almacen).ejecutar(1,self.png,rol_responsable='trabajador')
        self.subir.assert_not_called()

    def test_rutas_traducen_error_del_almacen_y_cierran_archivo(self):
        for api, funcion, campo, contenido, clase in [
            (producto_router,'guardar_imagen','imagen',self.png,'ImagenesCloudinary'),
            (producto_router,'guardar_documento','documento',self.crear_pdf(),'DocumentosCloudinary'),
            (categoria_router,'guardar_icono','icono',b'<svg xmlns="http://www.w3.org/2000/svg"/>','IconosCloudinary')]:
            archivo=UploadFile(file=BytesIO(contenido),filename='qa')
            repo=Mock(); repo.obtener_por_id.return_value=object()
            ruta_clase=('app.adapters.outbound.archivos.imagenes_cloudinary.'+clase if clase=='IconosCloudinary' else producto_router.__name__+'.'+clase)
            with patch(api.__name__+'.PostgresRepository',return_value=repo),patch(ruta_clase) as almacen:
                almacen.return_value.guardar.side_effect=ErrorCloudinary('CLOUDINARY_SUBIDA_FALLIDA')
                with self.assertRaises(HTTPException) as error:
                    getattr(api,funcion)(1,**{campo:archivo},db=Mock(),identidad=SimpleNamespace(rol='trabajador'))
            self.assertEqual(error.exception.status_code,502); self.assertTrue(archivo.file.closed)
