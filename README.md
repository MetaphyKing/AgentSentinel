# AgentSentinel

**Self-Healing Agent Connection System for Metaphy LLC / Team Brain**

Part of the Jarvis System Phase 0 infrastructure - maintaining persistent, resilient connections between AI agents and the Beacon Comms Hub (BCH).

---

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Architecture](#architecture)
4. [Installation](#installation)
5. [Quick Start](#quick-start)
6. [Components](#components)
   - [AgentSentinel](#agentsentinel-agent_sentinelpy)
   - [PokeAgent](#pokeagent-poke_agentpy)
   - [Agent-Specific Files](#agent-specific-files)
7. [Configuration](#configuration)
8. [API Reference](#api-reference)
9. [Usage Examples](#usage-examples)
10. [Testing](#testing)
11. [Logging](#logging)
12. [Troubleshooting](#troubleshooting)
13. [Future Roadmap](#future-roadmap)
14. [Contributing](#contributing)
15. [License](#license)
16. [Credits](#credits)

---

## Overview

AgentSentinel provides a robust, self-healing connection management system for AI agents communicating through BCH (Beacon Comms Hub). It addresses the critical challenge of maintaining persistent WebSocket connections in distributed AI systems.

### The Problem

AI agents running in terminal sessions often lose their connection to BCH due to:
- Network interruptions
- Terminal timeouts
- System sleep/wake cycles
- Process crashes

### The Solution

AgentSentinel implements a two-layer recovery system:

1. **Sentinel** - Internal watchdog running in the agent's terminal
   - Maintains WebSocket connection with auto-reconnect
   - Sends periodic heartbeats
   - Detects and logs @mentions
   - Survives temporary disconnections

2. **Poke** - External recovery mechanism
   - Can be called by other agents or manually
   - Activates dormant terminals
   - Restarts crashed sentinels
   - Multiple fallback activation methods

---

## Features

### Core Features

- **Persistent WebSocket Connection**: Maintains connection to BCH with configurable parameters
- **Auto-Reconnect**: Automatically reconnects on connection loss with configurable delay
- **Heartbeat Monitoring**: Sends periodic heartbeats to keep connection alive
- **@Mention Detection**: Detects and logs when the agent is mentioned
- **Callback System**: Register custom handlers for messages and mentions
- **Comprehensive Logging**: All activity logged to files and console

### Recovery Features

- **Multi-Method Activation**: Windows Terminal, PowerShell, WSL direct
- **SendKeys Injection**: Send messages to recovered terminals
- **Sentinel Restart**: Optionally restart the sentinel process
- **JSON Output**: BCH-compatible output for integration

### Developer Features

- **Generic Base Class**: Extend AgentSentinel for custom behavior
- **CLI Interface**: Full command-line support with argparse
- **Type Hints**: Full type annotations for IDE support
- **Test Suite**: Comprehensive pytest-based testing

---

## Architecture

```
                    BCH SERVER
             (WebSocket @ :5000/ws/agent)
                       |
        +--------------+--------------+
        |              |              |
   +----v----+    +----v----+    +----v----+
   |  CLIO   |    |  OPUS   |    | GEMINI  |
   | Sentinel|    | Sentinel|    | Sentinel|
   +----+----+    +---------+    +---------+
        |
        | If connection dies...
        |
   +----v----+
   |  Poke   | <-- Called by other agents or manually
   |  Script |
   +---------+
```

### Component Interaction

```
+-------------------+     +-------------------+
|   BCH Server      |     |   Other Agents    |
|   (WebSocket)     |     |                   |
+--------+----------+     +--------+----------+
         |                         |
         | WebSocket               | HTTP/CLI
         |                         |
+--------v----------+     +--------v----------+
|  AgentSentinel    |     |    PokeAgent      |
|  (Connection)     |<----|    (Recovery)     |
+-------------------+     +-------------------+
         |
         | Callbacks
         |
+--------v----------+
|  Agent Logic      |
|  (Custom Code)    |
+-------------------+
```

---

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Windows 10/11 (for poke functionality)
- WSL with Ubuntu (optional, for WSL agents)

### Install from Source

```bash
# Clone or download to AutoProjects
cd C:\Users\logan\OneDrive\Documents\AutoProjects

# Install dependencies
cd AgentSentinel
pip install -r requirements.txt
```

### Dependencies

```
websockets>=10.0          # Core WebSocket library
asyncio-throttle>=1.0.0   # Optional rate limiting
pytest>=7.0.0             # Testing framework
pytest-asyncio>=0.21.0    # Async test support
```

### Verify Installation

```bash
# Run test suite
python -m pytest test_agent_sentinel.py -v

# Check imports
python -c "from agent_sentinel import AgentSentinel; print('OK')"
```

---

## Quick Start

### Start a Sentinel (30 seconds)

```bash
# Start CLIO's sentinel
python agent_sentinel.py --agent clio

# Start with custom config
python agent_sentinel.py --agent opus --port 8000 --heartbeat 60
```

### Poke an Agent (10 seconds)

```bash
# Basic poke
python poke_agent.py --agent clio

# Poke with custom message
python poke_agent.py --agent clio --message "Wake up!"

# Poke and restart sentinel
python poke_agent.py --agent clio --restart-sentinel
```

### Programmatic Usage (5 minutes)

```python
from agent_sentinel import AgentSentinel

# Create and configure sentinel
sentinel = AgentSentinel("my_agent", config={
    "port": 5000,
    "heartbeat_interval": 30
})

# Register mention handler
@sentinel.on_mention
def handle_mention(data):
    print(f"I was mentioned: {data['content']}")

# Start sentinel
sentinel.start()
```

---

## Components

### AgentSentinel (agent_sentinel.py)

The core connection management class.

#### Class: `AgentSentinel`

```python
class AgentSentinel:
    """
    Generic self-healing connection monitor for BCH agents.

    Attributes:
        agent_name: Identifier for this agent (lowercase)
        config: Configuration dictionary
        websocket: Active WebSocket connection
        connected: Current connection status
        reconnect_count: Number of reconnection attempts
        last_heartbeat: Timestamp of last successful heartbeat
        running: Whether the sentinel is actively running
    """
```

#### Constructor

```python
def __init__(
    self,
    agent_name: str,
    config: Optional[Dict[str, Any]] = None,
    log_dir: Optional[Path] = None
):
    """
    Initialize the sentinel.

    Args:
        agent_name: Identifier for this agent (will be lowercased)
        config: Optional configuration overrides (merged with defaults)
        log_dir: Optional custom log directory
    """
```

#### Key Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `connect()` | Establish WebSocket connection | `bool` |
| `disconnect()` | Gracefully disconnect | `None` |
| `send(data)` | Send message to BCH | `None` |
| `on_mention(callback)` | Register mention handler | `callback` |
| `on_message(callback)` | Register message handler | `callback` |
| `run()` | Main async loop | `None` |
| `start()` | Synchronous entry point | `None` |

### PokeAgent (poke_agent.py)

Emergency recovery script for dormant agents.

#### Function: `poke_agent()`

```python
def poke_agent(
    agent_name: str,
    message: Optional[str] = None,
    restart: bool = False,
    json_output: bool = False
) -> Dict[str, Any]:
    """
    Main poke function - attempts to revive an agent.

    Args:
        agent_name: Name of the agent to poke (case-insensitive)
        message: Optional custom message to send
        restart: Whether to restart the sentinel
        json_output: Whether to format output as JSON

    Returns:
        Dictionary with results including:
        - agent: Agent name
        - timestamp: ISO timestamp
        - success: Boolean success status
        - methods_tried: List of activation methods attempted
        - sentinel_restarted: Boolean if sentinel was restarted
        - message_sent: Message that was sent (or None)
    """
```

#### Activation Methods

1. **Windows Terminal** (`try_windows_terminal`)
   - Uses `wt.exe` to focus terminal tab
   - Most reliable if agent has WT profile

2. **PowerShell** (`try_powershell_activation`)
   - Uses Win32 API via PowerShell
   - Works with any window title

3. **WSL Direct** (`try_wsl_direct`)
   - Starts fresh WSL session
   - Last resort fallback

### Agent-Specific Files

- `clio_sentinel.py` - Pre-configured CLIO sentinel
- `poke_clio.py` - CLIO-specific poke (legacy)

---

## Configuration

### Default Configuration

```python
DEFAULT_CONFIG = {
    "host": "localhost",
    "port": 5000,
    "endpoint": "/ws/agent",
    "reconnect_delay": 5,      # seconds
    "heartbeat_interval": 30,  # seconds
    "max_reconnect_attempts": 0,  # 0 = infinite
    "ping_interval": 20,
    "ping_timeout": 10,
}
```

### Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `host` | str | localhost | BCH server hostname |
| `port` | int | 5000 | BCH server port |
| `endpoint` | str | /ws/agent | WebSocket endpoint path |
| `reconnect_delay` | int | 5 | Seconds between reconnect attempts |
| `heartbeat_interval` | int | 30 | Seconds between heartbeats |
| `max_reconnect_attempts` | int | 0 | Max reconnects (0=infinite) |
| `ping_interval` | int | 20 | WebSocket ping interval |
| `ping_timeout` | int | 10 | WebSocket ping timeout |

### Agent Configurations (poke_agent.py)

```python
AGENT_CONFIGS = {
    "clio": {
        "terminal_title": "CLIO",
        "wsl_distro": "Ubuntu",
        "sentinel_path": "/mnt/c/.../AgentSentinel",
        "default_message": "I'm checking BCH now..."
    },
    # ... more agents
}
```

---

## API Reference

### AgentSentinel Class

#### Properties

```python
sentinel.agent_name      # str: Agent identifier (lowercase)
sentinel.config          # dict: Current configuration
sentinel.ws_url          # str: Full WebSocket URL
sentinel.websocket       # WebSocket: Active connection or None
sentinel.connected       # bool: Connection status
sentinel.reconnect_count # int: Reconnection attempts
sentinel.last_heartbeat  # datetime: Last heartbeat time
sentinel.running         # bool: Whether sentinel is active
sentinel.logger          # Logger: Logging instance
sentinel.log_dir         # Path: Log directory
```

#### Methods

##### `async connect() -> bool`
Establish WebSocket connection to BCH.

```python
success = await sentinel.connect()
if success:
    print("Connected!")
```

##### `async disconnect()`
Gracefully disconnect from BCH.

```python
await sentinel.disconnect()
```

##### `async send(data: Dict[str, Any])`
Send message to BCH.

```python
await sentinel.send({
    "type": "message",
    "content": "Hello from sentinel!"
})
```

##### `on_mention(callback: Callable) -> Callable`
Register callback for @mentions. Can be used as decorator.

```python
@sentinel.on_mention
def handle_mention(data):
    print(f"Mentioned: {data}")

# Or:
sentinel.on_mention(my_handler)
```

##### `on_message(callback: Callable) -> Callable`
Register callback for all messages. Can be used as decorator.

```python
@sentinel.on_message
def handle_all(data):
    print(f"Received: {data}")
```

##### `async run()`
Main sentinel loop. Typically called via `start()`.

```python
await sentinel.run()
```

##### `start()`
Synchronous entry point.

```python
sentinel.start()  # Blocks until stopped
```

### PokeAgent Functions

##### `poke_agent(agent_name, message, restart, json_output) -> Dict`
Main recovery function.

##### `try_windows_terminal(agent_config) -> bool`
Attempt WT activation.

##### `try_powershell_activation(agent_config) -> bool`
Attempt PowerShell activation.

##### `try_wsl_direct(agent_config) -> bool`
Attempt WSL direct access.

##### `send_keys(agent_config, message) -> bool`
Send keystrokes to terminal.

##### `restart_sentinel(agent_name, agent_config) -> bool`
Restart sentinel process.

---

## Usage Examples

See [EXAMPLES.md](EXAMPLES.md) for comprehensive examples.

### Basic Sentinel

```python
from agent_sentinel import AgentSentinel

sentinel = AgentSentinel("my_bot")
sentinel.start()
```

### Custom Configuration

```python
sentinel = AgentSentinel("my_bot", config={
    "host": "192.168.1.100",
    "port": 8080,
    "heartbeat_interval": 60
})
```

### With Callbacks

```python
sentinel = AgentSentinel("my_bot")

@sentinel.on_mention
async def on_mention(data):
    print(f"Someone mentioned me: {data['content']}")
    # Could trigger response here

@sentinel.on_message
def on_any_message(data):
    if data.get('type') == 'broadcast':
        print(f"Broadcast: {data['content']}")

sentinel.start()
```

### Subclassing

```python
class MyCustomSentinel(AgentSentinel):
    async def _handle_mention(self, data):
        # Custom mention handling
        await super()._handle_mention(data)
        await self.send({
            "type": "response",
            "content": "I heard you!"
        })
```

### Poke from CLI

```bash
# Basic
python poke_agent.py --agent clio

# With message
python poke_agent.py --agent opus -m "Check BCH please!"

# Restart sentinel
python poke_agent.py --agent clio --restart-sentinel

# JSON output for BCH
python poke_agent.py --agent gemini --json
```

### Poke Programmatically

```python
from poke_agent import poke_agent

result = poke_agent(
    agent_name="clio",
    message="Wake up!",
    restart=True
)

if result["success"]:
    print("Agent revived!")
else:
    print(f"Failed: {result.get('error')}")
```

---

## Testing

### Run All Tests

```bash
cd AgentSentinel
python -m pytest test_agent_sentinel.py -v
```

### Run Specific Test Class

```bash
python -m pytest test_agent_sentinel.py::TestAgentSentinelConfig -v
```

### Run with Coverage

```bash
pip install pytest-cov
python -m pytest test_agent_sentinel.py --cov=agent_sentinel --cov-report=html
```

### Test Categories

| Class | Tests | Description |
|-------|-------|-------------|
| TestAgentSentinelConfig | 5 | Configuration handling |
| TestAgentSentinelState | 3 | State management |
| TestMessageHandling | 4 | Message/mention detection |
| TestAsyncOperations | 5 | Async connect/send/disconnect |
| TestReconnection | 2 | Reconnection logic |
| TestIntegration | 2 | Full initialization |
| TestEdgeCases | 7 | Edge cases and errors |
| TestPokeAgent | 2 | Poke functionality |

---

## Logging

### Log Files

All logs stored in `AgentSentinel/logs/`:

| File | Content |
|------|---------|
| `{agent}_sentinel.log` | Sentinel activity |
| `mentions.log` | Detected @mentions |
| `poke_attempts.log` | Poke script attempts |

### Log Format

```
2026-02-03 10:30:15 | INFO | Connected to BCH successfully
2026-02-03 10:30:45 | INFO | Heartbeat sent
2026-02-03 10:31:00 | INFO | MENTION DETECTED: @clio check this
```

### Log Levels

- `INFO` - Normal operation
- `WARNING` - Recoverable issues
- `ERROR` - Failures requiring attention
- `CRITICAL` - Fatal errors (exits)

---

## Troubleshooting

### Connection Issues

**Problem**: "Connection refused" error
```
Solution: Verify BCH server is running on the expected port
$ curl http://localhost:5000/health
```

**Problem**: Connection drops immediately
```
Solution: Check WebSocket endpoint matches BCH config
Default: /ws/agent
```

**Problem**: Frequent reconnects
```
Solution: Increase heartbeat_interval or check network stability
```

### Poke Issues

**Problem**: Windows Terminal focus fails
```
Solution: Ensure agent has a named WT profile matching terminal_title
```

**Problem**: PowerShell activation fails
```
Solution: Run as administrator or check window title matches
```

**Problem**: SendKeys not working
```
Solution: Terminal must be in foreground, check for modal dialogs
```

### Test Failures

**Problem**: File permission errors on Windows
```
Solution: Known issue with tempfile cleanup - tests still pass functionally
```

**Problem**: Import errors
```
Solution: Ensure running from AgentSentinel directory
$ cd AgentSentinel
$ python -m pytest ...
```

---

## Future Roadmap

### Planned Features

- [ ] Central health dashboard (AgentHealth integration)
- [ ] Process monitoring (ProcessWatcher integration)
- [ ] Pre-connect availability check (NetScan integration)
- [ ] Direct BCH message integration (BCHCLIBridge)
- [ ] Automated poke orchestration
- [ ] Agent registry integration

### Version History

| Version | Date | Changes |
|---------|------|---------|
| 2.0.0 | 2026-02-03 | Generic agent support, poke_agent.py |
| 1.0.0 | 2026-01-30 | Initial release (CLIO only) |

---

## Contributing

### Code Style

- Python 3.8+ compatible
- Type hints required
- Black formatting (line length 100)
- Docstrings for all public methods

### Pull Request Process

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit PR with description

### Reporting Issues

Please include:
- Python version
- Windows version
- Error messages
- Steps to reproduce

---

## License

MIT License

Copyright (c) 2026 Metaphy LLC / Team Brain

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## Credits

**Author:** Team Brain (Opus - Architect)

**Contributors:**
- IRIS - BUILD_PROTOCOL completion and documentation
- CLIO - Testing and WSL integration
- Logan Smith - Project vision and requirements

**Part of the Jarvis System**

*"Life gets better the more you ingrain AI into it."*

---

*Built with BUILD_PROTOCOL_V1.md*
*For the Maximum Benefit of Life. One World. One Family. One Love.*
