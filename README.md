# MediConnect AI 🏥

**An AI-powered healthcare platform connecting patients, doctors, and healthcare professionals through intelligent digital services.**

MediConnect AI is a full-stack healthcare application designed to simplify access to medical services. It combines patient and doctor management, appointment workflows, and an AI-powered medical assistant using Retrieval-Augmented Generation (RAG).

The project is containerized with Docker Compose and integrates a vector database and a locally hosted Large Language Model.

---

## ✨ Key Features

### 👤 User Management
- User authentication and account management.
- Separate patient, doctor, and administrative workflows.
- Role-oriented access to healthcare services.

### 🩺 Doctor Directory
- Browse available doctor profiles.
- View medical specialties and professional information.
- Search doctor information and locations.
- Seeded demonstration profiles for development and testing.

### 📅 Appointment Management
- Manage patient appointments.
- Support appointment-related workflows.
- Store appointment information in PostgreSQL.

### 🤖 AI Medical Assistant
- Conversational medical information assistant.
- Retrieval-Augmented Generation (RAG) architecture.
- Semantic retrieval from a medical knowledge base.
- Source-aware responses to help users identify supporting information.
- Local LLM inference through Ollama.

**Important:** The AI assistant is intended for informational purposes only. It does not replace professional medical advice, diagnosis, or treatment.

### 🔔 Notifications
- Notification-related backend functionality.
- Integration with application workflows.

---

## 🧠 AI & RAG Architecture

The AI assistant uses a RAG pipeline to retrieve relevant information before generating an answer.

```text
          User Question
                |
                v
       FastAPI Chatbot API
                |
                v
       Query Embedding Model
                |
                v
          ChromaDB
       Semantic Retrieval
                |
                v
       Retrieved Context
                |
                v
       Ollama - Llama 3.1
                |
                v
       Generated Response
                |
                v
       Answer + Sources
```

### RAG Components

| Component | Technology |
|---|---|
| LLM | Llama 3.1 |
| LLM Runtime | Ollama |
| Embeddings | Sentence Transformers |
| Embedding Model | paraphrase-multilingual-MiniLM-L12-v2 |
| Vector Database | ChromaDB |
| Backend Integration | Python / FastAPI |

The RAG initialization runs in a background thread so that the API can complete its startup without waiting for the embedding model and knowledge-base ingestion process.

---

## 🏗️ System Architecture

```text
       Patient / Doctor / Admin
                  |
                  v
          React Frontend
                  |
                  v
            Nginx Proxy
                  |
                  v
            FastAPI Backend
             /     |      \
            /      |       \
           v       v        v
      PostgreSQL ChromaDB  Ollama
                   |
             Vector Search
```

### Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, JavaScript |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| AI / LLM | Ollama, Llama 3.1 |
| RAG | ChromaDB, Sentence Transformers |
| Web Server | Nginx |
| Containerization | Docker, Docker Compose |

---

## 📁 Project Structure

```text
MediConnect-AI/
│
├── mediconnect-backend/
│   ├── app/
│   │   ├── ai/
│   │   │   ├── chatbot.py
│   │   │   ├── embeddings.py
│   │   │   ├── knowledge_base.py
│   │   │   ├── rag_service.py
│   │   │   └── vector_store.py
│   │   │
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   └── main.py
│   │
│   └── .env.example
│
├── mediconnect-frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
│   └── nginx.conf
│
├── mediconnect-deployment/
│   └── docker-compose.yml
│
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

Make sure you have installed:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Essouiriaya/MediConnect-AI.git
cd MediConnect-AI
```

### 2. Configure Environment Variables

Create your backend environment file from the example:

**Windows PowerShell**

```powershell
Copy-Item mediconnect-backend/.env.example mediconnect-backend/.env
```

Review the environment variables and adapt them to your local configuration.

Do not commit real credentials, API keys, or production secrets.

### 3. Start the Application

From the project root:

```bash
docker compose -f mediconnect-deployment/docker-compose.yml --profile ai up -d --build
```

This starts the application services, including the AI service configured under the `ai` profile.

### 4. Download the LLM

After the Ollama container has started, download the configured model:

```bash
docker exec mediconnect-ollama ollama pull llama3.1
```

The model download is required for local LLM inference.

### 5. Check Running Containers

```bash
docker ps
```

### 6. Stop the Application

```bash
docker compose -f mediconnect-deployment/docker-compose.yml stop
```

This stops the containers without deleting persistent database or vector-store data.

---

## 🌐 Application URLs

| Service | Local URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Health Check | http://localhost:8000/api/health |
| API Documentation | http://localhost:8000/docs |
| ChromaDB | http://localhost:8001 |
| Ollama | http://localhost:11434 |
| PostgreSQL | localhost:5432 |

---

## 🔌 Backend API

The backend exposes REST endpoints through FastAPI.

Main API route groups include:

- `/api/auth` — Authentication
- `/api/users` — User management
- `/api/patients` — Patient-related operations
- `/api/doctors` — Doctor directory and specialties
- `/api/appointments` — Appointment management
- `/api/chatbot` — AI assistant
- `/api/notifications` — Notifications
- `/api/admin` — Administrative operations

Interactive API documentation is available at:

**http://localhost:8000/docs**

---

## 🔐 Security & Data Considerations

- Environment-specific configuration is kept outside the source code.
- `.env` files and local data directories should not be committed.
- Authentication and authorization should be enforced by the backend.
- Demonstration doctor profiles are sample application data and must not be considered verified medical professionals.
- The application is a development project and requires additional security, privacy, and regulatory validation before production healthcare deployment.

---

## 🛠️ Development Notes

- The application uses Docker Compose to orchestrate its services.
- PostgreSQL stores application data.
- ChromaDB stores and retrieves vector representations for RAG.
- Ollama runs the language model locally.
- RAG initialization is performed asynchronously in the background during backend startup.
- The first AI initialization may take time because the embedding model and knowledge base need to be loaded.

---

## 👩‍💻 Author

**Aya Essouiri**

- GitHub: [@Essouiriaya](https://github.com/Essouiriaya)
- LinkedIn: [Aya Essouiri](https://www.linkedin.com/in/aya-essouiri-935938282/)
- Portfolio: [essouiriaya-portfolio.vercel.app](https://essouiriaya-portfolio.vercel.app/)

---

## 📄 License

This project is developed for educational and demonstration purposes. Add a license file to the repository if you intend to distribute it under a specific open-source license.
