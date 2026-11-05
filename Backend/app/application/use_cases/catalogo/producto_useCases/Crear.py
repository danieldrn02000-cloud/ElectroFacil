from app.domain.entities.catalogo.producto import Producto as Entidad
from app.domain.ports.catalogo.producto_repository import ProductoRepository as Repository
from decimal import Decimal
from app.domain.policies.stock_referencia import validar_referencia, porcentaje_referencia
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        nombre: str,
        precio: Decimal,
        categoria_id: int,
        stock_fisico: int,
        descripcion: str | None = None,
        imagen_url: str | None = None,
        doc_tecnico_url: str | None = None,
        stock_referencia: int | None = None,
        activo: bool = True,
        *, rol_responsable: str,
        valor: str | None = None,
    ) -> Entidad:
        autorizar_gestion_catalogo(rol_responsable)
        datos = {
            "valor": valor.strip() or None if valor is not None else None,
            "nombre": nombre,
            "precio": precio,
            "categoria_id": categoria_id,
            "stock_fisico": stock_fisico,
            "descripcion": descripcion,
            "imagen_url": imagen_url,
            "doc_tecnico_url": doc_tecnico_url,
            "porcentaje_escasez": Decimal("0"),
            "activo": activo,
        }
        datos["stock_reservado"] = 0
        if datos['valor'] is not None and len(datos['valor']) > 100:
            raise ValueError('El valor técnico admite hasta 100 caracteres')
        datos['nombre'] = datos['nombre'].strip()
        if not datos['nombre'] or len(datos['nombre']) > 100 or datos['categoria_id'] <= 0:
            raise ValueError('Nombre y categoria requeridos')
        
        if not datos['precio'].is_finite() or datos['precio'] <= 0:
            raise ValueError('Precio invalido')
        if datos['stock_fisico'] < 0 :
            raise ValueError('Existencias invalidas')

        datos['stock_referencia'] = validar_referencia(stock_fisico * 15 // 100 if stock_referencia is None else stock_referencia, stock_fisico)
        datos['porcentaje_escasez'] = porcentaje_referencia(datos['stock_referencia'], stock_fisico)
        datos['stock_disponible'] = datos['stock_fisico'] - datos['stock_reservado']
        datos["id"] = None
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
