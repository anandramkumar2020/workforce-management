# Understanding State Schemas in LangGraph

This document explains how state schemas work in LangGraph workflows, with examples for beginners.

## What is a State Schema?

A **state schema** defines what data your graph can store and pass between nodes during execution.

Think of it like a shared memory that all nodes can read from and write to.

## MessagesState (What V2 Uses)

The simplest approach is to use LangGraph's pre-built `MessagesState`:

```python
from langgraph.graph import StateGraph, MessagesState

# MessagesState already has the schema built-in
builder = StateGraph(MessagesState)
```

### What You Get Automatically

```python
# MessagesState provides:
state = {
    "messages": []  # List of all conversation messages
}
```

All messages accumulate here:
- User messages: `"List all employees"`
- AI responses: `"Here are the employees..."`
- Tool calls: `hrms_get_employees()`
- Tool results: `[{id: 1005, name: "John"}, ...]`

### Example Usage in V2

```python
# graph_builder.py (line 61)
builder = StateGraph(MessagesState)

# When user sends a message:
input = {
    "messages": [
        {"role": "user", "content": "List all employees"}
    ]
}

# Inside nodes, access messages:
def my_node(state):
    messages = state["messages"]  # Get all conversation history
    last_message = messages[-1]   # Get latest message
    # ... process and return new messages
```

## Custom State Schema

For more complex workflows, you can define your own schema:

```python
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, add_messages

# Define custom schema
class MyCustomState(TypedDict):
    messages: Annotated[list, add_messages]  # Required for message handling
    user_name: str                            # Track user identity
    session_id: str                           # Track session
    retry_count: int                          # Track retry attempts
    preferences: dict                         # Store user preferences

# Use custom schema
builder = StateGraph(MyCustomState)
```

### Example Custom State Usage

```python
# Initialize with custom fields
input = {
    "messages": [{"role": "user", "content": "Hello"}],
    "user_name": "Alice",
    "session_id": "sess_123",
    "retry_count": 0,
    "preferences": {"language": "en"}
}

# Inside nodes, access any field:
def my_node(state):
    user = state["user_name"]           # "Alice"
    retries = state["retry_count"]      # 0
    messages = state["messages"]        # Conversation history

    # Update state
    return {
        "messages": [ai_response],      # Add new messages
        "retry_count": retries + 1      # Increment counter
    }
```

## When to Use Each Approach

### Use MessagesState (Simpler)

Best for:
- Simple chatbots and agents
- Workflows that only need conversation tracking
- Quick prototypes and demos

**Example:** Workforce Management Agent V2 (our current system)

### Use Custom Schema (More Control)

Best for:
- Multi-user systems (need to track user identity)
- Complex workflows (need counters, flags, metadata)
- Systems with business logic beyond conversation

**Example:** A customer support system that tracks ticket status, priority, assigned agent, etc.

## Comparison Table

| Feature | MessagesState | Custom Schema |
|---------|--------------|---------------|
| Setup complexity | Simple (1 line) | More code needed |
| Conversation tracking | Built-in | Must include manually |
| Custom fields | Not possible | Full control |
| Best for | Simple agents | Complex workflows |
| Used in V2? | Yes | No |

## Key Takeaways

1. **StateGraph needs a schema** - either pre-built or custom
2. **MessagesState is the simplest** - just tracks conversation
3. **Custom schemas give flexibility** - add any fields you need
4. **All nodes share the state** - it's like a shared database
5. **State accumulates** - messages and data build up over time

## Related Files in V2

- `graph_builder.py:61` - Where `StateGraph(MessagesState)` is used
- `agent.py` - Where `state["messages"]` is accessed
- `graph.py` - Entry point that creates the graph

---

**For the Demo:** We use `MessagesState` because we only need to track the conversation between the user and the agent. No extra tracking needed.
