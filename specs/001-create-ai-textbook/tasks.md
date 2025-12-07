# Tasks: Physical AI & Humanoid Robotics Textbook

**Input**: Design documents from `specs/001-create-ai-textbook/`
**Prerequisites**: `plan.md`, `spec.md`

## Path Conventions
- **Backend**: `api/`
- **Frontend**: `src/` (Docusaurus structure)
- **Scripts**: `scripts/`

---
## Phase 1: Setup (Shared Infrastructure)
**Purpose**: Project initialization and basic structure.

- [ ] T001 [P] Initialize a new Git repository if not already present.
- [ ] T002 [P] Create root monorepo folders: `src/` and `api/` and `scripts/`.
- [ ] T003 [P] Create `.env.example` in `api/` documenting required keys (OPENAI_API_KEY, QDRANT_URL, DATABASE_URL).
- [ ] T004 [P] Create `.env.example` in `src/` documenting required keys (e.g., NEXT_PUBLIC_API_URL).

---
## Phase 2: Foundational (Blocking Prerequisites)
**Purpose**: Core frameworks and servers that MUST be complete before ANY user story can be implemented.

- [ ] T005 [P] Initialize Docusaurus v3 in `src/` using the `classic` typescript template and clean up default content.
- [ ] T006 [P] Configure Tailwind CSS in the Docusaurus project in `src/tailwind.config.js`.
- [ ] T007 [P] Initialize Python environment in `api/` and create `api/requirements.txt`.
- [ ] T008 [P] Add dependencies to `api/requirements.txt`: `fastapi`, `uvicorn`, `qdrant-client`, `openai`, `python-dotenv`, `psycopg2-binary`.
- [ ] T009 [P] Create a basic FastAPI app in `api/main.py` with a "Health Check" endpoint at `/`.

---
## Phase 3: User Story 1 - Core Learning Experience (Priority: P1) 🎯 MVP
**Goal**: A student can access and read the textbook content, structured by modules.
**Independent Test**: A user can navigate to a chapter via the sidebar, read the content, and see code blocks.

### Implementation for User Story 1
- [ ] T010 [US1] Configure `src/docusaurus.config.ts` and `src/sidebars.ts` to reflect the 4 Modules curriculum structure.
- [ ] T011 [P] [US1] Create content file `src/docs/00-intro/physical-ai.md`.
- [ ] T012 [P] [US1] Create content file `src/docs/00-intro/hardware-lab.md`.
- [ ] T013 [P] [US1] Create content file `src/docs/01-ros2/fundamentals.mdx`.
- [ ] T014 [P] [US1] Create content file `src/docs/01-ros2/python-agents.mdx` with `rclpy` code blocks.
- [ ] T015 [P] [US1] Create content file `src/docs/01-ros2/urdf.mdx`.
- [ ] T016 [P] [US1] Create content file `src/docs/02-simulation/gazebo.mdx`.
- [ ] T017 [P] [US1] Create content file `src/docs/03-isaac/isaac-sim-setup.mdx`.
- [ ] T018 [P] [US1] Create content file `src/docs/04-vla/llm-planning.mdx`.

---
## Phase 4: User Story 2 - Interactive AI Tutoring (Priority: P1)
**Goal**: A student can ask the "AI Tutor" questions and get context-aware answers.
**Independent Test**: A user can open the chat widget, ask a question from the book, and receive a relevant answer.

### Implementation for User Story 2
- [ ] T019 [US2] Update `api/main.py` to initialize the Qdrant client using credentials from `.env`.
- [ ] T020 [US2] Create the ingestion script at `scripts/ingest.py`.
- [ ] T021 [US2] Implement file discovery and Markdown-aware chunking logic in `scripts/ingest.py`.
- [ ] T022 [US2] Implement embedding generation and Qdrant upsert logic in `scripts/ingest.py`.
- [ ] T023 [US2] Create the `/api/chat` endpoint in `api/main.py` to handle vector search and return a streaming response from OpenAI.
- [ ] T024 [P] [US2] Create the React chat widget component in `src/components/ChatWidget.tsx`.
- [ ] T025 [US2] Swizzle the Docusaurus Layout component to globally include the ChatWidget in `src/theme/Layout.js`.
- [ ] T026 [US2] Connect the `ChatWidget.tsx` to the backend `/api/chat` endpoint.
- [ ] T027 [US2] Implement the `mouseup` event listener and "Ask AI" tooltip logic for the Highlight-to-Ask feature in `src/theme/Layout.js`.

---
## Phase 5: User Story 3 - Personalized Content Delivery (Priority: P2)
**Goal**: The textbook content adapts to the user's declared skill level and hardware access.
**Independent Test**: A user logged in as "Beginner" sees different content than an "Advanced" user on the same page.

### Implementation for User Story 3
- [ ] T028 [US3] Create a SQL migration script in `api/migrations/` to create the `users` table in Neon.
- [ ] T029 [US3] Configure Better-Auth in the FastAPI application in `api/main.py` to handle signups.
- [ ] T030 [US3] Create a React Auth Context in `src/auth/AuthContext.tsx` to manage user state.
- [ ] T031 [US3] Create a React onboarding modal component in `src/components/OnboardingModal.tsx` to capture user skill levels.
- [ ] T032 [US3] Create the `<Personalized>` React component in `src/components/Personalized.tsx` that conditionally renders its children based on the Auth Context.

---
## Phase 6: Polish & Cross-Cutting Concerns
**Purpose**: Final features and improvements that affect the entire application.

- [ ] T033 [P] Create the translation script `scripts/translate_book.py` to generate `.ur.md` files.
- [ ] T034 [P] Update `src/docusaurus.config.ts` to add `ur` as a supported locale for i18n.
- [ ] T035 Ensure the Docusaurus Language Dropdown appears and functions correctly.
- [ ] T036 Create a root `build.sh` script to orchestrate the frontend and backend build processes.
- [ ] T037 Write comprehensive setup and run instructions in the root `README.md`.

## Dependencies & Execution Order
- **Setup (Phase 1)** and **Foundational (Phase 2)** must be completed before any user stories can begin. Many tasks within these phases are parallelizable.
- **User Story 1 (Phase 3)** is the MVP and can be completed independently after the foundation is laid.
- **User Story 2 (Phase 4)** depends on US1 (for content to exist) and the foundation.
- **User Story 3 (Phase 5)** depends on the foundation. It can be worked on in parallel with US1 and US2 but requires the auth system to be in place.
- **Polish (Phase 6)** should be done last.
