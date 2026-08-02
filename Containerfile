# Podman usa "Containerfile" como nombre estándar (Docker usa "Dockerfile")
# Ambos formatos son 100% compatibles

FROM python:3.11-slim

# Buena práctica: no correr como root dentro del contenedor
RUN useradd --create-home appuser
WORKDIR /home/appuser/app

# Copiamos primero requirements para aprovechar el cache de capas
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ .

# Cambiamos al usuario sin privilegios
USER appuser

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
