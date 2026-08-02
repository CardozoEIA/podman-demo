# Demo Podman (Tasks API)

Consiste en una API REST (FastAPI) conectada a una base de datos PostgreSQL,
ambas corriendo en contenedores dentro de un mismo **Pod de Podman**, en modo **rootless**.

## Integrantes

- Santiago Cardozo
- Santiago Toro

## Descripción del ejemplo

Simula una arquitectura por microservicios. Un servicio de API que expone endpoints REST, y un servicio de base de datos separado, comunicándose
entre sí dentro de un Pod de Podman.

Se implementaron **3 endpoints**:

| `GET` | `/health`| Verifica que la API esté funcionando |
| `POST`| `/tasks` | Crea una nueva tarea |
| `GET` | `/tasks` | Lista todas las tareas guardadas |

El objetivo es demostrar, de forma práctica, conceptos clave de Podman: pods,
contenedores rootless, redes compartidas, volúmenes, variables de entorno y
compatibilidad con el ecosistema de Docker.

## Tecnologías utilizadas

- **Podman** — motor de contenedores (daemonless, rootless)
- **Podman Compose** — orquestación de múltiples contenedores
- **Python 3.11**
- **FastAPI** — framework para la API REST
- **SQLAlchemy** — ORM para conectar con la base de datos
- **PostgreSQL 16** (imagen oficial `postgres:16-alpine`)
- **Uvicorn** — servidor ASGI

## Arquitectura

El proyecto está compuesto por dos contenedores corriendo dentro de un mismo
Pod de Podman (`tasks-pod`): el contenedor `tasks-api`, que expone la API en
el puerto 8000, y el contenedor `tasks-db`, con PostgreSQL en el puerto 5432.
El cliente (curl o navegador) envía peticiones HTTP a la API, la cual se
comunica internamente con la base de datos para guardar o consultar las
tareas, y devuelve la respuesta en formato JSON.

## Estructura del proyecto

```
proyecto-podman/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── routers/
│   │   ├── __init__.py
│   │   └── tasks.py
│   └── requirements.txt
├── Containerfile
├── podman-compose.yml
├── .env
└── .gitignore
```

## Requisitos previos

- [Podman](https://podman.io/docs/installation) instalado
- [podman-compose](https://github.com/containers/podman-compose) instalado

Verificar instalación:
```bash
podman --version
podman-compose --version
```

## Configuración de variables de entorno

El archivo `.env` incluye las credenciales de la base de datos (usuario,
contraseña, nombre de la BD) usadas tanto por PostgreSQL como por la API.

## Pasos para ejecutar el proyecto

```bash
podman-compose up -d
```

Esto construye la imagen de la API, descarga la de PostgreSQL, crea el pod,
la red y el volumen, y levanta ambos contenedores.

Para detener todo:
```bash
podman-compose down
```

## Comandos necesarios para probar la API

```bash
curl -4 http://localhost:8000/docs
```

Esto abre la documentación interactiva autogenerada por FastAPI (Swagger UI),
desde donde se pueden probar los 3 endpoints (`/health`, `POST /tasks`,
`GET /tasks`) directamente. También se puede abrir desde el navegador,
entrando a la misma dirección:

```
http://localhost:8000/docs
```

## Evidencias / capturas del funcionamiento

**Contenedores corriendo dentro del pod:**

![Contenedores corriendo](./evidencias/01-contenedores-corriendo.png)

**Documentación interactiva de la API (Swagger UI):**

![Swagger UI](./evidencias/02-swagger-docs.png)

## Errores encontrados durante el desarrollo

1. **`localhost` fallaba con "Connection reset"** — Podman rootless publica
   el puerto solo en IPv4; se resolvió forzando IPv4 con `curl -4`.
2. **La API podía arrancar antes que la base de datos estuviera lista** —
   se resolvió agregando una función de reintento de conexión (`wait_for_db`)
   en `database.py`.

## Buenas prácticas aplicadas

- Ejecución **rootless** (sin privilegios de administrador)
- Usuario no-root dentro del contenedor de la API (`USER appuser`)
- Separación de responsabilidades en el código (`database.py`, `models.py`,
  `schemas.py`, `routers/`)
- Variables de entorno fuera del código (`.env`), excluido del repositorio
  mediante `.gitignore`
- Reintentos de conexión a la base de datos en vez de fallar inmediatamente
- Healthcheck configurado para el contenedor de PostgreSQL
- Volumen persistente para no perder los datos de la base de datos

## Limitaciones

- Ejemplo simplificado: no incluye autenticación ni
  validaciones de negocio avanzadas
- En Windows y macOS, Podman requiere una máquina virtual (`podman machine`),
  lo que agrega una capa adicional de configuración