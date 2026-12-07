# AppEscolarBackend

Backend de la **App Escolar** desarrollado con **Django** y **Django REST Framework (DRF)** como parte del proyecto final de *Desarrollo de Aplicaciones Web* (Facultad de Ciencias de la Computación, BUAP).

* **Equipo:**
  * Gabriela Nicolas Torres
  * Danna Patricia Riveroll Martínez
  * Lidia Gizem Sanchez Montiel
* **Docente:** Dr. Luis Yael Méndez Sánchez
* **Periodo:** Otoño 2026
* **Repositorio Frontend:** <https://github.com/Gabyy14-nt/app-escolar-frontend>

## Descripción y arquitectura del backend

API REST encargada de gestionar la autenticación, autorización, persistencia de datos en PostgreSQL y lógica de negocio del Sistema Escolar:

1. **Autenticación y seguridad:**
   * Inicio de sesión y cierre de sesión con validación de credenciales y generación/eliminación de tokens de autenticación.
   * Protección de endpoints privados mediante clases de permisos (`IsAuthenticated`) y validación de encabezados de autorización.
   * Configuración de **CORS** (`django-cors-headers`) para permitir peticiones desde el frontend en local y producción.
2. **Gestión de usuarios (CRUD completo):**
   * Endpoints REST con serializadores y validaciones para los tres roles del sistema:
     * **Administradores** (alta, listado, consulta por ID, edición y eliminación)
     * **Maestros** (alta, listado, consulta por ID, edición y eliminación)
     * **Alumnos** (alta, listado, consulta por ID, edición y eliminación)
3. **Datos para gráficas:**
   * Consulta y conteo de usuarios registrados por rol para alimentar la sección estadística del frontend.
4. **Persistencia en base de datos:**
   * Conexión a **PostgreSQL** administrado en **Neon** (producción) y base de datos local para desarrollo.

## Despliegue y endpoints principales

* **URL base de la API en producción:** `https://app-escolar-backend-xrmb.onrender.com`
* **Frontend en producción:** `https://app-escolar-frontend-sooty.vercel.app/login`

### Resumen de endpoints

| Módulo | Método | Endpoint (referencia) | Descripción |
| :--- | :--- | :--- | :--- |
| **Autenticación** | `POST` | `/login/` | Inicia sesión y devuelve el token y datos del usuario. |
| **Autenticación** | `GET` / `POST` | `/logout/` | Cierra la sesión e invalida el token activo. |
| **Administradores** | `GET`, `POST`, `PUT`, `DELETE` | `/admin/` / `/lista-admins/` | Operaciones CRUD para usuarios con rol Administrador. |
| **Maestros** | `GET`, `POST`, `PUT`, `DELETE` | `/maestros/` / `/lista-maestros/` | Operaciones CRUD para usuarios con rol Maestro. |
| **Alumnos** | `GET`, `POST`, `PUT`, `DELETE` | `/alumnos/` / `/lista-alumnos/` | Operaciones CRUD para usuarios con rol Alumno. |


### Credenciales de prueba

Para validar los endpoints protegidos en Postman o desde el frontend en producción, pueden utilizarse las cuentas demo configuradas en la base de datos:

| Rol | Correo / Usuario | Contraseña |
| :--- | :--- | :--- |
| **Administrador** | `mario.lopez@mail.com` | `mario123` |
| **Maestro** | `mauricio.martinez@mail.com` | `mauricio123` |
| **Alumno** | `sofia.gonzales@mail.com` | `sofia123` |

## Ejecución en entorno local

### Requisitos previos

* **Python:** 3.10 o superior
* **pip** y entorno virtual (`venv`)
* **PostgreSQL** (o configuración de base de datos local definida en `settings.py`)

### Instalación y ejecución

1. Clonar el repositorio:
   ```bash
   git clone https://github.com/TU-USUARIO/sistema_escolar_backend.git
   cd sistema_escolar_backend
   ```

2. Crear y activar un entorno virtual:
   ```bash
   # En Windows:
   python -m venv env
   env\Scripts\activate

   # En Linux / macOS:
   python3 -m venv env
   source env/bin/activate
   ```

3. Instalar las dependencias del proyecto:
   ```bash
   pip install -r requirements.txt
   ```

4. Configurar las variables de entorno en un archivo `.env` local (este archivo está excluido en `.gitignore` y **no** se sube al repositorio):
   ```env
   SECRET_KEY=tu_clave_secreta_local
   DEBUG=True
   DATABASE_URL=postgres://usuario:password@localhost:5432/sistema_escolar
   ALLOWED_HOSTS=localhost,127.0.0.1
   CORS_ALLOWED_ORIGINS=http://localhost:4200
   ```

5. Aplicar las migraciones de la base de datos:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. Iniciar el servidor de desarrollo:
   ```bash
   python manage.py runserver
   ```
   La API estará disponible en `http://127.0.0.1:8000/`.

## Despliegue en producción (Render + Neon)

* **Base de datos:** Instancia PostgreSQL creada en **Neon**, conectada mediante SSL a través de la variable `DATABASE_URL`.
* **Servidor web:** Servicio web en **Render** ejecutando la aplicación con **Gunicorn** (por ejemplo: `gunicorn sistema_escolar_api.wsgi:application`).
* **Seguridad:** Todas las claves secretas (`SECRET_KEY`), cadenas de conexión (`DATABASE_URL`), `DEBUG=False` y orígenes permitidos (`CORS_ALLOWED_ORIGINS`) se gestionan exclusivamente desde las variables de entorno de Render.

## Declaración de uso de inteligencia artificial

Las integrantes del equipo (**Gabriela Nicolas Torres**, **Danna Patricia Riveroll Martínez** y **Lidia Gizem Sanchez Montiel**) declaramos que durante el desarrollo de este proyecto utilizamos herramientas de inteligencia artificial (**[Nombre de la herramienta, ej. ChatGPT / Gemini]**) únicamente como apoyo para **[indicar el uso real, ej. resolver dudas sobre configuración de CORS, variables de entorno para el despliegue en Render/Neon y estructurar este README]**. Todo el código fuente fue integrado, probado y comprendido por el equipo conforme a los lineamientos de integridad académica del curso, sin compartir claves secretas, contraseñas, cadenas de conexión ni archivos `.env`.
