# Interlocutor Design Document

## Overview

Interlocutor is a structured chatbot framework that conducts conversations through defined stages, each with a specific goal. This document outlines the architecture and class structure.

## Core Concepts

### Session
The `Session` class orchestrates the overall conversation flow. It:
- Manages a collection of stages
- Maintains conversation context
- Handles stage transitions
- Integrates with LangChain for LLM support
- Tracks conversation history

### Stage
The `Stage` class represents a single step in the conversation. Each stage has:
- A specific goal/purpose
- Input validation logic
- Execution logic (potentially with LLM integration)
- Transition rules to the next stage

## Class Structure

```
Session
├── session_id: str
├── description: str
├── stages: Dict[str, Stage]
├── stage_order: List[str]
├── current_stage_id: Optional[str]
├── context: Dict[str, Any]
├── status: SessionStatus
├── conversation_history: List[Dict]
├── conversation_memory: LangChain Memory
└── llm: LangChain LLM

Stage (Abstract Base Class)
├── stage_id: str
├── description: str
├── max_retries: int
├── next_stage_resolver: Optional[Callable]
├── status: StageStatus
├── result: Optional[Any]
├── retry_count: int
│
├── execute(context) -> Any
├── validate(input, context) -> bool
├── get_prompt(context) -> str
├── get_next_stage_id(context) -> Optional[str]
├── is_complete() -> bool
└── reset() -> None

CollectDataStage extends Stage
├── prompt_template: str
├── validation_fn: Optional[Callable]
└── expected_type: Optional[type]

ConfirmationStage extends Stage
└── prompt_template: str

SelectionStage extends Stage
├── prompt_template: str
├── options: List[str]
└── allow_multiple: bool

ComputationStage extends Stage
└── computation_fn: Callable

PresentationStage extends Stage
├── presentation_template: str
└── require_acknowledgment: bool
```

## Stage Types

### 1. CollectDataStage
**Purpose**: Collect specific information from the user

**Use Cases**:
- Getting user's name, email, phone number
- Collecting form data
- Gathering preferences

**Example**:
```python
CollectDataStage(
    stage_id="email",
    description="Collect email address",
    prompt_template="What is your email?",
    validation_fn=lambda x: "@" in x,
)
```

### 2. ConfirmationStage
**Purpose**: Get yes/no confirmation from user

**Use Cases**:
- Confirming collected information
- Approving actions
- Agreement to terms

**Example**:
```python
ConfirmationStage(
    stage_id="confirm_order",
    description="Confirm order",
    prompt_template="Proceed with order for ${total}?",
)
```

### 3. SelectionStage
**Purpose**: Choose from predefined options

**Use Cases**:
- Selecting product variants
- Choosing subscription tiers
- Picking preferences from a list

**Example**:
```python
SelectionStage(
    stage_id="plan",
    description="Select plan",
    prompt_template="Choose your plan:",
    options=["basic", "pro", "enterprise"],
)
```

### 4. ComputationStage
**Purpose**: Perform calculations without user interaction

**Use Cases**:
- Computing totals/discounts
- Complex reasoning with LLM
- Data transformation

**Example**:
```python
ComputationStage(
    stage_id="calculate_price",
    description="Calculate final price",
    computation_fn=lambda ctx: ctx["base_price"] * (1 - ctx["discount"]),
)
```

### 5. PresentationStage
**Purpose**: Display information to the user

**Use Cases**:
- Showing results/summaries
- Displaying confirmations
- Presenting next steps

**Example**:
```python
PresentationStage(
    stage_id="summary",
    description="Show order summary",
    presentation_template="Order #{order_id} placed successfully!",
)
```

## Conversation Flow

### Sequential Flow
By default, stages execute in the order they were added:

```
Stage 1 → Stage 2 → Stage 3 → Complete
```

### Conditional Branching
Stages can use `next_stage_resolver` for dynamic routing:

```python
ConfirmationStage(
    stage_id="confirm",
    prompt_template="Is this correct?",
    next_stage_resolver=lambda ctx: "success" if ctx.get("confirm") else "retry"
)
```

```
          ┌─────────┐
          │ Confirm │
          └────┬────┘
               │
        ┌──────┴──────┐
        │             │
       yes           no
        │             │
    ┌───▼───┐    ┌───▼───┐
    │Success│    │ Retry │
    └───────┘    └───────┘
```

## Context Management

The `context` dictionary maintains state throughout the conversation:

```python
context = {
    "name": "John Doe",           # From CollectDataStage
    "email": "john@example.com",  # From CollectDataStage
    "tier": "pro",                # From SelectionStage
    "discount": 10,               # From ComputationStage
    "confirm": True,              # From ConfirmationStage
}
```

Each stage can:
- Read from context to personalize prompts
- Write results to context for later stages
- Use context for validation logic

## Integration with LangChain

### Planned Integration Points

1. **Stage-level LLM Chains**: Each stage can have its own LangChain chain for:
   - Natural language understanding of user input
   - Response generation
   - Structured output parsing

2. **Session-level Memory**: The session maintains conversation memory for:
   - Context awareness across stages
   - Coherent conversation flow
   - Reference to earlier interactions

3. **Prompt Templates**: LangChain's prompt templates for:
   - Dynamic prompt generation
   - Few-shot examples
   - System instructions

## Error Handling

### Validation Failures
When validation fails:
1. Increment retry counter
2. Prompt user to try again
3. After max retries, mark stage as FAILED and abort session

### Execution Errors
When execution fails:
1. Capture exception
2. Mark stage as FAILED
3. Set session status to ABORTED
4. Store error in context

## Extension Points

The framework is designed to be extensible:

1. **Custom Stage Types**: Create new stage subclasses for specialized goals
2. **Custom Validators**: Provide validation functions for domain-specific rules
3. **Custom Resolvers**: Implement complex branching logic
4. **LLM Integration**: Add LangChain chains for advanced NLP capabilities

## Example Workflow

```python
# Create session
session = Session(session_id="order_001")

# Define stages
session.add_stage(CollectDataStage(...))  # Collect name
session.add_stage(CollectDataStage(...))  # Collect address
session.add_stage(SelectionStage(...))     # Select product
session.add_stage(ComputationStage(...))   # Calculate price
session.add_stage(ConfirmationStage(...))  # Confirm order
session.add_stage(PresentationStage(...))  # Show confirmation

# Run conversation
prompt = session.start()
while not session.is_complete():
    user_input = get_user_input(prompt)
    response = session.process_input(user_input)
    if response["success"]:
        prompt = response["message"]
    else:
        print(f"Error: {response['message']}")
```

## Future Enhancements

1. **Persistence**: Save/load session state
2. **Analytics**: Track stage completion rates, retry patterns
3. **A/B Testing**: Compare different conversation flows
4. **Multi-language**: Support for internationalization
5. **Voice Integration**: Support for speech-to-text/text-to-speech
6. **Parallel Stages**: Execute multiple stages concurrently
