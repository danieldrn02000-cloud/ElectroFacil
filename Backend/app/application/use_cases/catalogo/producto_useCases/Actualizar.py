from app.domain.policies.stock_referencia import validar_referencia, porcentaje_referencia
from app.domain.entities.catalogo.producto import Producto as Entidad
from app.domain.ports.catalogo.producto_repository import ProductoRepository as Repository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo

class Actualizar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, cambios: dict, *, rol_responsable: str) -> Entidad:
        autorizar_gestion_catalogo(rol_responsable)
        if not cambios:
            raise ValueError("Envia al menos un cambio")
        permitidos = ('nombre', 'precio', 'categoria_id', 'stock_fisico', 'stock_referencia', 'descripcion', 'valor', 'activo', 'stock_reservado')
        if any(campo not in permitidos for campo in cambios):
            raise ValueError("Campo no modificable")
        if any(valor is None and campo not in ['descripcion', 'valor'] for campo, valor in cambios.items()):
            raise ValueError("El campo no admite null")
        actual = self.repositorio.obtener_para_actualizar(id)
        if actual is None:
            raise LookupError("Registro no encontrado")
        datos = vars(actual).copy()
        datos.update(cambios)
        datos['valor'] = datos['valor'].strip() or None if datos['valor'] is not None else None
        if datos['valor'] is not None and len(datos['valor']) > 100:
            raise ValueError('El valor técnico admite hasta 100 caracteres')
        datos['nombre'] = datos['nombre'].strip()
        if not datos['nombre'] or len(datos['nombre']) > 100 or datos['categoria_id'] <= 0:
            raise ValueError('Nombre y categoria requeridos')
        if not datos['precio'].is_finite() or datos['precio'] <= 0:
            raise ValueError('Precio invalido')
        if datos['stock_fisico'] < 0 or datos['stock_referencia'] < 0 or not 0 <= datos['stock_reservado'] <= datos['stock_fisico']:
            raise ValueError('Existencias invalidas')
        datos['stock_disponible'] = datos['stock_fisico'] - datos['stock_reservado']
        # Solo una edición explícita cambia el umbral, aunque baje el stock físico.
        if 'stock_referencia' in cambios:
            validar_referencia(cambios['stock_referencia'], datos['stock_fisico'])
        datos['porcentaje_escasez'] = porcentaje_referencia(datos['stock_referencia'], datos['stock_fisico'])
        entidad = Entidad(**datos)
        return self.repositorio.actualizar(entidad, id)
