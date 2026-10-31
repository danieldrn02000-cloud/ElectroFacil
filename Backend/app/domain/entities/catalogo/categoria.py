class Categoria:
    def __init__(self, 
    id: None, 
    nombre: str,
    activa:bool,
    icono_url: str | None = None
    ):
        self.id = id
        self.nombre = nombre
        self.activa = activa
        self.icono_url = icono_url

#notas:
#usamos none porque el id lo va a a proporcionar la base de datos, no el usuario.
# usamos self porque representa el objeto concreto que está ejecutando el método.
#Esto permite que cada producto conserve sus propios datos
#Si no se usa self, solo reasignas una variable local. Despues acceder a el causaria un error porque ese atributo nunca se creó.