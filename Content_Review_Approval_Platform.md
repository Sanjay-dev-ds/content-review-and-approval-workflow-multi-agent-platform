# AI Content Review & Approval Operations Center

## Enterprise Multi-Agent AI Platform for Intelligent Content Review and Approval

---

# 1. Introduction

## 1.1 Overview

AI Content Review & Approval Operations Center is a real-time multi-agent orchestration platform designed to automate and optimize content creation, review, compliance checking, and publishing using Large Language Models (LLMs), external APIs, graph-based workflows, and intelligent agent collaboration.

The platform leverages:

- LangGraph for graph orchestration
- LangChain for tool abstraction
- FastAPI for backend services
- WebSockets for real-time streaming
- Layered Architecture for scalability
- Repository Pattern for data access
- Singleton Clients for external connectors
- Multi-agent collaboration for task execution

The system enables users to submit content creation requests while multiple specialized AI agents collaboratively write, research, review, check compliance, seek human approval, and publish content in real time.

---

# 2. Objectives

## 2.1 Technical Objectives

- Demonstrate production-grade multi-agent orchestration for content workflows
- Showcase graph streaming using LangGraph
- Stream agent execution via WebSockets
- Implement LLM-based reviewer with structured acceptance criteria
- Enforce human-in-the-loop gate before publishing
- Implement scalable layered architecture
- Follow clean architecture principles
- Separate business logic from infrastructure
- Support extensibility for future agents and channels

---

# 3. Functional Scope

## 3.1 User Features

- Natural language content request submission
- AI-driven content drafting
- Automated research and fact-checking
- Brand and policy compliance scanning
- LLM-based structured review with acceptance criteria scoring
- Rejection loop: agents auto-fix per reviewer criteria
- Human-in-the-loop approval gate before publish
- Multi-channel publishing (CMS, social, email)
- Real-time execution streaming
- Audit trail and decision logging

---

# 4. High-Level Architecture

```mermaid
flowchart TD

    UI[React Frontend]

    UI -->|REST API| API
    UI -->|WebSocket Streaming| WS

    API --> ORCHESTRATOR
    WS --> ORCHESTRATOR

    subgraph Multi-Agent Orchestration
        ORCHESTRATOR[LangGraph Orchestrator]

        ORCHESTRATOR --> COORDINATOR
        COORDINATOR --> WRITER_AGENT
        COORDINATOR --> RESEARCHER_AGENT
        COORDINATOR --> COMPLIANCE_AGENT

        WRITER_AGENT --> REVIEWER_AGENT
        RESEARCHER_AGENT --> REVIEWER_AGENT
        COMPLIANCE_AGENT --> REVIEWER_AGENT

        REVIEWER_AGENT -->|rejected + criteria| ORCHESTRATOR
        REVIEWER_AGENT -->|accepted| HUMAN_GATE

        HUMAN_GATE -->|changes requested| ORCHESTRATOR
        HUMAN_GATE -->|approved| PUBLISHER_AGENT
    end

    subgraph External Services
        CMS_API[CMS APIs]
        SOCIAL_API[Social Media APIs]
        EMAIL_API[Email Campaign APIs]
        NOTIFY_API[Notification APIs]
        POLICY_API[Policy & Compliance APIs]
    end

    PUBLISHER_AGENT --> CMS_API
    PUBLISHER_AGENT --> SOCIAL_API
    PUBLISHER_AGENT --> EMAIL_API
    HUMAN_GATE --> NOTIFY_API
    COMPLIANCE_AGENT --> POLICY_API
```

---

# 5. Multi-Agent Design

## 5.1 Coordinator Agent

Responsibilities:

- Understand user content request and intent
- Extract content constraints (type, channel, tone, audience)
- Determine execution flow
- Route tasks to specialized agents
- Maintain and update shared task state

---

## 5.2 Writer Agent

Responsibilities:

- Draft content from brief or template
- Revise drafts based on reviewer rejection criteria
- Apply style guide and tone of voice rules
- Generate section-level content on demand

Tools:

- `file_read` — read existing drafts and templates
- `file_write` — save new or revised drafts
- `get_style_guide` — fetch brand and tone guidelines
- `grammar_check` — call grammar and style API
- `generate_section` — invoke sub-LLM for specific sections

---

## 5.3 Researcher Agent

Responsibilities:

- Verify facts and claims in the draft
- Search internal knowledge base and web sources
- Retrieve and summarize reference documents
- Supply citations for assertions

Tools:

- `web_search` — search the web for facts and references
- `rag_query` — query internal vector store or knowledge base
- `fetch_url` — fetch and extract content from a URL
- `summarize_doc` — summarize a retrieved document
- `cite_sources` — format citations from retrieved chunks

---

## 5.4 Compliance Agent

Responsibilities:

- Scan content against brand and legal policy rules
- Flag policy violations with structured issue reports
- Retrieve jurisdiction-specific guidelines
- Auto-redact sensitive or non-compliant terms

Tools:

- `policy_check` — run content against brand and legal rules
- `flag_issue` — write structured issue report to shared state
- `get_legal_guidelines` — retrieve jurisdiction-specific rules
- `redact_sensitive` — auto-redact PII or non-compliant terms

---

## 5.5 LLM Reviewer Agent

Responsibilities:

- Score draft against acceptance criteria rubric
- Produce structured rejection report per failing criterion
- Map each failure to the responsible agent for targeted fixes
- Approve content once all criteria are met
- Maintain review iteration history to prevent repeated loops

Tools:

- `get_acceptance_criteria` — fetch rubric and scoring thresholds by content type and channel
- `score_content` — run draft through each criterion and return per-criterion scores
- `flag_criterion_failure` — write structured failure note to shared state for a specific criterion
- `approve_content` — mark draft as reviewer-approved and advance state to human gate
- `get_review_history` — fetch previous reviewer iterations to detect repeat failures

Reviewer Output Schema (rejection case):

```json
{
  "verdict": "rejected",
  "score": 62,
  "failures": [
    {
      "criterion": "factual_accuracy",
      "agent": "researcher",
      "note": "Claim about Q3 revenue is unverified",
      "severity": "block"
    },
    {
      "criterion": "brand_tone",
      "agent": "writer",
      "note": "Paragraph 2 is too formal for the target channel",
      "severity": "block"
    },
    {
      "criterion": "policy_compliance",
      "agent": "compliance",
      "note": "Missing required legal disclaimer",
      "severity": "block"
    }
  ]
}
```

---

## 5.6 Human Review Gate

Responsibilities:

- Notify assigned human reviewer with draft link and LLM reviewer score
- Wait for human decision (approve or reject with comments)
- Route human revision notes back to the Orchestrator for targeted agent fixes
- Log human decision to the audit trail
- Unlock publisher agent on approval

Tools:

- `send_review_notification` — notify human reviewer with draft URL, summary, and score
- `poll_human_decision` — poll for human approve or reject decision with timeout
- `get_human_comments` — retrieve revision notes left by the human reviewer
- `log_human_decision` — write human decision and comments to the audit trail
- `advance_to_publish` — unlock publisher agent and set final publish metadata

---

## 5.7 Publisher Agent

Responsibilities:

- Push approved content to target channels
- Schedule posts at the configured time
- Notify the team upon successful publish
- Record publish event in the audit trail

Tools:

- `cms_publish` — push content to WordPress, Contentful, or Sanity
- `schedule_post` — set publish date and time
- `social_post` — post to LinkedIn, Twitter/X, or other social platforms
- `send_email_campaign` — trigger Mailchimp or Klaviyo campaign send
- `notify_team` — post a Slack or Teams message with the publish link
- `log_publish_event` — write the publish record to the audit trail

---

# 6. LangGraph Workflow

```mermaid
flowchart TD

    START --> COORDINATOR

    COORDINATOR --> WRITER_AGENT
    COORDINATOR --> RESEARCHER_AGENT
    COORDINATOR --> COMPLIANCE_AGENT

    WRITER_AGENT --> REVIEWER_AGENT
    RESEARCHER_AGENT --> REVIEWER_AGENT
    COMPLIANCE_AGENT --> REVIEWER_AGENT

    REVIEWER_AGENT -->|rejected + criteria| ORCHESTRATOR
    ORCHESTRATOR -->|fix writer issues| WRITER_AGENT
    ORCHESTRATOR -->|fix research issues| RESEARCHER_AGENT
    ORCHESTRATOR -->|fix compliance issues| COMPLIANCE_AGENT

    REVIEWER_AGENT -->|accepted| HUMAN_GATE

    HUMAN_GATE -->|changes requested| ORCHESTRATOR
    HUMAN_GATE -->|approved| PUBLISHER_AGENT

    PUBLISHER_AGENT --> END
```

---

# 7. Reviewer Loop Design

## 7.1 Loop Guard

The reviewer loop includes a circuit breaker to prevent infinite iteration.

```python
state = {
    "draft_id": "...",
    "review_iterations": 0,
    "max_review_iterations": 5,
    "criteria_failure_counts": {},
    "escalate_on_repeat_failure": 3
}

# Orchestrator checks on each loop:
if state["review_iterations"] >= state["max_review_iterations"]:
    invoke_tool("escalate_to_human", reason="max iterations reached")

for criterion, count in state["criteria_failure_counts"].items():
    if count >= state["escalate_on_repeat_failure"]:
        invoke_tool("escalate_to_human", reason=f"criterion '{criterion}' repeatedly failing")
```

## 7.2 Targeted Agent Routing

The Orchestrator reads `failures[].agent` from the reviewer output and only re-invokes the agents responsible for failing criteria — not the full pipeline.

```python
for failure in reviewer_output["failures"]:
    invoke_agent(
        agent=failure["agent"],
        instruction=failure["note"],
        criterion=failure["criterion"]
    )
```

---

# 8. Streaming Architecture

## 8.1 WebSocket Streaming

The platform streams:

- Active graph nodes
- Agent execution states
- Reviewer scoring events
- Criterion pass/fail events
- Human gate status updates
- Tool calls and API execution events
- Intermediate draft outputs
- Final published content confirmation

---

# 9. Layered Architecture

The system follows strict layered architecture principles.

## 9.1 Architecture Layers

### API Layer

Responsibilities:

- REST endpoints
- WebSocket endpoints
- Request validation
- Response serialization

No business logic allowed.

---

### Service Layer

Responsibilities:

- Business workflows
- Agent orchestration
- Domain logic
- Reviewer loop management
- Human gate coordination
- Coordination between components

Contains all business logic.

---

### Data Layer

Responsibilities:

- Database operations
- External API integrations
- Repository implementations
- Connector clients

No business rules allowed.

---

# 10. Repository Pattern

Repositories abstract all persistence logic.

Benefits:

- Decouples business logic from databases
- Enables easy testing
- Supports multiple database providers
- Improves maintainability

---

# 11. Singleton Connector Pattern

External API connectors use singleton instances.

Benefits:

- Connection reuse
- Reduced initialization overhead
- Shared configuration
- Improved performance

Examples:

- CMS API client
- Social media API client
- Email campaign client
- Compliance policy client
- LLM client

---

# 12. LLM Client Placement Best Practices

LLM clients should NOT exist inside agents directly.

Recommended approach:

- Centralized LLM client manager
- Shared singleton instances
- Provider abstraction layer
- Configurable model routing

Benefits:

- Consistent configuration
- Easier provider switching
- Centralized observability
- Token usage monitoring
- Retry handling

---

# 13. Enterprise Folder Structure

```text
backend/
│
├── app/
│   │
│   ├── api/
│   │   │
│   │   ├── v1/
│   │   │   ├── routes/
│   │   │   │   ├── content_routes.py
│   │   │   │   ├── websocket_routes.py
│   │   │   │   ├── review_routes.py
│   │   │   │   └── health_routes.py
│   │   │   │
│   │   │   ├── request_models/
│   │   │   ├── response_models/
│   │   │   └── dependencies/
│   │
│   ├── services/
│   │   │
│   │   ├── orchestration/
│   │   │   ├── graph_service/
│   │   │   ├── streaming_service/
│   │   │   └── state_management/
│   │   │
│   │   ├── agents/
│   │   │   ├── coordinator_agent/
│   │   │   ├── writer_agent/
│   │   │   ├── researcher_agent/
│   │   │   ├── compliance_agent/
│   │   │   ├── reviewer_agent/
│   │   │   ├── human_gate/
│   │   │   └── publisher_agent/
│   │   │
│   │   ├── domain/
│   │   │   ├── content_planning/
│   │   │   ├── review_criteria/
│   │   │   ├── approval_workflow/
│   │   │   └── publishing/
│   │   │
│   │   └── tool_execution/
│   │
│   ├── data/
│   │   │
│   │   ├── repositories/
│   │   │   ├── base/
│   │   │   ├── content_repository/
│   │   │   ├── review_repository/
│   │   │   ├── audit_log_repository/
│   │   │   └── user_repository/
│   │   │
│   │   ├── database/
│   │   │   ├── models/
│   │   │   ├── session/
│   │   │   ├── migrations/
│   │   │   └── connection/
│   │   │
│   │   ├── connectors/
│   │   │   ├── llm/
│   │   │   │   ├── llm_client_manager/
│   │   │   │   ├── openai_connector/
│   │   │   │   ├── anthropic_connector/
│   │   │   │   └── provider_factory/
│   │   │   │
│   │   │   ├── cms/
│   │   │   │   ├── wordpress_connector/
│   │   │   │   ├── contentful_connector/
│   │   │   │   └── sanity_connector/
│   │   │   │
│   │   │   ├── social/
│   │   │   │   ├── linkedin_connector/
│   │   │   │   └── twitter_connector/
│   │   │   │
│   │   │   ├── email/
│   │   │   │   ├── mailchimp_connector/
│   │   │   │   └── klaviyo_connector/
│   │   │   │
│   │   │   ├── compliance/
│   │   │   │   └── policy_connector/
│   │   │   │
│   │   │   ├── notification/
│   │   │   │   ├── slack_connector/
│   │   │   │   └── teams_connector/
│   │   │   │
│   │   │   └── search/
│   │   │       ├── web_search_connector/
│   │   │       └── rag_connector/
│   │   │
│   │   └── cache/
│   │
│   ├── core/
│   │   │
│   │   ├── config/
│   │   ├── logging/
│   │   ├── security/
│   │   ├── exceptions/
│   │   └── constants/
│   │
│   ├── schemas/
│   │   │
│   │   ├── state/
│   │   ├── domain/
│   │   ├── review/
│   │   │   ├── acceptance_criteria/
│   │   │   ├── reviewer_output/
│   │   │   └── human_decision/
│   │   ├── websocket/
│   │   └── tool_events/
│   │
│   ├── prompts/
│   │   │
│   │   ├── coordinator/
│   │   ├── writer/
│   │   ├── researcher/
│   │   ├── compliance/
│   │   ├── reviewer/
│   │   └── publisher/
│   │
│   ├── websocket/
│   │   │
│   │   ├── connection_manager/
│   │   ├── event_streaming/
│   │   └── websocket_handlers/
│   │
│   └── main/
│       └── application_entry/
│
├── tests/
│   │
│   ├── api_tests/
│   ├── service_tests/
│   ├── agent_tests/
│   │   ├── writer_tests/
│   │   ├── reviewer_tests/
│   │   └── publisher_tests/
│   ├── repository_tests/
│   ├── integration_tests/
│   └── websocket_tests/
│
├── deployment/
│   │
│   ├── docker/
│   ├── kubernetes/
│
├── docs/
│
├── scripts/
│
└── README.md
```

---

# 14. API Layer Responsibilities

The API layer should:

- Receive content creation and review requests
- Validate inputs
- Invoke services
- Return responses
- Handle HTTP concerns
- Expose human gate decision endpoints

The API layer must NOT:

- Access databases directly
- Call repositories directly
- Contain business logic

---

# 15. Service Layer Responsibilities

The service layer contains:

- Business workflows
- Orchestration logic
- Agent coordination
- Reviewer loop management
- Human gate decision routing
- State management
- Decision making

This is the core business layer.

---

# 16. Data Layer Responsibilities

The data layer contains:

- Repositories
- ORM models
- Database access
- External API clients
- Connector implementations

The data layer should not contain orchestration logic.

---

# 17. Shared State Design

All agents read and write to a centralized shared state object.

```python
shared_state = {
    "task_id": "...",
    "content_type": "blog | email | social | legal",
    "channel": "external | internal | regulated",
    "draft_id": "...",
    "current_draft": "...",
    "review_iterations": 0,
    "max_review_iterations": 5,
    "criteria_failure_counts": {},
    "reviewer_score": None,
    "reviewer_verdict": None,
    "human_decision": None,
    "human_comments": None,
    "audit_trail": [],
    "publish_metadata": {}
}
```

---

# 18. Observability Design

The system tracks:

- Agent execution events
- Graph transitions
- Reviewer scoring iterations
- Criterion pass and fail events
- Human gate status and response time
- Tool invocations and API latency
- Token usage per agent
- Failure and escalation events

---

# 19. Tool Monitoring Design

The frontend visualizes:

- Tool names and owning agent
- Execution durations
- Success and failure states
- Retry attempts
- Reviewer score per iteration
- Human gate pending status

---

# 20. Frontend Visualization

The frontend dashboard displays:

- Graph execution flow with active node highlighting
- Agent status (running, waiting, completed, failed)
- Reviewer score and criterion breakdown per iteration
- Human gate pending and decision status
- Tool execution events and durations
- Streaming draft output
- Final published content confirmation and channel links

---

# 21. Acceptance Criteria Rubric Design

The LLM Reviewer evaluates content against a configurable rubric.

Default criteria:

| Criterion | Description | Responsible Agent | Threshold |
|---|---|---|---|
| `factual_accuracy` | All claims are verified against sources | researcher | ≥ 90 |
| `brand_tone` | Content matches brand voice and style guide | writer | ≥ 85 |
| `policy_compliance` | No policy, legal, or regulatory violations | compliance | 100 |
| `readability` | Readability score meets channel standards | writer | ≥ 80 |
| `completeness` | All required sections and CTAs are present | writer | ≥ 90 |

---

# 22. Future Enhancements

- Autonomous content briefs from campaign objectives
- Personalized tone adaptation per audience segment
- Multi-language content generation and review
- A/B variant generation before publish
- Voice-based content request submission
- Collaborative human co-editing during review
- Real-time brand safety monitoring post-publish
- Feedback loop from publish performance back to writer agent

---

# 23. Conclusion

AI Content Review & Approval Operations Center demonstrates enterprise-grade AI orchestration using:

- Multi-agent collaboration across writing, research, compliance, and publishing
- LangGraph workflows with dynamic reviewer rejection loops
- Structured acceptance criteria scoring by the LLM Reviewer agent
- Human-in-the-loop gate for final approval before publishing
- Layered architecture with clean separation of concerns
- Real-time streaming via WebSockets
- External integrations with CMS, social, email, compliance, and notification services
- Production-ready backend design with full observability and audit trail

The platform is designed as a scalable, extensible, and auditable AI orchestration system suitable for enterprise content operations, hackathons, and future production expansion.
