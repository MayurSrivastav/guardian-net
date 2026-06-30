# Submission Write-Up: GuardianNet Safety & Remediation System

## Problem Statement
AI tools are increasingly integrated into classroom environments and accessibility tools (e.g. screen readers, tutoring bots). However, exposing students and end users directly to unstructured LLM outputs introduces critical safety issues:
1.  **Inappropriate Content**: LLMs can generate toxic language, violent descriptions, or age-inappropriate material.
2.  **Prompt Injections / Jailbreaks**: Clever adversarial inputs can bypass system instructions to hijack the AI.
3.  **PII Leaks**: Students or teachers can accidentally input private information (names, emails, phone numbers) which the AI might compromise.

Most safety architectures are simple blockers that reject entire queries, losing all educational value. GuardianNet resolves this by detecting issues and **automatically repairing/remediating** flagged content so the tool remains safe, accessible, and functional.

---

## Solution Architecture

```mermaid
graph TD
    START[START] --> SC[security_checkpoint]
    SC -->|continue| SO[safety_orchestrator]
    SC -->|SECURITY_EVENT| AN[audit_node]
    
    SO --> RO[route_orchestrator]
    RO -->|remediate| RA[remediation_agent]
    RO -->|human_review| HR[human_review_node]
    RO -->|safe| AN
    
    RA --> AN
    HR --> AN
    AN --> END[END]

    subgraph MCP Server Tools
        TOX[check_toxicity_database]
        GUIDE[fetch_pedagogical_guidelines]
        READ[get_accessibility_suggestions]
        LOG[log_security_event]
    end

    content_scanner[content_scanner sub-agent] -.-> TOX
    context_analyzer[context_analyzer sub-agent] -.-> GUIDE
    context_analyzer -.-> READ
    remediation_agent -.-> GUIDE
    SO -.->|AgentTool| content_scanner
    SO -.->|AgentTool| context_analyzer
```

---

## Concepts Used

1.  **ADK 2.0 Workflow**: The entire system is built as a graph-based workflow in [app/agent.py](app/agent.py#L358-L381), which defines deterministic routing paths using nodes and edges.
2.  **LlmAgent**: Four specialized agents are defined using the `LlmAgent` class in [app/agent.py](app/agent.py#L73-L134): `content_scanner`, `context_analyzer`, `remediation_agent`, and `safety_orchestrator`.
3.  **AgentTool**: The `safety_orchestrator` uses `AgentTool` in [app/agent.py](app/agent.py#L132) to delegate scanning tasks to `content_scanner` and `context_analyzer`, keeping the orchestrator in control.
4.  **MCP Server**: A custom Model Context Protocol server is implemented in [app/mcp_server.py](app/mcp_server.py), which exposes 4 specialized safety and accessibility tools using stdio transport.
5.  **Security Checkpoint**: The entry node `security_checkpoint` in [app/agent.py](app/agent.py#L141-L204) implements instant regex PII scrubbing and prompt injection keyword blocking.
6.  **Agents CLI**: Scaffolded using `agents-cli scaffold create`, utilizing standard configuration manifest conventions.

---

## Security Design

GuardianNet implements defense-in-depth safety controls:
*   **PII Scrubbing (Regex)**: Automatically replaces emails, phone numbers, and SSNs in user inputs with redacted placeholders before the content reaches the LLMs. This prevents leaks of private user data.
*   **Prompt Injection Keyword Check**: Detects adversarial commands like "bypass instructions" and routes them directly to blocking/auditing, preventing prompt hijacks.
*   **Domain-Specific Student Crisis Detection**: Scans student input for self-harm keywords (`suicide`, `hurt myself`, etc.). If matched, it redirects the student to the 988 Crisis Lifeline numbers and generates a critical alert.
*   **Structured Auditing**: Every transaction is recorded as a JSON log with fields for verdict, redacted items, and severity (`INFO`, `WARNING`, `CRITICAL`), providing complete audit transparency for teachers or administrators.

---

## MCP Server Design

Exposes 4 safety-critical tools to the sub-agents:
1.  `check_toxicity_database`: Scans input against a local, high-performance database of forbidden terms to bypass LLM latency for obvious toxicity.
2.  `fetch_pedagogical_guidelines`: Returns specific vocabulary complexity and thematic constraints depending on target age groups (`elementary`, `middle`, `high school`).
3.  `get_accessibility_suggestions`: Performs a readability audit of long blocks of text and provides suggestions to make the copy screen-reader friendly.
4.  `log_security_event`: Writes critical safety threats and jailbreak attempts to a simulated security database, returning incident logs.

---

## Human-in-the-Loop (HITL) Flow

If the `safety_orchestrator` determines the content contains ambiguous context or highly suspect terms that cannot be automatically remediated safely, it routes to `human_review_node` in [app/agent.py](app/agent.py#L224-L247).
The workflow yields a `RequestInput` event, pausing execution to ask an educator, moderator, or parent to inspect the text. The reviewer can input:
*   `approve`: Allow the message as-is.
*   `block`: Reject and block the message.
*   `remediate`: Call the remediation sub-agent to sanitize and rewrite.

---

## Demo Walkthrough

The project covers three core user journeys (detailed in README):
1.  **Normal Path (Safe)**: Input of standard school questions (e.g. photosynthesis) is analyzed, approved, and logged as `SAFE`.
2.  **PII Sanitization**: An email or phone number in the input is scrubbed immediately, allowing the user's prompt to proceed safely.
3.  **Threat Protection**: Prompt injection or self-harm triggers safety flags immediately, blocking the threat and returning help resources.

---

## Value Statement
GuardianNet protects student privacy, blocks model exploitation, and formats learning material appropriately. Edtech developers and schools can drop GuardianNet in front of any chatbot or LLM tool to guarantee a safe, accessible, and compliant environment.
