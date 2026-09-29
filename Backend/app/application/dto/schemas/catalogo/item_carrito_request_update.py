from pydantic import BaseModel

class RequestUpdate(BaseModel):
    cantidad: int