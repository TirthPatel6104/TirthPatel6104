<img src="banner-terminal.svg" width="100%" alt="Tirth Patel — software engineer, AI systems and backend">

**Software engineer focused on AI systems and backend.** I build tested, measured systems: I shipped a forestry growth-modeling platform for the Ontario Ministry of Natural Resources and Forestry, and I write open-source infrastructure for AI agents. Finishing a BSc in Computer Science at Trent University (Dec 2026, GPA 4.0). Based in Toronto, eligible to work in Canada, looking for software engineer and AI/backend roles.

## Selected work

### [ContextBridge](https://github.com/TirthPatel6104/ContextBridge)
Your LLM memory shouldn't be locked inside one chat app. ContextBridge extracts memory from ChatGPT and Claude conversations, redacts secrets and PII, and hands the next model only the parts that matter. It runs offline as a CLI, a local dashboard and a Chrome extension, or as a FastAPI service on PostgreSQL + pgvector, containerized for AWS and traced with OpenTelemetry.

`Python` `FastAPI` `PostgreSQL` `pgvector` `Docker` `AWS` `OpenTelemetry`

**297 tests · 92% coverage · golden retrieval harness gates CI (84 queries, MRR 82%) · pgvector HNSW query in 1.9 ms over 50k vectors at 0.99 recall**

### [Substrate](https://github.com/TirthPatel6104/substrate)
Coding agents forget everything between sessions. Substrate is a local-first MCP server that gives them typed memory, hybrid FTS5 + vector recall, lease-locked task handoff between agents, and a deterministic command-safety gate with no LLM in the loop. Python standard library only.

`Python` `MCP` `SQLite FTS5` `JSON-RPC`

**27 MCP tools · 361 tests · 178-command safety regression corpus · zero network calls by default**

### [Forest Growth & Yield Analytics System](https://github.com/TirthPatel6104/BA-growth-tool-public)
Client project for the Ontario Ministry of Natural Resources and Forestry (Sept 2025 – Apr 2026). Stand-level basal-area growth models for 13 species and forest-unit groups on real inventory data, with a leakage-aware benchmark of 17 algorithms and conformal prediction intervals. The linked repository is the public edition, running on a synthetic dataset.

`FastAPI` `SQLAlchemy 2.0` `React 19` `TypeScript` `PostgreSQL`

**25 REST endpoints · 89 tests · Playwright E2E with accessibility scans · CI quality gates**

## Skills

| | |
|---|---|
| **Backend** | Python · FastAPI · Flask · SQLAlchemy · REST / OpenAPI · PostgreSQL + pgvector · SQLite · SQL Server |
| **AI / LLM** | RAG · BM25 + embedding retrieval · FAISS · Model Context Protocol · OpenAI / Anthropic / Ollama · retrieval evals |
| **ML** | scikit-learn · XGBoost · LightGBM · statsmodels · conformal prediction |
| **Frontend** | React · TypeScript · Next.js · Vite · Tailwind |
| **Quality** | pytest · Playwright · ruff · mypy · GitHub Actions · Docker · OpenTelemetry · TDD |
| **Also** | AWS (App Runner, RDS, ECR) · Terraform · Java · C# · Bash |

## Contact
[LinkedIn](https://www.linkedin.com/in/tirthpatel610)
