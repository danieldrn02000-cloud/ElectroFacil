class Usuario:
    def __init__(
            self, 
            registro: None, 
            nombre: str,
            apellidos: str,
            password_hash: str,
            correo: str,
            rol: str,
            estado: str,
            creado_en: str,
            suspendido_hasta=None,
            ):
        self.registro = registro
        self.nombre = nombre
        self.correo = correo
        self.rol = rol
        self.apellidos = apellidos
        self.password_hash = password_hash
        self.estado = estado
        self.creado_en = creado_en
        self.suspendido_hasta = suspendido_hasta

