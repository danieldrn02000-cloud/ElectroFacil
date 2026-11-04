from datetime import timedelta


# Reglas de sanción; el repositorio vuelve a comprobarlas con el usuario bloqueado.
def validar_restriccion(accion, motivo, dias):
    if accion not in {"suspender", "baja"}:
        raise ValueError("Selecciona suspensión o baja.")
    
    if not isinstance(motivo, str) or not motivo.strip() or len(motivo) > 2000:
        raise ValueError("Escribe el motivo de la suspensión o baja, hasta 2000 caracteres.")
    
    if accion == "suspender" and (type(dias) is not int or not 1 <= dias <= 30):
        raise ValueError("El periodo de suspensión debe ser de 1 a 30 días.")
    
    if accion == "baja" and dias is not None:
        raise ValueError("La baja no tiene periodo de suspensión.")


def nuevo_estado(usuario, accion, dias, hoy):
    if accion in {"suspender", "baja"}:
        if usuario.estado != "activo":
            raise ValueError("El usuario ya está suspendido o de baja. Anula la restricción antes de aplicar otra.")
        return ("suspendido", hoy + timedelta(days=dias)) if accion == "suspender" else ("baja", None)
    
    if accion == "reactivar":
        if usuario.estado not in {"suspendido", "baja"}:
            raise ValueError("El usuario ya está activo.")
        return "activo", None
    
    if accion == "cerrar_sesiones":
        return usuario.estado, usuario.suspendido_hasta
    raise ValueError("Operación administrativa no válida.")
