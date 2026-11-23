"""Cliente GET mínimo para pruebas ASGI sin dependencias HTTP adicionales."""
import asyncio
import json
from types import SimpleNamespace
from urllib.parse import urlsplit


class ClienteASGI:
    def __init__(self, app): self.app=app
    def __enter__(self): return self
    def __exit__(self, *args): pass

    def get(self, url):
        direccion=urlsplit(url)
        mensajes=[]
        async def recibir(): return {'type':'http.request','body':b'','more_body':False}
        async def enviar(mensaje): mensajes.append(mensaje)
        scope={'type':'http','asgi':{'version':'3.0'},'http_version':'1.1','method':'GET',
               'scheme':'http','path':direccion.path,'raw_path':direccion.path.encode(),
               'root_path':'','query_string':direccion.query.encode(),'headers':[],
               'client':('127.0.0.1',1234),'server':('test',80)}
        asyncio.run(self.app(scope,recibir,enviar))
        inicio=next(m for m in mensajes if m['type']=='http.response.start')
        cuerpo=b''.join(m.get('body',b'') for m in mensajes if m['type']=='http.response.body').decode()
        return SimpleNamespace(status_code=inicio['status'],headers={k.decode():v.decode() for k,v in inicio['headers']},
                               text=cuerpo,json=lambda:json.loads(cuerpo))
