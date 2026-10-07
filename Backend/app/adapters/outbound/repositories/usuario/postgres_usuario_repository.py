from app.domain.ports.usuario.usuario_repository import UsuarioRepository
from app.domain.entities.usuario.usuario import Usuario
from app.infrastructure.database.models.usuario.usuario import UsuarioModel

class PostgresUsuarioRepository(UsuarioRepository):
    def __init__(self,db): 
        self.db= db
##########################################################################
    def obtener_todos(self):
        usuarios_model=self.db.query(  #consultar base de datos con query y asignamos a una variable que se llama usuarios_model
            UsuarioModel     #la tabla que queremos consultar
        ).filter(UsuarioModel.estado != "baja")   #filtra si el usuario está activo

        usuarios=[]   #arreglo de objetos de usuario

        for u in usuarios_model:   #recorrer posiciones en el arreglo
            usuarios.append(  #agregar objeto a la lista
            Usuario(    #asignar objeto Usuario
                registro = u.registro,
                nombre = u.nombre,
                apellidos = u.apellidos,
                correo = u.correo,
                rol = u.rol,
                estado = u.estado,
                password_hash = u.password_hash,
                creado_en = u.creado_en
            )
        )
        return usuarios
##########################################################################
    def crear(self, usuario: Usuario) -> Usuario:
        modelo = UsuarioModel(
            registro = usuario.registro,
            nombre = usuario.nombre,
            apellidos = usuario.apellidos,
            correo = usuario.correo,
            rol = usuario.rol,
            estado = usuario.estado,
            password_hash = usuario.password_hash,
            creado_en = usuario.creado_en
        )

        try:
            self.db.add(modelo)
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise

        return Usuario(
            registro = modelo.registro,
            nombre = modelo.nombre,
            apellidos = modelo.apellidos,
            correo = modelo.correo,
            rol = modelo.rol,
            estado = modelo.estado,
            password_hash = modelo.password_hash,
            creado_en = modelo.creado_en
        )
################################
    def obtener_por_id(self, id:int):
        modelo = self.db.query(UsuarioModel).filter(UsuarioModel.registro == id).filter(UsuarioModel.estado!="baja").first()

        if modelo is None:
            return False

        return Usuario(
            registro = modelo.registro,
            nombre = modelo.nombre,
            apellidos = modelo.apellidos,
            correo = modelo.correo,
            rol = modelo.rol,
            estado = modelo.estado,
            password_hash = modelo.password_hash,
            creado_en = modelo.creado_en
        )
#################################################
    def actualizar(self, usuario: Usuario, registro: int):
        modelo = self.db.query(UsuarioModel).filter(UsuarioModel.registro == registro).filter(UsuarioModel.estado!="baja").first() 

        if modelo is None:
            return False

        modelo.nombre = usuario.nombre
        modelo.apellidos = usuario.apellidos
        modelo.correo = usuario.correo
        modelo.rol = usuario.rol
        modelo.password_hash = usuario.password_hash

        self.db.commit()
        self.db.refresh(modelo)

        return Usuario(
            registro = modelo.registro,
            nombre = modelo.nombre,
            apellidos = modelo.apellidos,
            correo = modelo.correo,
            rol = modelo.rol,
            estado = modelo.estado,
            password_hash = modelo.password_hash,
            creado_en = modelo.creado_en
        )
##########################################################################
    def eliminar(self, registro: int):
        modelo = self.db.query(UsuarioModel).filter(UsuarioModel.registro == registro).first() 

        if modelo is None:
            return False

        modelo.estado = "baja"
        self.db.commit()
        self.db.refresh(modelo)

        return True
        