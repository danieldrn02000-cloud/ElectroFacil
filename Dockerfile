#PAQUETE DE FRONTEND
FROM node:22-bookworm-slim AS frontend 
#establece la carpeta de trabajo dentro de esa etapa. Los siguiente comandos se ejecutan alli
WORKDIR /frontend 
#Copia package.json y .lock, e instala las dependencias
COPY Frontend/electrofacil-frontend/package*.json ./
RUN npm ci
#Copia el codigo react
COPY Frontend/electrofacil-frontend/ ./
#ARG recibe la clave pública de MP, y ENV indica al front que sus solicitudes deben dirigirse a /api dentro del mismo dominio
ARG VITE_MP_PUBLIC_KEY 
ENV VITE_API_URL=/api
#vite transforma react en archivos listos para servir: html, css, js e imagenes. El resultado queda en /front/dist
RUN npm run build

#PAQUETE DE BACKEND
FROM python:3.12-slim AS app 
#1- Hace que los mensajes de py aparezcan inmediatamente en los logs
#2- Evita generar archivos de caché .pyc
#3- Permte reconocer los encabezados que envia el proxy (programa intermediario)
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 FORWARDED_ALLOW_IPS=*
#se establece /app como carpeta de trabajo y se instalan las dependencias del back:
WORKDIR /app
COPY Backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
#copia el backend y recupera unicamente el front comíla desde la primera etapa
COPY Backend/ ./
COPY --from=frontend /frontend/dist ./frontend-dist
#este código se ejecuta al arrancar el servidor
CMD ["sh", "-c", "exec uvicorn app.railway:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --proxy-headers"]
