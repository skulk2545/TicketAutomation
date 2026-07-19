# AI-Powered Intelligent Ticket Automation Platform (ITSM + AIOps)

An enterprise-grade IT Operations, incident management, and workflow automation platform styled like Salesforce, Jira Service Management, and ServiceNow. This project combines a **FastAPI backend** (SQLite/PostgreSQL database with SQLAlchemy, vector similarity check, OpenRouter LLM) and a **Material 3 Flutter client** built using domain-driven Clean Architecture design principles.

---

## Architecture & Technology Stack

```
                                  +---------------------------------------+
                                  |         Flutter Client (Web/Desktop)  |
                                  |   (Material 3, Riverpod, Clean Arch)  |
                                  +-------------------+-------------------+
                                                      |
                                                      | HTTP / REST
                                                      v
                                  +-------------------+-------------------+
                                  |         FastAPI REST Server           |
                                  |    (Uvicorn, Pydantic, Middleware)    |
                                  +--------+---------------------+--------+
                                           |                     |
                                           | ORM                 | Async Call
                                           v                     v
                                  +--------+--------+   +--------+--------+
                                  |   SQLite/PG     |   |   OpenRouter    |
                                  |  (SQLAlchemy)   |   |   Gemini 2.5    |
                                  +-----------------+   +-----------------+
```

### Backend Structure
- **FastAPI Framework**: Formulates endpoints, handles request/response serialization (Pydantic), and manages middlewares.
- **Rules Engine & State Triage**: Deterministically assigns tickets based on AI predictions, sets deadlines, and updates status values.
- **AI Triage & Operations Service**: Integrates OpenRouter's Gemini 2.5 Flash API with strict JSON schemas to predict ticket category, priority, sentiment, and resolution steps asynchronously.
- **Double Token Cookie Security**: Generates short-lived JWT access tokens and rotates refresh tokens in secure HTTP-only cookies.

### Frontend Structure
- **Riverpod State Management**: Fine-grained notification updates and local cache states.
- **Responsive Layout**: Designed for standard enterprise desktop split panes, offering dynamic metrics grids, data tables, and an AI chat assistant sidebar.

---

## Getting Started

### 1. Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the development server:
   ```bash
   .venv\Scripts\python -m uvicorn app.main:app --reload
   ```
   *Note: Open `http://localhost:8000/docs` to interact with the Swagger API UI.*

### 2. Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Fetch Flutter packages:
   ```bash
   flutter pub get
   ```
3. Run the application:
   ```bash
   flutter run -d chrome
   ```

---

## Testing

Verify the backend authentication API and hashing flows by running pytest inside the backend directory:
```bash
.venv\Scripts\python -m pytest
```
