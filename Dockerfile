FROM node:22-bookworm-slim AS frontend
WORKDIR /frontend
COPY Frontend/electrofacil-frontend/package*.json ./
RUN npm ci
COPY Frontend/electrofacil-frontend/ ./
ARG VITE_MP_PUBLIC_KEY
ENV VITE_API_URL=/api
RUN npm run build

FROM python:3.12-slim AS app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 FORWARDED_ALLOW_IPS=*
WORKDIR /app
COPY Backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY Backend/ ./
COPY --from=frontend /frontend/dist ./frontend-dist
CMD ["sh", "-c", "exec uvicorn app.railway:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --proxy-headers"]
