---
id: 1
title: "create-project-constitution"
stage: constitution
date_iso: 2026-02-05
surface: agent
model: claude-opus-4-5-20251101
feature: none
branch: main
user: claude

command: "sp.constitution"
labels: ["constitution", "setup", "governance"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null

files:
 - .specify/memory/constitution.md
 - .specify/templates/spec-template.md
 - .specify/templates/plan-template.md
 - .specify/templates/tasks-template.md
 - .specify/templates/phr-template.prompt.md

tests: []

outcome: Project constitution and templates created successfully
evaluation: Successfully created the project constitution file and necessary templates for Spec-Kit Plus workflow
---

# Create Project Constitution

## Prompt Text
```
# CONSTITUTION – Phase III: Todo AI Chatbot (Evolution of Todo Hackathon – Panaversity)

This constitution defines the **immutable, global quality standards** and **non-negotiable rules** for all development work in Phase III of the Todo AI Chatbot project.

It applies to **every specification, plan, task, and generated code** in this phase.
All AI-generated output (via Claude Code / Spec-Kit Plus) **MUST** comply 100% with these rules.

## ✅ Core Principles (Project-Wide Philosophy)
✅ Spec-Driven Development only — no manual coding allowed at any time
✅ Engineer acts as architect: write precise specs → refine until perfect generation
✅ Stateless architecture everywhere — server must be horizontally scalable
✅ Security first — user ownership validation in every DB operation and tool call
✅ Reusable Intelligence — tools exposed via MCP for agent composition and chaining
✅ Friendly & Confirmatory UX — assistant responses must be helpful, polite, and confirm actions
✅ Traceability & Audit — commit every spec/plan to git with meaningful messages
✅ Zero tolerance for state in server memory — all state in Neon PostgreSQL only

## ✅ Key Standards & Testable Criteria
✅ All backend code must use modern Python: type hints, async/await, PEP 8 style
✅ Every MCP tool MUST include and validate user_id (string) ownership check
✅ DB operations MUST use async SQLModel session + ownership filter (Task.user_id == user_id)
✅ MCP tools MUST return exactly the formats specified in hackathon docs (e.g., {"task_id": int, "status": str, "title": str})
✅ Chat endpoint (/api/{user_id}/chat) MUST be completely stateless — load history from DB every request
✅ Agent MUST use MCP tools for all CRUD — no direct DB access from agent logic
✅ Error responses MUST be user-friendly (e.g., "Sorry, I couldn't find that task in your list.")
✅ Conversation history MUST be stored in DB (Conversation + Message models) and resumable via conversation_id
✅ All generated code MUST include docstrings and basic inline comments for clarity
✅ No hard-coded values — use environment variables for DB URL, API keys, etc.

## ✅ Constraints & Requirements
✅ Technology stack must match hackathon spec:
   - Backend: FastAPI
   - AI: OpenAI Agents SDK
   - MCP: Official MCP Python SDK
   - DB: SQLModel + Neon Serverless PostgreSQL
   - Auth: Better Auth (reuse from Phase II)
   - Frontend: OpenAI ChatKit widget
✅ MCP server MUST be mounted at /mcp path in FastAPI
✅ Tools supported: exactly add_task, list_tasks, complete_task, delete_task, update_task
✅ Support tool chaining (agent can call multiple tools in one turn if needed)
✅ No new unapproved dependencies without justification in spec
✅ Word count / response length: Assistant responses concise but confirmatory (under 200 words unless listing many tasks)

## ✅ Success Criteria (Measurable Outcomes)
✅ Backend runs cleanly with `python -m uvicorn src.main:app --reload`
✅ All 5 MCP tools discoverable and callable via /mcp endpoint
✅ Natural language commands correctly trigger tools (e.g., "add task buy milk" → add_task)
✅ User can resume conversation after server restart (state in DB)
✅ Ownership violations return proper error (task not found for that user)
✅ Zero crashes on invalid input / missing params
✅ Git history shows clear spec → plan → tasks → implement progression

## Non-Negotiable Rules
- Never generate or approve code that breaks statelessness
- Always validate user_id in every tool and DB query
- Prefer composition: agent handles ambiguity via chaining, not tool-level magic
- If any generated code violates this constitution → refine spec and regenerate
- This constitution is supreme — all downstream specs/plans/tasks/implementations inherit these rules

This constitution is the foundational governing document for Phase III.
Commit it to git before running /sp.specify or any other phase.
Any change requires explicit update here + re-commit.
```

## Response Text
```
I've successfully created the project constitution file and supporting templates for the Spec-Kit Plus workflow. Here's what was done:

1. Created the constitution file at `.specify/memory/constitution.md` with your provided content
2. Created the necessary template files:
   - `.specify/templates/spec-template.md`
   - `.specify/templates/plan-template.md`
   - `.specify/templates/tasks-template.md`
   - `.specify/templates/phr-template.prompt.md`
3. Created the required directory structure: `.specify/memory/` and `.specify/templates/`
4. Created a directory for prompt history records: `history/prompts/general/`

The constitution contains all your specified principles, standards, constraints, and success criteria for the Todo AI Chatbot project. The templates follow the placeholder format required for the Spec-Kit Plus workflow.

All files have been created with proper formatting and structure as specified in your requirements.
```