# AtalBot

AtalBot is planned as an AI-powered knowledge and resource assistant for registered teachers, students, and employees, with administrators managing access. The project keeps its React, TypeScript, Vite, and Tailwind CSS frontend separate from its Django REST Framework backend.

## Folder structure

```text
atalbot/
|-- README.md
|-- frontend/
|   |-- src/
|   |   |-- components/                 Shared interface components
|   |   |-- features/
|   |   |   |-- authentication/         Sign-in and account interface
|   |   |   |-- chatbot/                Chat interface
|   |   |   |-- document-management/    Upload, search, and management interface
|   |   |   `-- resources/formats/      Resource-specific interface areas
|   |   |       |-- pdf/
|   |   |       |-- powerpoint/
|   |   |       |-- word/
|   |   |       |-- excel/
|   |   |       |-- website-links/
|   |   |       |-- video/
|   |   |       `-- image/
|   |   |-- locales/                    English (en), Hindi (hi), Marathi (mr)
|   |   `-- services/api/               Frontend-to-backend API calls
|   `-- public/
|-- backend/
|   |-- api/v1/                         Versioned API endpoints
|   |-- apps/
|   |   |-- authentication/             Accounts, roles, and access rules
|   |   |-- chatbot/                    Chat and answer orchestration
|   |   |-- document_management/        Document upload and catalog management
|   |   |-- resources/formats/          Resource-specific processing areas
|   |   |   |-- pdf/
|   |   |   |-- powerpoint/
|   |   |   |-- word/
|   |   |   |-- excel/
|   |   |   |-- website_links/
|   |   |   |-- video/
|   |   |   `-- image/
|   |   `-- rag/                        Retrieval-augmented generation pipeline
|   |       |-- ingestion/              Accept and prepare resources
|   |       |-- parsing/                Extract text and metadata
|   |       |-- chunking/               Split text into searchable sections
|   |       |-- embeddings/              Prepare vectors for similarity search
|   |       |-- retrieval/               Find relevant authorized content
|   |       `-- citations/               Attach sources to generated answers
|   |-- config/database/                PostgreSQL connection configuration
|   `-- locales/                         English (en), Hindi (hi), Marathi (mr)
```

The empty `public/` directory is reserved for frontend static assets. Empty directories are tracked using `.gitkeep` placeholder files.

## Languages and resource types

The `locales/` folders reserve space for English, Hindi, and Marathi text. The resource format folders separate PDF, PowerPoint, Word, Excel, website-link, video, and image handling.

## Scope

The frontend remains a folder-structure placeholder. No student learning module or student dashboard is included.

## Backend development database and accounts

The Django backend uses SQLite by default. To prepare for PostgreSQL, set `DJANGO_DATABASE_ENGINE=postgresql` and configure `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT` in the backend process environment. The PostgreSQL driver is not currently installed; install it only when switching to PostgreSQL.

The custom Django user model lives in `backend/apps/authentication/`. It uses a unique email address as its authentication identifier and supports Teacher, Student, and Employee account types. The model includes first name, last name, active status, and join date. Django's password validators remain enabled.

The first authentication migration must be applied before other database migrations because Django's built-in authentication tables refer to the configured user model. Switching an existing database to a custom user model after applying Django migrations can require a careful data migration; this project configures the custom model before the initial migration is applied.

### Authentication API

Authentication uses Django REST Framework session cookies and CSRF protection. Before sending a state-changing request, fetch `GET /api/v1/auth/csrf/` and send its CSRF cookie value in the `X-CSRFToken` header. Browser clients should include credentials on requests so the session cookie is sent.

- `POST /api/v1/auth/register/` creates Teacher or Student accounts; Employee registration is reserved for an authorized administrative process.
- `POST /api/v1/auth/employees/` creates Employee accounts for authenticated Django administrators only.
- `POST /api/v1/auth/login/` authenticates by email and password and starts a session.
- `POST /api/v1/auth/logout/` ends the authenticated session.
- `GET /api/v1/auth/me/` returns the current authenticated user's safe profile.

Passwords are validated using Django's configured validators and are write-only in the API. The login response uses a generic invalid-credentials message.

## Resource management

The Django resource app stores resource metadata, tags, configured storage locations, and object-key references. It does not store or upload file contents. Local paths and object-storage URIs (S3-compatible, Azure Blob, or Google Cloud) are configured as storage locations; credentials must be provided outside the database. Resource list responses are paginated.

Authenticated teachers and students can list, search, filter, and retrieve active resources. Only employees and administrators can create or modify resources and storage locations. Employee accounts are created through the protected administrative process described above.

Resource endpoints are mounted under `/api/v1/resources/`:

- `GET` and `POST /` list or create resource metadata.
- `GET`, `PUT`, or `PATCH /<id>/` retrieve or update resource metadata.
- `POST /<id>/deactivate/` deactivates a resource without deleting its metadata or file references.
- `GET` and `POST /storage-locations/` list or configure storage locations.
- `GET`, `PUT`, or `PATCH /storage-locations/<id>/` retrieve or update a storage location.

Filter resources with `resource_type`, `language`, `category`, and `search` query parameters. Employees and administrators can request inactive resources with `include_inactive=true`.

The resource schema migration is prepared at `backend/apps/resources/migrations/0001_initial.py` but has not been applied to SQLite. Review the migration before running `python manage.py migrate`.
