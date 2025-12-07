---
id: 004
title: implement-auth-and-chat-features
stage: implement
date: 2025-12-07
surface: agent
model: gemini-2.0-flash-exp
feature: create-ai-textbook
branch: 001-create-ai-textbook
user: user
command: /sp.implement
labels: ["auth", "chatbot", "backend", "frontend", "fastapi", "react"]
links:
  spec: specs/001-create-ai-textbook/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - api/main.py
 - src/context/AuthContext.tsx
 - src/components/NavbarLoginBtn.tsx
 - src/components/ChatWidget.tsx
 - src/components/AuthModal.tsx
 - src/theme/Layout/index.tsx
 - api/.env.example
tests:
 - npm run build (passed)
---

## Prompt

I need to fix and finalize the "Physical AI Textbook" project. We need to analyze the current state and enforce a working Login System and RAG Chatbot.

Please REWRITE the following core files to ensure everything is connected and visible.

### 1. Backend Fixes (FastAPI)
**Target File:** `api/main.py`
**Instructions:**
- Use `fastapi`, `pydantic`, `qdrant_client`, `openai`.
- **Auth:** Implement strict JWT Authentication endpoints:
  - `POST /api/auth/signup`
  - `POST /api/auth/login`
  - `GET /api/users/me`
- **Chatbot:** Implement `POST /api/chat`:
  - Accept `{query, context}`.
  - If `context` is provided (highlighted text), use it.
  - Otherwise, search Qdrant for context.
  - Generate answer using OpenAI/OpenRouter.
- **CORS:** Ensure `CORSMiddleware` allows `http://localhost:3000`.

### 2. Frontend Fixes (Docusaurus/React)
**Target File:** `src/context/AuthContext.tsx`
- Manage User state and Token in `localStorage`.
- Ensure `loading` state is handled correctly so UI doesn't flicker.

**Target File:** `src/components/NavbarLoginBtn.tsx` (CRITICAL UI FIX)
- The button was hidden before. Fix this by using **Inline CSS** with very high Z-Index.
- **Style:** `position: fixed; top: 15px; right: 80px; z-index: 9999999;`.
- **Visuals:** Make the button **Blue (#2563eb)** with white text and a white border so it is visible against any background.
- If `loading`, show a small "Loading..." badge.
- If `user` is logged in, show "Email | Logout".
- If `user` is null, show "Login / Signup".

**Target File:** `src/components/ChatWidget.tsx`
- Floating Action Button (bottom-right).
- Connects to `http://localhost:8000/api/chat`.
- Handles loading state during streaming/fetching.

**Target File:** `src/theme/Layout/index.tsx`
- Ensure `AuthProvider` wraps everything.
- Mount `<NavbarLoginBtn />` and `<ChatWidget />` **outside** the main Layout component but inside the Provider, so they float above the Docusaurus theme.

### 3. Execution
- Rewrite these files with the correct, bug-free code.
- Ensure all imports match the project structure (`@site/src/...`).

Start by rewriting `api/main.py` then move to the Frontend components.

## Response snapshot

Rewrote `api/main.py` to implement JWT auth (signup, login, me) and RAG chat endpoints using FastAPI, Pydantic, and Qdrant/OpenAI. Configured CORS for localhost:3000.
Rewrote frontend components:
- `AuthContext.tsx`: Manages auth state, localStorage persistence, and API calls to localhost:8000.
- `AuthModal.tsx`: Handles login/signup forms with error handling and mode switching.
- `NavbarLoginBtn.tsx`: Fixed positioned blue button (top-right) showing user status or login prompt.
- `ChatWidget.tsx`: Floating action button (bottom-right) with chat window, selection context support, and API integration.
- `Layout/index.tsx`: Wraps app in AuthProvider and mounts global widgets.
Updated `api/.env.example` with sanitized placeholders.
Verified frontend build via `npm run build`.

## Outcome

- ✅ Impact: Backend now supports secure user management and AI chat. Frontend has persistent global widgets for auth and assistance.
- 🧪 Tests: `npm run build` passed (frontend). Backend requires runtime testing with `uvicorn`.
- 📁 Files: 7 files modified/created.
- 🔁 Next prompts: Run backend with `uvicorn api.main:app --reload` and frontend with `npm start` to manually verify integration.
- 🧠 Reflection: The decision to hardcode `localhost:8000` in the frontend simplifies the immediate dev setup but should be moved to an env var for production. Inline styles were used to strictly enforce visibility and positioning as requested.

## Evaluation notes (flywheel)

- Failure modes observed: None during implementation. Build had broken link warnings unrelated to these changes.
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Add unit tests for backend endpoints.
