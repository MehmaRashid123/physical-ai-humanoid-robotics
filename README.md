# Physical AI & Humanoid Robotics Textbook

## Project Overview

This is a cutting-edge, interactive textbook platform titled "Physical AI & Humanoid Robotics." It aims to guide students from theoretical digital AI models to practical physical robot control using advanced technologies like ROS 2, NVIDIA Isaac Sim, and Vision-Language-Action (VLA) models. The platform is designed to be modern, futuristic, and "AI-Native," utilizing a distinct color palette and bespoke UI/UX elements.

## Key Features

*   **Interactive Textbook:** Content structured into Modules and Chapters, easily navigable.
*   **AI Chatbot (RAG Tutor):** A floating "AI Tutor" available on every page, capable of answering questions based on the textbook content.
*   **Contextual Ask:** Highlight text on any page and ask the AI about it directly.
*   **Personalization Engine:** Content dynamically adapts based on user's `software_skill` (Beginner/Advanced) and `hardware_access` (Simulation_Only/Has_Hardware).
*   **Urdu Localization:** Support for Urdu translation of all textbook content via a language toggle.
*   **Agent Skills:** The chatbot can perform specialized tasks like generating ROS 2 Python nodes or validating URDF snippets.
*   **Monorepo Structure:** Unified repository containing both Frontend (Docusaurus) and Backend (FastAPI).

## Setup Guide

To get the project up and running locally, follow these steps:

### 1. Clone the Repository

```bash
git clone https://github.com/panaversity/ai-native-book.git
cd ai-native-book
```

### 2. Frontend Setup (Docusaurus)

The frontend is a Docusaurus v3 application located in the `src/` directory.

```bash
# Navigate to the root of the project
cd physical-ai-textbook # or wherever you cloned it

# Install Node.js dependencies
npm install

# Start the Docusaurus development server
npm run start
```
The frontend will be accessible at `http://localhost:3000`.

### 3. Backend Setup (FastAPI)

The backend is a FastAPI application located in the `api/` directory.

```bash
# Navigate to the api directory
cd api

# Create and activate a Python virtual environment
python -m venv .venv
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Start the FastAPI development server
uvicorn main:app --reload
```
The backend API will be accessible at `http://127.0.0.1:8000`.

### 4. Running Ingestion Script

To populate the Qdrant vector database with your textbook content, you need to run the ingestion script.
**Ensure your backend virtual environment is activated.**

```bash
# From the project root, or navigate to api/ if .venv is there
cd api
source .venv/bin/activate # or .venv\Scripts\activate on Windows

python ingest.py
```
This script will read all `.md` and `.mdx` files from `src/docs/`, chunk them, generate embeddings using OpenAI, and upload them to your Qdrant Cloud instance.

### 5. Running Translation Script (Optional)

To generate Urdu translations of the textbook content:
**Ensure your backend virtual environment is activated.**

```bash
# From the project root, or navigate to api/ if .venv is there
cd api
source .venv/bin/activate # or .venv\Scripts\activate on Windows

python translate_book.py
```
This script will use OpenAI to translate the English content into Urdu and save it to the Docusaurus i18n directory structure.

## Environment Variables

Create `.env` files in both the `api/` and `src/` directories based on their respective `.env.example` files.

### `api/.env`

```
# Qdrant Cloud connection details
QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_api_key

# OpenAI API key for embeddings and chat
OPENAI_API_KEY=your_openai_api_key

# Database connection string for Neon (Postgres)
DATABASE_URL=your_neon_postgres_connection_string

# Secret key for JWT token generation (e.g., openssl rand -hex 32)
SECRET_KEY=your_jwt_secret_key
```

### `src/.env`

```
# API URL for the FastAPI backend (e.g., for development)
NEXT_PUBLIC_API_URL=http://localhost:8000
```
## Notes
- Replace `your_qdrant_url`, `your_qdrant_api_key`, `your_openai_api_key`, `your_neon_postgres_connection_string`, and `your_jwt_secret_key` with your actual credentials. For `SECRET_KEY`, use a strong, randomly generated string.
