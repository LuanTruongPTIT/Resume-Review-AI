# System Design - Resume Review App

## 1. Introduction

**Resume Review App** is a comprehensive web application designed to allow users to upload their resumes/CVs and receive detailed, AI-powered evaluations and scoring. The system is architected for efficiency, scalability, and flexible deployment on Kubernetes.

---

## 2. Architecture (C4 Model)

We use the **C4 Model** to visualise the software architecture.

### Level 1: System Context Diagram

This diagram shows the big picture of the system and its interactions with users and external systems.

```mermaid
graph TB
    User((User))
    subgraph "Resume Review System"
        System[Resume Review App]
    end
    ExternalAI[External AI Service<br/>(OpenAI / Ollama)]

    User -->|Uploads Resume<br/>View Reviews| System
    System -->|Sends Resume Content| ExternalAI
    ExternalAI -->|Returns Analysis| System
    
    classDef person fill:#08427b,stroke:#052e56,color:white;
    classDef system fill:#1168bd,stroke:#0b4884,color:white;
    classDef external fill:#999999,stroke:#666666,color:white;
    
    class User person;
    class System system;
    class ExternalAI external;
```

### Level 2: Container Diagram

This diagram zooms into the system to show the high-level technical building blocks (containers).

```mermaid
graph TB
    User((User))

    subgraph "Resume Review App"
        Frontend[Frontend Web App<br/>(Next.js / React)]
        Backend[Backend API<br/>(FastAPI / Python)]
        Database[(Database<br/>PostgreSQL)]
    end

    ExternalAI[External AI Service<br/>(OpenAI / Ollama)]

    User -->|HTTPS/JSON| Frontend
    Frontend -->|HTTPS/JSON| Backend
    Backend -->|Read/Write| Database
    Backend -->|API Call| ExternalAI
    
    classDef person fill:#08427b,stroke:#052e56,color:white;
    classDef container fill:#438dd5,stroke:#336c9e,color:white;
    classDef db fill:#2f95d6,stroke:#2372a4,color:white;
    classDef external fill:#999999,stroke:#666666,color:white;
    
    class User person;
    class Frontend,Backend container;
    class Database db;
    class ExternalAI external;
```

---

## 3. Technology Stack

### 3.1. Frontend
*   **Framework**: [Next.js 15](https://nextjs.org/) (React 19) - For high performance, SEO, and smooth user experience.
*   **Language**: TypeScript - Ensures type safety.
*   **Building/Bundling**: Turbopack.
*   **Styling**:
    *   [Tailwind CSS 4](https://tailwindcss.com/): Utility-first CSS framework.
    *   [Radix UI](https://www.radix-ui.com/): Headless UI components for high accessibility.
    *   `lucide-react`: Icon set.
    *   `motion` (Framer Motion): Animations.
*   **State Management/Data Fetching**: Axios, React Hooks.
*   **Validations**: Zod.

### 3.2. Backend
*   **Framework**: [FastAPI](https://fastapi.tiangolo.com/) - Modern, high-performance Python framework (async/await).
*   **Language**: Python 3.10+.
*   **Database ORM**: [SQLAlchemy](https://www.sqlalchemy.org/) (Async support).
*   **Authentication**: JWT (JSON Web Tokens) with `python-jose` and `passlib`.
*   **File Processing**:
    *   `pdfminer.six`, `markitdown`: Extract text from PDF/Markdown files.
*   **AI Integration**:
    *   `openai`: SDK for connecting to OpenAI API.
    *   `ollama`: Integration with Local LLMs.
*   **Observability**: OpenTelemetry (Tracing/Metrics).

### 3.3. Infrastructure & DevOps
*   **Containerization**: Docker.
*   **Orchestration**: Kubernetes (K8s).
*   **Database**: PostgreSQL (Deployed in K8s via StatefulSet or External Service).
*   **Reverse Proxy/Ingress**: Nginx Ingress Controller (or equivalent).

---

## 4. Database Design (Conceptual)

Conceptual Entity-Relationship Diagram (ERD).

```mermaid
erDiagram
    Users ||--o{ Resumes : "uploads"
    Resumes ||--o{ Reviews : "has"
    Users {
        string id PK
        string email
        string password_hash
        string full_name
        datetime created_at
    }
    Resumes {
        string id PK
        string user_id FK
        string file_path
        string original_name
        string parsed_content
        datetime uploaded_at
    }
    Reviews {
        string id PK
        string resume_id FK
        json score_details
        string ai_feedback
        datetime created_at
    }
```

---

## 5. Deployment Architecture (Kubernetes)

The system is designed to run in a standard Kubernetes environment.

### K8s Resources Structure:
*   **Namespace**: `resume-review` (Environment isolation).
*   **ConfigMap & Secrets**: Secure management of environment variables (DB Connection, API Keys).
*   **Services**:
    *   `frontend-service`: LoadBalancer or ClusterIP for Frontend.
    *   `backend-service`: ClusterIP for Backend API.
    *   `postgres-service`: ClusterIP for internal Database.
*   **Ingress**:
    *   Route `/api` -> `backend-service:8000`.
    *   Route `/` -> `frontend-service:3000`.
*   **Persistent Volume (PVC)**:
    *   Persistent storage for PostgreSQL data.

---

## 6. Data Flow - CV Review Process

1.  **Upload**: User uploads a PDF file via the Frontend.
2.  **Processing**:
    *   Backend receives the file, validates the format.
    *   Uses `pdfminer` to extract text from the PDF.
3.  **Analysis**:
    *   Backend sends extracted text + Prompt to AI Service (OpenAI/Ollama).
    *   AI analyzes based on criteria (Structure, Keywords, Content...).
4.  **Response**:
    *   AI returns JSON results.
    *   Backend saves results to Database.
    *   Frontend displays the score and improvement suggestions to the user.
