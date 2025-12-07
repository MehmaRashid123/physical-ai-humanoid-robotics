# Quickstart: Physical AI & Humanoid Robotics Textbook

**Date**: 2025-12-07
**Status**: Draft

This guide provides the essential steps to set up the development environment for this project.

## Prerequisites

- Node.js (v18 or later)
- Python (v3.9 or later)
- Git

## 1. Clone the Repository

Clone the monorepo to your local machine.

```bash
git clone <repository_url>
cd physical-ai-textbook
```

## 2. Backend Setup (FastAPI)

The backend API server is located in the `api/` directory.

```bash
# Navigate to the backend directory
cd api

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`

# Install dependencies
pip install -r requirements.txt

# Create a .env file and add your credentials
cp .env.example .env
# Edit .env with your QDRANT_URL, QDRANT_API_KEY, OPENAI_API_KEY, etc.

# Run the development server
uvicorn main:app --reload
```
The API will be available at `http://127.0.0.1:8000`.

## 3. Frontend Setup (Docusaurus)

The Docusaurus frontend is located in the `src/` directory. (Note: While the source code is in `src/`, you run the commands from the repository root).

```bash
# Navigate to the repository root
cd /path/to/physical-ai-textbook

# Install npm dependencies
npm install

# Run the Docusaurus development server
npm run start
```
The Docusaurus site will be available at `http://localhost:3000`.

## 4. Running the Ingestion Script

To populate the Qdrant vector database with the textbook content, you need to run the ingestion script.

```bash
# Navigate to the scripts directory
cd scripts

# Ensure your backend virtual environment is activated
source ../api/.venv/bin/activate

# Run the script
python ingest.py
```
This script will parse the `.mdx` files from `src/docs`, generate embeddings, and upload them to Qdrant. It should be run whenever the textbook content is updated.
