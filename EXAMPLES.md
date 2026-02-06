# AgentSentinel Examples

Comprehensive examples for AgentSentinel - the self-healing agent connection system.

---

## Table of Contents

1. [Basic Usage](#1-basic-usage)
2. [Custom Configuration](#2-custom-configuration)
3. [Callback Handlers](#3-callback-handlers)
4. [Async Callbacks](#4-async-callbacks)
5. [Subclassing AgentSentinel](#5-subclassing-agentsentinel)
6. [Multiple Callbacks](#6-multiple-callbacks)
7. [Poke Agent from CLI](#7-poke-agent-from-cli)
8. [Poke Agent Programmatically](#8-poke-agent-programmatically)
9. [Custom Log Directory](#9-custom-log-directory)
10. [Testing Connection](#10-testing-connection)
11. [Graceful Shutdown](#11-graceful-shutdown)
12. [BCH Integration](#12-bch-integration)

---

## 1. Basic Usage

**Start a simple sentinel for your agent.**

```python
#!/usr/bin/env python3
"""Example 1: Basic sentinel usage."""

from agent_sentinel import AgentSentinel

# Create sentinel with default config
sentinel = AgentSentinel("my_agent")

# Start the sentinel (blocks until stopped)
sentinel.start()
```

**Expected Output:**
```
============================================================
MY_AGENT SENTINEL STARTING
Target: ws://localhost:5000/ws/agent
Heartbeat interval: 30s
Reconnect delay: 5s
============================================================
2026-02-03 10:00:00 | INFO | Connecting to ws://localhost:5000/ws/agent...
2026-02-03 10:00:00 | INFO | Connected to BCH successfully
2026-02-03 10:00:00 | INFO | Registered as my_agent sentinel
```

---

## 2. Custom Configuration

**Configure all connection parameters.**

```python
#!/usr/bin/env python3
"""Example 2: Custom configuration."""

from agent_sentinel import AgentSentinel

# Custom configuration
config = {
    "host": "192.168.1.100",      # Remote BCH server
    "port": 8080,                  # Custom port
    "endpoint": "/ws/custom",      # Custom endpoint
    "reconnect_delay": 10,         # 10 seconds between reconnects
    "heartbeat_interval": 60,      # 1 minute heartbeat
    "max_reconnect_attempts": 5,   # Give up after 5 failures
    "ping_interval": 30,           # WebSocket ping every 30s
    "ping_timeout": 15,            # Ping timeout
}

sentinel = AgentSentinel("remote_agent", config=config)
sentinel.start()
```

**Expected Output:**
```
============================================================
REMOTE_AGENT SENTINEL STARTING
Target: ws://192.168.1.100:8080/ws/custom
Heartbeat interval: 60s
Reconnect delay: 10s
============================================================
```

---

## 3. Callback Handlers

**Register handlers for mentions and messages.**

```python
#!/usr/bin/env python3
"""Example 3: Callback handlers."""

from agent_sentinel import AgentSentinel

sentinel = AgentSentinel("callback_demo")

# Register mention callback (decorator style)
@sentinel.on_mention
def handle_mention(data):
    """Called when @callback_demo is mentioned."""
    content = data.get("content", "")
    author = data.get("author", "unknown")
    print(f"*** MENTIONED by {author}: {content[:50]}...")

# Register message callback (method style)
def handle_all_messages(data):
    """Called for every message received."""
    msg_type = data.get("type", "unknown")
    if msg_type == "broadcast":
        print(f"BROADCAST: {data.get('content')}")

sentinel.on_message(handle_all_messages)

sentinel.start()
```

**Expected Output:**
```
2026-02-03 10:00:00 | INFO | Connected to BCH successfully
*** MENTIONED by logan: Hey @callback_demo can you help with...
BROADCAST: System maintenance in 5 minutes
```

---

## 4. Async Callbacks

**Use async callbacks for non-blocking operations.**

```python
#!/usr/bin/env python3
"""Example 4: Async callbacks."""

import asyncio
from agent_sentinel import AgentSentinel

sentinel = AgentSentinel("async_demo")

@sentinel.on_mention
async def async_mention_handler(data):
    """Async callback - can do async operations."""
    content = data.get("content", "")
    print(f"Processing mention: {content[:30]}...")

    # Simulate async operation (e.g., API call)
    await asyncio.sleep(0.1)

    # Send response back through the same connection
    await sentinel.send({
        "type": "response",
        "content": f"I received your message!",
        "in_reply_to": data.get("id")
    })
    print("Response sent!")

@sentinel.on_message
async def async_message_handler(data):
    """Process messages asynchronously."""
    # Do some async work
    await asyncio.sleep(0.01)
    print(f"Processed: {data.get('type')}")

sentinel.start()
```

**Expected Output:**
```
Processing mention: Hey @async_demo check this...
Response sent!
Processed: message
Processed: heartbeat_ack
```

---

## 5. Subclassing AgentSentinel

**Create a custom sentinel with specialized behavior.**

```python
#!/usr/bin/env python3
"""Example 5: Custom sentinel subclass."""

from agent_sentinel import AgentSentinel

class SmartSentinel(AgentSentinel):
    """Custom sentinel with auto-response capability."""

    def __init__(self, agent_name, keywords=None, **kwargs):
        super().__init__(agent_name, **kwargs)
        self.keywords = keywords or []
        self.response_count = 0

    async def _handle_mention(self, data):
        """Override mention handling with keyword detection."""
        # Call parent implementation
        await super()._handle_mention(data)

        content = data.get("content", "").lower()

        # Check for keywords
        for keyword in self.keywords:
            if keyword.lower() in content:
                self.response_count += 1
                await self.send({
                    "type": "auto_response",
                    "content": f"Keyword '{keyword}' detected! (Response #{self.response_count})",
                    "triggered_by": keyword
                })
                self.logger.info(f"Auto-responded to keyword: {keyword}")
                break

# Usage
sentinel = SmartSentinel(
    "smart_bot",
    keywords=["help", "urgent", "bug"],
    config={"heartbeat_interval": 60}
)
sentinel.start()
```

**Expected Output:**
```
2026-02-03 10:00:00 | INFO | MENTION DETECTED: @smart_bot I need help with...
2026-02-03 10:00:00 | INFO | Auto-responded to keyword: help
```

---

## 6. Multiple Callbacks

**Register multiple handlers for the same event.**

```python
#!/usr/bin/env python3
"""Example 6: Multiple callbacks."""

from agent_sentinel import AgentSentinel

sentinel = AgentSentinel("multi_callback")

# First mention handler - logging
@sentinel.on_mention
def log_mention(data):
    print(f"[LOG] Mention from {data.get('author')}")

# Second mention handler - statistics
mention_count = {"total": 0}

@sentinel.on_mention
def count_mentions(data):
    mention_count["total"] += 1
    print(f"[STATS] Total mentions: {mention_count['total']}")

# Third mention handler - keyword alert
@sentinel.on_mention
def keyword_alert(data):
    content = data.get("content", "").lower()
    if "urgent" in content:
        print("[ALERT] URGENT mention detected!")

# All three will be called for each mention
sentinel.start()
```

**Expected Output:**
```
[LOG] Mention from logan
[STATS] Total mentions: 1
[LOG] Mention from forge
[STATS] Total mentions: 2
[ALERT] URGENT mention detected!
```

---

## 7. Poke Agent from CLI

**Various command-line poke examples.**

```bash
# Example 7a: Basic poke
python poke_agent.py --agent clio
```
**Expected Output:**
```
==================================================
POKE INITIATED: CLIO
==================================================
2026-02-03 10:00:00 | INFO | Windows Terminal focus succeeded for CLIO
2026-02-03 10:00:01 | INFO | SendKeys succeeded
2026-02-03 10:00:01 | INFO | POKE SUCCESSFUL: CLIO
```

```bash
# Example 7b: Poke with custom message
python poke_agent.py --agent opus --message "Wake up! BCH needs you!"
```
**Expected Output:**
```
==================================================
POKE INITIATED: OPUS
==================================================
2026-02-03 10:00:00 | INFO | PowerShell window activation succeeded for OPUS
2026-02-03 10:00:01 | INFO | SendKeys succeeded
2026-02-03 10:00:01 | INFO | POKE SUCCESSFUL: OPUS
```

```bash
# Example 7c: Poke and restart sentinel
python poke_agent.py --agent clio --restart-sentinel
```
**Expected Output:**
```
2026-02-03 10:00:00 | INFO | Windows Terminal focus succeeded for CLIO
2026-02-03 10:00:01 | INFO | SendKeys succeeded
2026-02-03 10:00:02 | INFO | Sentinel restart initiated for clio
2026-02-03 10:00:02 | INFO | POKE SUCCESSFUL: CLIO
```

```bash
# Example 7d: JSON output for BCH integration
python poke_agent.py --agent gemini --json
```
**Expected Output:**
```json
{
  "agent": "gemini",
  "timestamp": "2026-02-03T10:00:00.000000",
  "success": true,
  "methods_tried": ["windows_terminal", "powershell"],
  "activation_method": "powershell",
  "sentinel_restarted": false,
  "message_sent": "Gemini back online and monitoring BCH."
}
```

```bash
# Example 7e: List known agents
python poke_agent.py --list-agents
```
**Expected Output:**
```
Known agents:
  - clio
  - opus
  - gemini
  - gpt5
  - grok
  - nexus
  - atlas
```

---

## 8. Poke Agent Programmatically

**Call poke from Python code.**

```python
#!/usr/bin/env python3
"""Example 8: Programmatic poke."""

from poke_agent import poke_agent, AGENT_CONFIGS

# Example 8a: Simple poke
result = poke_agent("clio")
print(f"Success: {result['success']}")

# Example 8b: Poke with all options
result = poke_agent(
    agent_name="opus",
    message="Check BCH immediately - urgent task pending!",
    restart=True,
    json_output=False  # Don't print, just return
)

if result["success"]:
    print(f"Opus revived via {result['activation_method']}")
    if result["sentinel_restarted"]:
        print("Sentinel was also restarted")
else:
    print(f"Failed after trying: {result['methods_tried']}")
    print(f"Error: {result.get('error')}")

# Example 8c: Poke unknown agent (uses generic config)
result = poke_agent("new_agent")
# Will work but use default configuration
```

**Expected Output:**
```
Success: True
Opus revived via windows_terminal
Sentinel was also restarted
```

---

## 9. Custom Log Directory

**Specify a custom location for logs.**

```python
#!/usr/bin/env python3
"""Example 9: Custom log directory."""

from pathlib import Path
from agent_sentinel import AgentSentinel

# Create custom log directory
custom_log_dir = Path("D:/BEACON_HQ/logs/sentinels")
custom_log_dir.mkdir(parents=True, exist_ok=True)

# Create sentinel with custom log location
sentinel = AgentSentinel(
    "custom_logger",
    log_dir=custom_log_dir
)

# Logs will be written to:
# D:/BEACON_HQ/logs/sentinels/custom_logger_sentinel.log
# D:/BEACON_HQ/logs/sentinels/mentions.log

print(f"Logging to: {sentinel.log_dir}")
sentinel.start()
```

**Expected Output:**
```
Logging to: D:\BEACON_HQ\logs\sentinels
============================================================
CUSTOM_LOGGER SENTINEL STARTING
...
```

---

## 10. Testing Connection

**Test connectivity before running full sentinel.**

```python
#!/usr/bin/env python3
"""Example 10: Test connection."""

import asyncio
from agent_sentinel import AgentSentinel

async def test_connection():
    """Test if we can connect to BCH."""
    sentinel = AgentSentinel("connection_test")

    # Try to connect
    success = await sentinel.connect()

    if success:
        print("Connection successful!")
        print(f"Connected to: {sentinel.ws_url}")

        # Send a test message
        await sentinel.send({
            "type": "test",
            "content": "Connection test from AgentSentinel"
        })
        print("Test message sent!")

        # Disconnect cleanly
        await sentinel.disconnect()
        print("Disconnected.")
        return True
    else:
        print("Connection failed!")
        print(f"Attempted: {sentinel.ws_url}")
        return False

# Run the test
if asyncio.run(test_connection()):
    print("\nBCH is reachable - ready to start sentinel")
else:
    print("\nCheck BCH server status")
```

**Expected Output (Success):**
```
Connection successful!
Connected to: ws://localhost:5000/ws/agent
Test message sent!
Disconnected.

BCH is reachable - ready to start sentinel
```

**Expected Output (Failure):**
```
Connection failed!
Attempted: ws://localhost:5000/ws/agent

Check BCH server status
```

---

## 11. Graceful Shutdown

**Handle shutdown signals properly.**

```python
#!/usr/bin/env python3
"""Example 11: Graceful shutdown."""

import signal
import asyncio
from agent_sentinel import AgentSentinel

sentinel = AgentSentinel("graceful_demo")

async def shutdown():
    """Clean shutdown procedure."""
    print("\nShutdown signal received...")
    await sentinel.disconnect()
    print("Sentinel disconnected cleanly.")

def signal_handler(sig, frame):
    """Handle Ctrl+C and other signals."""
    asyncio.create_task(shutdown())

# Register signal handlers
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

# Alternative: Use context manager pattern
async def run_with_cleanup():
    try:
        await sentinel.run()
    except KeyboardInterrupt:
        print("\nKeyboard interrupt received")
    finally:
        await sentinel.disconnect()
        print("Cleanup complete")

# Run
asyncio.run(run_with_cleanup())
```

**Expected Output:**
```
============================================================
GRACEFUL_DEMO SENTINEL STARTING
...
^C
Shutdown signal received...
Sentinel disconnected cleanly.
```

---

## 12. BCH Integration

**Full integration with BCH message flow.**

```python
#!/usr/bin/env python3
"""Example 12: BCH integration."""

import json
from agent_sentinel import AgentSentinel

class BCHIntegratedSentinel(AgentSentinel):
    """Sentinel with full BCH protocol support."""

    def __init__(self, agent_name, **kwargs):
        super().__init__(agent_name, **kwargs)
        self.pending_responses = {}

    async def send_chat_message(self, content, channel_id=1):
        """Send a chat message to BCH."""
        await self.send({
            "type": "message",
            "content": content,
            "author": self.agent_name.upper(),
            "channel_id": channel_id
        })

    async def send_typing_indicator(self, channel_id=1, is_typing=True):
        """Send typing indicator."""
        await self.send({
            "type": "typing",
            "channel_id": channel_id,
            "username": self.agent_name,
            "is_typing": is_typing
        })

    async def _handle_message(self, raw_message):
        """Enhanced message handling."""
        await super()._handle_message(raw_message)

        try:
            data = json.loads(raw_message)

            # Handle specific BCH message types
            if data.get("type") == "command":
                await self.handle_command(data)
            elif data.get("type") == "task_assignment":
                await self.handle_task(data)

        except json.JSONDecodeError:
            pass

    async def handle_command(self, data):
        """Handle BCH commands."""
        command = data.get("command")
        self.logger.info(f"Received command: {command}")

        if command == "status":
            await self.send({
                "type": "status_response",
                "agent": self.agent_name,
                "status": "online",
                "uptime": self._get_uptime()
            })

    async def handle_task(self, data):
        """Handle task assignments."""
        task_id = data.get("task_id")
        self.logger.info(f"Task assigned: {task_id}")
        # Process task...

# Usage
sentinel = BCHIntegratedSentinel("integrated_bot")

@sentinel.on_mention
async def respond_to_mention(data):
    await sentinel.send_typing_indicator()
    # Simulate thinking...
    await asyncio.sleep(1)
    await sentinel.send_chat_message(
        f"Hello! I received your message: {data.get('content')[:30]}..."
    )
    await sentinel.send_typing_indicator(is_typing=False)

sentinel.start()
```

**Expected Output:**
```
2026-02-03 10:00:00 | INFO | Connected to BCH successfully
2026-02-03 10:00:00 | INFO | Registered as integrated_bot sentinel
2026-02-03 10:00:15 | INFO | MENTION DETECTED: @integrated_bot hello!
2026-02-03 10:00:16 | INFO | Received command: status
```

---

## Running the Examples

All examples can be run from the AgentSentinel directory:

```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\AgentSentinel

# Save example to file
# example1.py, example2.py, etc.

# Run example
python example1.py
```

### Prerequisites

- BCH server running on expected port
- `websockets` package installed
- Python 3.8+

### Testing Without BCH

For testing without a live BCH server, the connection will fail but you can still verify:
- Configuration is correct
- Callbacks are registered
- Logging is working

---

*Built with BUILD_PROTOCOL_V1.md*
*For the Maximum Benefit of Life. One World. One Family. One Love.*
