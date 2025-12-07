# Phase 1: Data Model

**Date**: 2025-12-07
**Status**: Completed

This document outlines the key data entities for the "Physical AI & Humanoid Robotics Textbook" platform.

## 1. User Entity

Represents a learner on the platform. This entity is critical for the authentication and personalization features.

- **Storage**: Neon (Serverless Postgres)
- **Schema**:
  - `id`:
    - **Type**: `UUID`
    - **Description**: Primary key, uniquely identifies the user.
    - **Constraints**: Not null, unique.
  - `email`:
    - **Type**: `String`
    - **Description**: The user's email address, used for login.
    - **Constraints**: Not null, unique.
  - `software_skill`:
    - **Type**: `Enum`
    - **Description**: The user's self-reported software skill level.
    - **Values**: `Beginner`, `Intermediate`, `Advanced`.
    - **Constraints**: Not null.
  - `hardware_access`:
    - **Type**: `Enum`
    - **Description**: The user's self-reported access to physical hardware.
    - **Values**: `Simulation_Only`, `Has_Jetson`, `Has_Humanoid`.
    - **Constraints**: Not null.

## 2. Content Chunk Entity

Represents a piece of text from the textbook, indexed for the RAG chatbot. This is not a relational entity but a document in the vector store.

- **Storage**: Qdrant Cloud (Vector Database)
- **Schema (Payload)**:
  - `text_content`:
    - **Type**: `String`
    - **Description**: The raw text content of the chunk (e.g., a paragraph).
  - `source_url`:
    - **Type**: `String`
    - **Description**: The URL of the page where the content originated.
  - `source_header`:
    - **Type**: `String`
    - **Description**: The specific chapter or section header the text belongs to.
  - `embedding_vector`:
    - **Type**: `Vector`
    - **Description**: The embedding vector generated from `text_content` using OpenAI's `text-embedding-3-small`.
