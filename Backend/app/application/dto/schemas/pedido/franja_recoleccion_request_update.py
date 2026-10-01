from pydantic import BaseModel

class FranjaRecoleccionRequestUpdate(BaseModel):
    cantidad: int
    

    