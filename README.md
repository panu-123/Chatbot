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

The teacher chatbot website is implemented in the frontend. No student learning module or student dashboard is included.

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

Superusers can manage authentication accounts in the Django admin at `/admin/`.

## Resource management

The Django resource app stores resource metadata, tags, configured storage locations, and object-key references. It does not store or upload file contents. Local paths and object-storage URIs (S3-compatible, Azure Blob, or Google Cloud) are configured as storage locations; credentials must be provided outside the database. Resource list responses are paginated.

Authenticated teachers and students can list, search, filter, and retrieve active resources. Only employees and administrators can create or modify resources and storage locations. Employee accounts are created through the protected administrative process described above.

Resource endpoints are mounted under `/api/v1/resources/`:

- `GET` and `POST /` list or create resource metadata.
- `GET`, `PUT`, or `PATCH /<id>/` retrieve or update resource metadata.
- `POST /<id>/deactivate/` deactivates a resource without deleting its metadata or file references.
- `GET` and `POST /storage-locations/` list or configure storage locations.
- `GET`, `PUT`, or `PATCH /storage-locations/<id>/` retrieve or update a storage location.

Superusers can manage resources, tags, storage locations, and storage references in the Django admin.

Filter resources with `resource_type`, `language`, `category`, and `search` query parameters. Employees and administrators can request inactive resources with `include_inactive=true`.

The resource schema migration is at `backend/apps/resources/migrations/0001_initial.py`. Check its status with `python manage.py showmigrations resources` and review it before running `python manage.py migrate`.

## Teacher chatbot website (Karigar Teacher Assistant)

The teacher chatbot now runs as a mobile-friendly website in `frontend/` instead of WhatsApp. It reuses the existing session login (`/api/v1/auth/`) and resource list (`/api/v1/resources/`) APIs.

- After signing in, teachers see the welcome screen and a ☰ Menu with ATL Syllabus, Introduction to ATL, ATL Videos, Timetable & Activities, Notes & Resources, and Ask a Question.
- The AIM News menu lists ATL- and education-related links from the AIM news index. Run `python manage.py import_aim_news --dry-run` in `backend/` to preview them, then `python manage.py import_aim_news --created-by employee@example.org` to add or refresh the resource records. The importer stores article titles, publication metadata, and source links; it does not copy full news articles or download article bodies.
- The interface is available in English, Hindi and Marathi (`frontend/src/locales/`).
- Typed questions are sent to the authenticated `/api/v1/chatbot/ask/` endpoint. It retrieves passages from indexed ATL documents using BM25 lexical ranking and returns verbatim excerpts with PDF page or video timestamp citations. It does not generate or paraphrase answers and does not use a hosted AI service.
- Install backend dependencies from `backend/` with `python -m pip install -r requirements.txt`, then apply migrations with `python manage.py migrate`. Index the included PDFs using `python manage.py index_rag_documents --created-by employee@example.org`; this creates resource records and searchable chunks and is safe to rerun after the documents change.
- Video links are listed as resources, but the current database has no transcripts. To index captions, add UTF-8 `.vtt`, `.srt`, or `.txt` files under `backend/apps/resources/formats/video/transcripts/`, naming each file with the exact YouTube video ID (for example `fNFdUVxg-zo.vtt`), then rerun the indexing command. Videos without transcripts are not searched. Scanned PDFs without selectable text require OCR before indexing.
- Menu sections pick resources by category. Employees can place a resource in a section by setting its category to the section name, for example `ATL Syllabus`, `Introduction to ATL`, `Timetable & Activities`, or `Notes & Resources`. All video resources appear under ATL Videos, and all PDF, Word, PowerPoint and Excel resources appear under Notes & Resources.
- Hindi and Marathi questions are matched through a small editable glossary in `frontend/src/features/chatbot/search.ts`.

During development, Vite forwards `/api` requests to Django at `http://127.0.0.1:8000` (override with `DJANGO_DEV_URL`), so session and CSRF cookies work without extra settings. Run Django with `python manage.py runserver` and the frontend with `npm run dev`, then open `http://localhost:5173`. On a phone on the same Wi-Fi network, run `npm run dev -- --host` and add the computer's IP address to `DJANGO_ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.
