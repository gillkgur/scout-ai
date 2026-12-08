# ScoutAI — Intelligent Job Search Assistant

Scout is a personal job-search assistant designed to simplify job discovery, capture opportunities, and organize the application process.

Built with Python, FastAPI, Telegram, and Supabase, Scout provides a messaging-based interface for submitting job postings and managing job-search data through a centralized backend.

The project is designed around a modular architecture that can support future integrations, automated job discovery, application tracking, and personalized career recommendations.

## Project Overview

Job searching often involves juggling multiple job boards, company career pages, spreadsheets, application portals, and deadlines.

Scout aims to consolidate that workflow into one system.

Rather than relying on a standalone spreadsheet or manually maintaining job listings, Scout uses a Telegram bot as the primary user interface, a FastAPI backend for application logic, and a PostgreSQL database managed through Supabase for persistent storage.

## Key Features

### Current Implementation

- **Telegram Integration:** Submit job posting URLs through a conversational interface.
- **FastAPI Backend:** Centralized API and application logic.
- **Job Extraction:** Extract available job information from supported job posting pages.
- **Supabase Integration:** Persist job information in a PostgreSQL database.
- **Structured Job Data:** Organize extracted information into reusable job records.
- **Configuration Management:** Keep application configuration and credentials outside the source code.
- **User Authorization:** Restrict bot access to authorized users.

### Planned Features

- Automated job discovery and company monitoring.
- Similar-company and related-job recommendations.
- Application status and deadline tracking.
- Compensation normalization and comparison.
- Daily job-search summaries and deadline notifications.
- Resume and cover letter assistance.
- Web-based dashboard using the existing backend.

## Architecture

Scout uses a modular backend architecture designed to separate application logic, data access, integrations, and job-processing functionality.

```mermaid
flowchart TD
    A[Telegram User] --> B[Telegram Bot]
    B --> C[FastAPI Backend]
    C --> D[Application Services]
    D --> E[Job Extraction]
    D --> F[Job Management]
    F --> G[Database Layer]
    G --> H[(Supabase PostgreSQL)]
    I[Configuration] --> C
```

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Primary programming language |
| FastAPI | Backend API framework |
| Telegram Bot API | User interaction |
| Supabase | Managed PostgreSQL database |
| PostgreSQL | Persistent data storage |
| Git / GitHub | Version control and source management |
| pytest | Testing framework |

## Project Structure

```text
scout/
├── app/
│   ├── api/
│   ├── core/
│   │   ├── config.py
│   │   └── database.py
│   ├── integrations/
│   │   └── telegram_bot.py
│   ├── models/
│   │   └── job.py
│   ├── services/
│   │   ├── job_extractor.py
│   │   └── job_service.py
│   └── main.py
├── tests/
├── .gitignore
└── requirements.txt
```

The application is organized into distinct modules:

- **API:** Backend endpoints and application interfaces.
- **Core:** Configuration and database connectivity.
- **Integrations:** External service integrations, including Telegram.
- **Models:** Structured application data models.
- **Services:** Job extraction and business logic.
- **Tests:** Automated application testing.

## Getting Started

### Requirements

- Python 3.11+
- Telegram bot token
- Supabase project with PostgreSQL database
- Git

### Installation

Clone the repository:

```bash
git clone git@github.com:YOUR-USERNAME/scout.git
cd scout
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Configuration

Create a local `.env` file containing the required application configuration.

Credentials should be supplied through environment variables rather than hardcoded in application files.

Do not commit `.env` files, API tokens, database passwords, or other secrets.

### Running Scout

Start the application using the project's configured FastAPI entry point.

The exact startup command and required environment variables will be documented here as the deployment workflow is finalized.

## Security Considerations

Security and separation of configuration are important design considerations.

- Secrets are maintained outside the source code.
- Environment files are excluded through `.gitignore`.
- Bot access is restricted through user authorization.
- Database access is handled through the backend.
- Real user records and credentials are not included in the public repository.

## Development Roadmap

| Phase | Objective | Status |
|---|---|---|
| 1 | Backend foundation and configuration | Implemented |
| 2 | Telegram integration | Implemented |
| 3 | Supabase database integration | Implemented |
| 4 | Job URL intake and extraction | In progress |
| 5 | Job tracking and application management | Planned |
| 6 | Automated discovery and recommendations | Planned |
| 7 | Notifications and reminders | Planned |
| 8 | Web dashboard | Planned |

## Project Goals

Scout is being developed as an extensible job-search platform rather than a single-purpose chatbot.

The long-term goal is to build a system that can help users discover opportunities, organize their search, track applications, and make more informed career decisions through a unified interface.

The architecture is intentionally modular so additional interfaces, integrations, and capabilities can be introduced without rebuilding the underlying application.

## AI-Assisted Development

Scout was developed with assistance from **ChatGPT (OpenAI)** as an AI-assisted engineering partner.

ChatGPT was used throughout the development process to support:

- Architecture planning and technical design.
- Python implementation and code development.
- API and database integration guidance.
- Debugging and troubleshooting.
- Documentation and project organization.
- Exploring future capabilities and extensibility.

The project owner directed the development process, evaluated technical decisions, reviewed implementation details, and guided the overall architecture and product direction.

AI assistance was used as a development tool, with the goal of building practical engineering skills and delivering a functional, maintainable application.
---

**Project:** Scout  
**Repository:** `scout-ai`  
**Primary Language:** Python  
**Status:** Active Development
