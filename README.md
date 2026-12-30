# Documentation

| Document | Description |
|---|---|
| [Installation](docs/installation.md) | Requirements, installation, environment configuration, and running the project. |
| [API Documentation](docs/api/index.md) | API endpoints, request formats, responses, and errors. |
| [Admin Documentation](docs/admin/index.md) | Admin dashboard, registered models, and management options. |


# Django E-Commerce Backend Template

A reusable Django REST Framework backend starter template designed to serve as the foundation for multiple website projects.

It provides a consistent project structure, reusable configurations, and standardized development guidelines to make backend development easier to understand, maintain, and extend.

## Features

- **Reusable Architecture:** A common foundation for different website backends.
- **REST API:** Preconfigured Django REST Framework.
- **JWT Authentication:** SimpleJWT integration with access and refresh tokens.
- **Token Security:** Refresh-token rotation, blacklisting, and password-change token revocation.
- **Database:** Environment-based PostgreSQL configuration.
- **Caching:** Redis integration for application caching.
- **Background Tasks:** Celery integration with Redis as the message broker.
- **Admin Dashboard:** Django Unfold integration for an improved admin interface.
- **Static Files:** WhiteNoise integration for static file serving.
- **File Management:** Automatic cleanup of files associated with deleted or replaced model instances using `django-cleanup`.
- **CORS and CSRF:** Environment-based cross-origin and CSRF configuration.
- **AI Development Guidelines:** Instructions for AI assistants to follow established project patterns and conventions.

## License

See the [LICENSE](LICENSE) file for license information.

