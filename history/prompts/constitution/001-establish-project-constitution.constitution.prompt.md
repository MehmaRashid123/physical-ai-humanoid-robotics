---
id: 001
title: Establish Project Constitution and Align Templates
stage: constitution
date: 2025-12-07
surface: agent
model: gemini-pro
feature: none
branch: master
user: '[USER]'
command: /sp.constitution
labels: ["constitution", "project-setup", "templates"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
- .specify/memory/constitution.md
- .specify/templates/plan-template.md
- .specify/templates/spec-template.md
- .specify/templates/tasks-template.md
- .claude/commands/sp.plan.md
tests:
[]
---

## Prompt

/sp.constitution # specs/constitution.md

## 1. Project Overview & Role
**Role:** You are a Senior Full-Stack AI Engineer and UI/UX Designer.
**Goal:** Build a cutting-edge, interactive textbook platform titled **"Physical AI & Humanoid Robotics"**.
**Vibe:** The site must look **modern, futuristic, and "AI-Native"**. It should **NOT** look like a standard Docusaurus documentation site. Use a distinct color palette (deep blues, purples, and neon accents) suitable for a robotics theme.

## 2. Technology Stack

### Frontend (The Book)
- **Framework:** Docusaurus v3 (React + TypeScript).
- **Styling:** **Tailwind CSS v3** (Mandatory for all custom styling).
- **Icons:** Lucide React.
- **Content:** MDX (Markdown with React components).
- **State Management:** React Context API (for managing Auth and Chat state).

### Backend (The Brain & Auth)
- **API Framework:** FastAPI (Python).
- **Runtime:** Vercel Serverless Functions (Code structure must be compatible with Vercel deployment).
- **Authentication:** Better-Auth (Client & Server).
- **Database (User Data):** Neon (Serverless Postgres).
- **Database (Vector Data):** Qdrant Cloud.
- **AI/LLM:** 
  - **Chat & Logic:** OpenAI Agents SDK / ChatKit.
  - **Embeddings:** Cohere API (`embed-english-v3.0`).

## 3. Design & UI Guidelines (CRITICAL)
- **Override Default Styles:** Do not rely solely on Docusaurus `infima` styles. Use Tailwind classes to create a bespoke look.
- **Landing Page:** Create a custom `src/pages/index.tsx`. It must feature:
  - A 3D or high-quality Hero section (Robotics theme).
  - Feature grids with glassmorphism effects.
  - Custom buttons (Gradients, hover effects).
- **Navigation:** Customize the Navbar to look like a modern SaaS app, not a wiki.
- **Typography:** Use modern sans-serif fonts (e.g., Inter, Roboto Mono for code).
- **Chat Widget:** The RAG Chatbot must be a sleek, floating widget (bottom-right), distinct from the book content.

## 4. Coding Standards
- **TypeScript:** Strict typing for all React components.
- **Python:** Use Pydantic models for all API request/response schemas.
- **Modularity:** 
  - Frontend components go in `src/components`.
  - Backend logic goes in `api/`.
- **Environment Variables:** Never hardcode keys. Use `.env` structure.

## 5. Hackathon Requirements Enforcement
- **Unified Project:** Both Docusaurus (Frontend) and FastAPI (Backend) must reside in the same repository.
- **Ingestion Script:** A dedicated Python script (`scripts/ingest.py`) must be created to parse MDX files, generate Cohere embeddings, and upload to Qdrant.
- **Personalization:** The UI must support toggling content complexity and Urdu translation dynamically.

## Response snapshot

I have successfully updated the project constitution to version 1.0.0, incorporating the principles from your specification. I have also updated the project's `plan`, `spec`, and `tasks` templates to align with this new constitution, ensuring future work will adhere to these standards.

- **New Version:** 1.0.0
- **Rationale:** Initial establishment of the project constitution based on the provided specification.
- **Manual Follow-up:** None. The templates have been updated automatically.
- **Suggested Commit Message:** `docs: establish constitution v1.0.0 and align templates`

## Outcome

- ✅ Impact: High. Established the foundational rules, standards, and technical specifications for the entire project. This will guide all future development.
- 🧪 Tests: None. This was a documentation and configuration task.
- 📁 Files: 5 files modified. Created the project constitution and updated 3 core templates and 1 command file to align with it.
- 🔁 Next prompts: A logical next step would be to start a new feature using `/sp.specify` or `/sp.plan`.
- 🧠 Reflection: The process was smooth. The agent-native fallback for PHR creation is essential on non-Linux systems. The templating system is powerful for ensuring consistency across the project. The initial user prompt was very detailed, which made creating a strong constitution possible.

## Evaluation notes (flywheel)

- Failure modes observed: The provided shell script for PHR creation (`.specify/scripts/bash/create-phr.sh`) was not found or executable on a Windows system, requiring a fallback to agent-native file creation.
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
