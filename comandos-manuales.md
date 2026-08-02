# Comandos manuales con Podman (sin compose)

## 1. Crear el pod
El pod agrupa los contenedores y expone el puerto una sola vez.

```bash
podman pod create --name tasks-pod -p 8000:8000 -p 5432:5432
```

## 2. Levantar la base de datos dentro del pod

```bash
podman run -d --pod tasks-pod \
  --name tasks-db \
  --env-file .env \
  -v tasks_db_data:/var/lib/postgresql/data \
  docker.io/library/postgres:16-alpine
```

## 3. Construir la imagen de la API

```bash
podman build -t tasks-api -f Containerfile .
```

## 4. Levantar la API dentro del MISMO pod
Como comparten red de pod, la API se conecta a la base de datos usando
simplemente `DB_HOST=localhost` (no necesita el nombre del contenedor,
porque dentro del pod comparten el mismo namespace de red).

```bash
podman run -d --pod tasks-pod \
  --name tasks-api \
  --env-file .env \
  -e DB_HOST=localhost \
  tasks-api
```

> Nota: en modo manual (sin compose) usamos `DB_HOST=localhost` porque
> ambos contenedores comparten la red del pod. En `.env` está como
> `DB_HOST=db`, que es el valor correcto solo para `podman-compose`.
> Por eso lo sobreescribimos aquí con `-e DB_HOST=localhost` después del
> `--env-file` (las banderas `-e` posteriores tienen prioridad).

## 5. Verificar que todo corre (sin privilegios de root)

```bash
podman pod ps
podman ps --pod
whoami          # mostrar que NO eres root
```

## 6. Probar la API

> **Nota:** usamos `127.0.0.1` en vez de `localhost`. En Podman rootless,
> `localhost` a veces resuelve primero a IPv6 y el puerto solo queda
> publicado en IPv4, lo que causa un error de "connection reset". Es un
> buen punto para mencionar en la sección de "errores" del video.

```bash
curl http://127.0.0.1:8000/health

curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Preparar exposición"}'

curl http://127.0.0.1:8000/tasks
```

También pueden abrir en el navegador: `http://127.0.0.1:8000/docs`
(Swagger UI autogenerado por FastAPI — se ve muy bien en video).

## 7. Ver detalles del pod (útil para la parte de "Análisis del ejemplo")

```bash
podman pod inspect tasks-pod
podman inspect tasks-api
```

## 8. Extra vistoso: generar un servicio systemd desde el contenedor
Esto es algo que Podman ofrece y Docker no tiene nativamente — muy bueno
para mostrar como diferenciador en el video.

```bash
podman generate systemd --new --name tasks-pod > tasks-pod.service
cat tasks-pod.service
```

## 9. Limpiar todo al terminar

```bash
podman pod stop tasks-pod
podman pod rm tasks-pod
podman volume rm tasks_db_data
```

S