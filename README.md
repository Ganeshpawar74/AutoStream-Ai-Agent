# AutoStream AI Agent

A production-ready conversational AI agent for SaaS sales and customer support. Combines intent detection, retrieval-augmented generation (RAG), and state management to provide intelligent, context-aware responses.

## Overview

AutoStream AI Agent is a modular, enterprise-grade conversational system designed to:

- **Detect user intent** (greeting, product inquiry, purchase intent)
- **Retrieve relevant context** from a knowledge base using keyword matching
- **Generate grounded answers** using LLM with strict fact validation
- **Capture leads incrementally** through natural conversation flow
- **Execute tools safely** with pre-execution state validation
- **Persist state** across conversation turns for continuity

### Key Features

✅ **Intent-Driven Routing** - Different handlers per intent type  
✅ **RAG (Retrieval-Augmented Generation)** - Fact-grounded answers from knowledge base  
✅ **Lead Capture Pipeline** - Incremental data collection with validation  
✅ **Tool Guards** - Safety checks before tool execution  
✅ **State Management** - Persistent state across turns with full audit trail  
✅ **Modular Architecture** - Easy to extend and maintain  
✅ **Production Logging** - Comprehensive debug and audit logging  

---

## Quick Start

### Prerequisites

- Python 3.9+
- pip (Python package manager)

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd AutoStream-AI-Agent

# Install dependencies
pip install -r requirements.txt
```

### Running Locally

```bash
# Start the CLI chat loop
python main.py
```

**Example interaction:**

```
You: Hi there!
Agent: Hello! Welcome to AutoStream AI Agent...

You: What's the Pro plan?
Agent: Based on our knowledge base...

You: I want to sign up!
Agent: Great! What's your full name?

You: Sarah Johnson
Agent: Thanks Sarah! What's your email?

You: sarah@example.com
Agent: Perfect! Which plan - Basic or Pro?

You: Pro Plan
Agent: ✓ LEAD CAPTURED SUCCESSFULLY
```

### Special Commands

- `status` - Show conversation state and lead information
- `quit` / `exit` - End the conversation

---

## Architecture

### System Design

The agent follows a **modular pipeline architecture**:

```
User Input → Intent Detection → RAG Retrieval → Response Generation → State Update → Tool Execution
```

**Core Modules:**

- **`intent/`** - Classifies user intent (GREETING, PRODUCT_INQUIRY, HIGH_INTENT_LEAD)
- **`rag/`** - Retrieves context from knowledge base using keyword matching
- **`agent/`** - Orchestrates conversation flow and state management
- **`tools/`** - Executable actions (lead capture, email sending)
- **`config/`** - Configuration and logging setup

**State Management:**
- `ConversationState` - Immutable schema tracking history, intent, lead details
- `StateManager` - Handles state transitions and incremental updates
- Rolling window of last 5-6 turns to minimize token usage

**Safety Guardrails:**
- `ToolGuard` validates state before tool execution
- Intent verification to prevent wrong-turn actions
- Lead field validation to ensure data quality

**Knowledge Base:**
- `knowledge_base.json` - Pricing, policies, product details
- `RAGRetriever` - Keyword-based context matching (ready for embeddings upgrade)

---

## Why Agentic Design?

Traditional chatbots follow a simple **input → output** pattern. Agentic design adds decision-making:

### Benefits

1. **Intelligent Routing** - Different conversation strategies per intent type
2. **Contextual Awareness** - Maintains conversation history and user state
3. **Tool Integration** - Safely calls functions when conditions are met
4. **Lead Qualification** - Validates readiness before capture (prevents premature execution)
5. **Graceful Fallbacks** - Handles edge cases and errors intelligently
6. **Scalability** - Easy to add new intents, tools, and handlers
7. **Auditability** - Every decision logged for debugging and compliance

### Design Principles Applied

- **State-First Architecture** - State drives all decisions
- **Guard Patterns** - Validate preconditions before actions
- **Incremental Processing** - Collect information one turn at a time
- **LLM Grounding** - All answers backed by knowledge base (no hallucination)

---

## WhatsApp Integration (Webhooks)

AutoStream AI Agent can be deployed on WhatsApp using webhook integration:

### Architecture

```
WhatsApp User Message 
    ↓ (HTTP Webhook)
API Gateway (FastAPI/Flask)
    ↓ (Parse + Validate)
Agent Core (Process Message)
    ↓ (Generate Response)
WhatsApp API 
    ↓ (Send Message)
WhatsApp User Receives Response
```

### Implementation Steps

1. **Set up WhatsApp Business Account** with Meta Business Platform
2. **Configure Webhook URL** pointing to your API server
3. **Validate incoming messages** using Meta-provided security tokens
4. **Parse webhook payload** to extract user message and sender ID
5. **Initialize StateManager** (scoped to WhatsApp user ID) to maintain per-user state
6. **Call AgentCore.process_user_input()** with message and state
7. **Send response** back via WhatsApp Business API

### Webhook Payload Example

```json
{
  "object": "whatsapp_business_account",
  "entry": [{
    "changes": [{
      "value": {
        "messages": [{
          "from": "1234567890",
          "text": {"body": "Hi there!"}
        }],
        "contacts": [{
          "wa_id": "1234567890",
          "profile": {"name": "Sarah"}
        }]
      }
    }]
  }]
}
```

### State Persistence for WhatsApp

Store state in Redis or database, keyed by WhatsApp user ID:

```python
state_key = f"whatsapp:{wa_id}"
state_manager = load_state_from_redis(state_key)
response, state_manager = agent.process_user_input(message, state_manager)
save_state_to_redis(state_key, state_manager)
send_whatsapp_message(wa_id, response)
```

### Benefits of Webhook Approach

✅ **Real-time** - Immediate message processing  
✅ **Stateful** - User state persists across sessions  
✅ **Scalable** - Handle multiple concurrent users  
✅ **Asynchronous** - Webhook can queue for processing  
✅ **Integrated** - Seamless with Meta ecosystem  

---

## Project Structure

```
AutoStream-AI-Agent/
├── main.py                    # CLI entry point
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
│
├── agent/                     # Conversation orchestration
│   ├── agent_core.py         # Main decision logic
│   ├── agent.py              # Agent class
│   ├── state_manager.py      # State handling
│   ├── conversation_state.py # State schema
│   └── state.py              # Legacy state class
│
├── intent/                    # Intent detection
│   ├── detector.py           # Intent detector
│   ├── intent_classifier.py  # LLM classifier
│   └── intents.py            # Intent enum
│
├── rag/                       # Retrieval-Augmented Generation
│   ├── retriever.py          # Context retrieval
│   ├── rag_answer.py         # Answer generation
│   ├── rag_loader.py         # Knowledge base loader
│   └── indexer.py            # Index management
│
├── tools/                     # Executable tools
│   ├── tools.py              # Lead capture, email
│   ├── tool_guard.py         # Pre-execution validation
│   └── base_tool.py          # Abstract base class
│
├── utils/                     # Utilities
│   ├── logger.py             # Logging setup
│   └── __init__.py
│
├── data/                      # Knowledge base
│   └── knowledge_base.json   # Pricing, policies
│
├── tests/                     # Test suite
│   └── test_main.py          # Basic tests
│
└── logs/                      # Log files
```

---

## Configuration

Edit `config.py` to customize:

```python
LOG_LEVEL = "INFO"              # Logging verbosity
AGENT_NAME = "AutoStream"       # Agent name
RAG_ENABLED = True              # Enable RAG
INTENT_CONFIDENCE_THRESHOLD = 0.7  # Intent confidence
```

---

## Extending the Agent

### Add a New Intent

1. Update `intent/intents.py` with new intent enum
2. Add handler method in `agent/agent_core.py`
3. Update routing in `_route_and_respond()`

### Add a New Tool

1. Create tool in `tools/tools.py`
2. Create guard function in `tools/tool_guard.py`
3. Register in `validate_tool_execution()`

### Update Knowledge Base

Edit `data/knowledge_base.json` with new pricing, policies, or product details.

---

## Logging & Debugging

View logs to understand agent decisions:

```bash
# Logs written to logs/ directory
# Enable debug logging in config.py
LOG_LEVEL = "DEBUG"
```

Check state at any time with:

```
You: status
```

---

## Production Deployment

For production, consider:

1. **Database** - PostgreSQL/MongoDB for state persistence
2. **Redis** - Caching and session storage
3. **LLM API** - OpenAI/Anthropic/Anthropic Claude integration
4. **API Gateway** - FastAPI/Flask for HTTP endpoints
5. **Monitoring** - Datadog/New Relic for observability
6. **Error Handling** - Sentry for error tracking

---

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or feature requests, please contact: support@autostream.io

---

**Built with ❤️ using Python, RAG, and agentic design principles**
