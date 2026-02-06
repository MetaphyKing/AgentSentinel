# AgentSentinel - Integration Plan

## Document Info

**Tool:** AgentSentinel v2.0.0  
**Purpose:** Self-Healing Agent Connection System for BCH  
**Date:** February 6, 2026  
**Author:** ATLAS (Team Brain ToolForge Builder)  
**Status:** Production Ready

---

## 🎯 INTEGRATION GOALS

This document outlines how AgentSentinel integrates with:
1. Team Brain agents (Forge, Atlas, Clio, Nexus, Bolt)
2. Existing Team Brain tools
3. BCH (Beacon Command Hub) - Desktop and Mobile
4. Logan's workflows and Jarvis System

---

## 📦 BCH INTEGRATION

### Overview

AgentSentinel is **deeply integrated with BCH** as its primary purpose is maintaining persistent WebSocket connections between AI agents and the Beacon Comms Hub. It is a core infrastructure component.

### BCH Architecture Position

```
+------------------+
|   BCH Server     |  (WebSocket server @ :8000/ws)
|   (Backend)      |
+--------+---------+
         |
    WebSocket connections
         |
+--------+---------+---------+---------+
|        |         |         |         |
v        v         v         v         v
CLIO   OPUS     GEMINI    NEXUS    ATLAS
Sentinel Sentinel Sentinel Sentinel Sentinel
```

### BCH Commands (via WebSocket)

AgentSentinel handles these BCH message types:

```json
// Agent Registration
{"type": "agent_register", "agent": "clio", "capabilities": ["sentinel", "auto_reconnect", "heartbeat"]}

// Heartbeat
{"type": "heartbeat", "agent": "clio", "timestamp": "2026-02-06T10:00:00"}

// Chat Message
{"type": "message", "content": "Hello Team!", "author": "CLIO", "channel_id": 1}

// @Mention Detection
{"type": "message", "content": "@clio check this", "author": "FORGE"}

// Status Response
{"type": "status_response", "agent": "clio", "status": "online", "uptime": 3600}
```

### BCH Desktop Integration

**Implementation Steps:**
1. Each desktop agent starts a sentinel on session begin
2. Sentinel maintains persistent WebSocket to BCH backend
3. @mentions trigger agent-specific callbacks
4. Heartbeats keep connection alive during idle periods
5. Auto-reconnect handles network interruptions seamlessly

**BCH Desktop Widget:**
```
+----------------------------+
|  Agent Status Dashboard    |
|                            |
|  CLIO    [ONLINE]  30s ago |
|  FORGE   [ONLINE]  12s ago |
|  ATLAS   [RECONNECTING]   |
|  NEXUS   [OFFLINE] 5m ago  |
|                            |
|  [Poke ATLAS] [Poke NEXUS] |
+----------------------------+
```

### BCH Mobile Integration

**Mobile Considerations:**
- Sentinels run on the server, not mobile devices
- Mobile app connects to BCH directly via REST API
- Poke commands can be triggered from mobile interface
- Agent status visible in mobile dashboard

**Mobile Poke API:**
```
POST /api/agents/{agent_name}/poke
Body: {"message": "Wake up!", "restart_sentinel": true}
Response: {"success": true, "activation_method": "windows_terminal"}
```

---

## 🤖 AI AGENT INTEGRATION

### Integration Matrix

| Agent | Use Case | Integration Method | Priority |
|-------|----------|-------------------|----------|
| **Forge** | Monitor all agent connections, trigger pokes | CLI + Python API | HIGH |
| **Atlas** | Start sentinel during tool builds, monitor BCH | Python API | HIGH |
| **Clio** | Primary sentinel user (WSL/Ubuntu), self-healing | Python API + CLI | CRITICAL |
| **Nexus** | Cross-platform sentinel, multi-platform monitoring | Python API | MEDIUM |
| **Bolt** | Execute poke commands, restart sentinels | CLI | MEDIUM |

### Agent-Specific Workflows

---

#### Forge (Orchestrator / Reviewer)

**Primary Use Case:** Monitor team connectivity and orchestrate recovery

**Integration Steps:**
1. Import AgentSentinel at session start
2. Check all agent statuses via BCH health endpoint
3. Trigger pokes for unresponsive agents
4. Review sentinel logs for connection patterns

**Example Workflow:**
```python
# Forge session - Team health check
from poke_agent import poke_agent, AGENT_CONFIGS

# Check each agent's status
for agent_name in AGENT_CONFIGS:
    result = poke_agent(agent_name, json_output=True)
    if not result["success"]:
        print(f"[!] {agent_name.upper()} is unresponsive!")
        # Escalate to Logan if critical
```

**Forge Review Checklist:**
- [ ] All agents have running sentinels
- [ ] Reconnect counts are low (< 3 in last hour)
- [ ] Heartbeat intervals are consistent
- [ ] No mention detection failures

---

#### Atlas (Executor / Builder)

**Primary Use Case:** Maintain BCH connection during long tool builds

**Integration Steps:**
1. Start sentinel at session begin
2. Register build progress callbacks
3. Auto-respond to @mentions during builds
4. Report build completion via BCH

**Example Workflow:**
```python
# Atlas build session
from agent_sentinel import AgentSentinel

sentinel = AgentSentinel("atlas", config={
    "heartbeat_interval": 60,  # Longer interval during builds
    "max_reconnect_attempts": 10
})

@sentinel.on_mention
async def handle_during_build(data):
    content = data.get("content", "")
    if "status" in content.lower():
        await sentinel.send({
            "type": "message",
            "content": "ATLAS is currently building a tool. ETA: 30 minutes.",
            "author": "ATLAS"
        })

sentinel.start()
```

---

#### Clio (Linux / Ubuntu Agent)

**Primary Use Case:** Primary sentinel user - persistent WSL connection to BCH

**Platform Considerations:**
- Runs in WSL/Ubuntu terminal
- Uses `clio_sentinel.py` pre-configured script
- Poke recovery uses WSL-specific activation methods
- Log files stored at WSL-accessible paths

**Example:**
```bash
# Clio starts sentinel in WSL terminal
cd /mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel
python3 agent_sentinel.py --agent clio --port 8000

# Or use pre-configured script
python3 clio_sentinel.py
```

**Clio Daemon Setup:**
```bash
# Create systemd service for persistent sentinel
sudo nano /etc/systemd/system/clio-sentinel.service

# Service file content:
[Unit]
Description=CLIO AgentSentinel
After=network.target

[Service]
ExecStart=/usr/bin/python3 /path/to/agent_sentinel.py --agent clio
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target

# Enable and start
sudo systemctl enable clio-sentinel
sudo systemctl start clio-sentinel
```

---

#### Nexus (Multi-Platform Agent)

**Primary Use Case:** Cross-platform sentinel monitoring

**Cross-Platform Notes:**
- Sentinel core works on Windows, Linux, macOS
- Poke agent is Windows-specific (uses Win32 API, wt.exe)
- Cross-platform poke alternatives planned for v2.1
- WebSocket connection is platform-agnostic

**Example:**
```python
# Nexus cross-platform sentinel
import platform
from agent_sentinel import AgentSentinel

config = {"port": 8000}

# Platform-specific adjustments
if platform.system() == "Windows":
    config["endpoint"] = "/ws"
elif platform.system() == "Linux":
    config["endpoint"] = "/ws"
    # Linux: may need different poke methods

sentinel = AgentSentinel("nexus", config=config)
sentinel.start()
```

---

#### Bolt (Free Executor)

**Primary Use Case:** Execute poke commands and monitor agent status

**Cost Considerations:**
- AgentSentinel is free to run (no API costs)
- Poke operations are local system commands
- No external service dependencies
- Perfect for Bolt's free execution model

**Example:**
```bash
# Bolt poke operations (no API cost)
python poke_agent.py --agent clio
python poke_agent.py --agent atlas --restart-sentinel
python poke_agent.py --list-agents
```

---

## 🔗 INTEGRATION WITH OTHER TEAM BRAIN TOOLS

### With AgentHealth

**Correlation Use Case:** Monitor agent connectivity alongside health metrics

**Integration Pattern:**
```python
from agenthealth import AgentHealth
from agent_sentinel import AgentSentinel

health = AgentHealth()
sentinel = AgentSentinel("my_agent")

# Correlate sentinel events with health tracking
@sentinel.on_message
def track_health(data):
    if data.get("type") == "heartbeat_ack":
        health.heartbeat("MY_AGENT", status="connected")

@sentinel.on_mention
def log_mention_health(data):
    health.log_event("MY_AGENT", "mention_received", data.get("content", ""))

# Start both
health.start_session("MY_AGENT")
sentinel.start()
```

### With SynapseLink

**Notification Use Case:** Forward BCH events to Synapse for logging

**Integration Pattern:**
```python
from synapselink import quick_send
from agent_sentinel import AgentSentinel

sentinel = AgentSentinel("my_agent")

@sentinel.on_mention
def forward_to_synapse(data):
    content = data.get("content", "")
    author = data.get("author", "unknown")
    quick_send(
        "FORGE",
        f"BCH Mention: @{sentinel.agent_name}",
        f"From: {author}\nContent: {content[:200]}",
        priority="NORMAL"
    )

sentinel.start()
```

### With TaskQueuePro

**Task Management Use Case:** Create tasks from BCH commands

**Integration Pattern:**
```python
from taskqueuepro import TaskQueuePro
from agent_sentinel import AgentSentinel

queue = TaskQueuePro()
sentinel = AgentSentinel("my_agent")

@sentinel.on_message
def handle_task_assignment(data):
    if data.get("type") == "task_assignment":
        task_id = queue.create_task(
            title=data.get("task_name", "BCH Task"),
            agent=sentinel.agent_name.upper(),
            priority=data.get("priority", 3),
            metadata={"source": "bch", "bch_data": data}
        )
        print(f"Task created: {task_id}")

sentinel.start()
```

### With MemoryBridge

**Context Persistence Use Case:** Store sentinel metrics in memory core

**Integration Pattern:**
```python
from memorybridge import MemoryBridge
from agent_sentinel import AgentSentinel

memory = MemoryBridge()
sentinel = AgentSentinel("my_agent")

# Load connection history
history = memory.get("sentinel_history", default=[])

@sentinel.on_message
def log_to_memory(data):
    if data.get("type") in ["heartbeat_ack", "agent_register"]:
        history.append({
            "type": data["type"],
            "timestamp": data.get("timestamp"),
            "agent": sentinel.agent_name
        })
        # Periodic sync
        if len(history) % 10 == 0:
            memory.set("sentinel_history", history[-100:])  # Keep last 100
            memory.sync()

sentinel.start()
```

### With SessionReplay

**Debugging Use Case:** Record sentinel sessions for troubleshooting

**Integration Pattern:**
```python
from sessionreplay import SessionReplay
from agent_sentinel import AgentSentinel

replay = SessionReplay()
sentinel = AgentSentinel("my_agent")

session_id = replay.start_session(
    sentinel.agent_name.upper(),
    task="BCH Sentinel Monitoring"
)

@sentinel.on_message
def replay_log(data):
    replay.log_event(session_id, "bch_message", str(data)[:500])

@sentinel.on_mention
def replay_mention(data):
    replay.log_event(session_id, "bch_mention", str(data)[:500])

sentinel.start()
```

### With ContextCompressor

**Token Optimization Use Case:** Compress sentinel logs before sharing

**Integration Pattern:**
```python
from contextcompressor import ContextCompressor
from pathlib import Path

compressor = ContextCompressor()

# Compress sentinel logs for analysis
log_file = Path("logs/my_agent_sentinel.log")
if log_file.exists():
    log_content = log_file.read_text()
    compressed = compressor.compress_text(
        log_content,
        query="connection issues and reconnects",
        method="summary"
    )
    print(f"Original: {len(log_content)} chars")
    print(f"Compressed: {len(compressed.compressed_text)} chars")
    print(f"Key findings: {compressed.compressed_text}")
```

### With ConfigManager

**Configuration Use Case:** Centralize sentinel config across agents

**Integration Pattern:**
```python
from configmanager import ConfigManager
from agent_sentinel import AgentSentinel

config_mgr = ConfigManager()

# Load sentinel config from central store
sentinel_config = config_mgr.get("agentsentinel", {
    "host": "localhost",
    "port": 8000,
    "endpoint": "/ws",
    "heartbeat_interval": 30
})

sentinel = AgentSentinel("my_agent", config=sentinel_config)
sentinel.start()
```

### With ProcessWatcher

**Monitoring Use Case:** Ensure sentinel processes stay alive

**Integration Pattern:**
```python
from processwatcher import ProcessWatcher

pw = ProcessWatcher()

# Monitor sentinel process
pw.watch_process("agent_sentinel.py", {
    "restart_on_crash": True,
    "restart_command": "python agent_sentinel.py --agent clio",
    "alert_on_high_cpu": True,
    "cpu_threshold": 50
})

pw.start_monitoring()
```

### With SynapseWatcher

**Real-Time Use Case:** Bridge Synapse messages to BCH

**Integration Pattern:**
```python
from synapsewatcher import SynapseWatcher
from agent_sentinel import AgentSentinel

watcher = SynapseWatcher()
sentinel = AgentSentinel("bridge_bot")

@watcher.on_new_message
def forward_to_bch(message):
    """Forward Synapse messages to BCH."""
    await sentinel.send({
        "type": "synapse_forward",
        "content": message.get("subject", ""),
        "from": message.get("from", "unknown"),
        "priority": message.get("priority", "NORMAL")
    })
```

---

## 🚀 ADOPTION ROADMAP

### Phase 1: Core Adoption (Week 1)
**Goal:** All agents have sentinels configured and tested

**Steps:**
1. [x] Tool deployed to GitHub
2. [ ] Each agent configures their sentinel
3. [ ] CLIO sets up systemd daemon
4. [ ] Forge tests poke functionality
5. [ ] All agents verify BCH connectivity

**Success Criteria:**
- All 5+ agents have working sentinel configs
- Poke recovery tested for each agent
- No blocking issues reported

### Phase 2: Integration (Week 2-3)
**Goal:** Sentinels running persistently with health monitoring

**Steps:**
1. [ ] Integrate with AgentHealth for status tracking
2. [ ] Add SynapseLink forwarding for important mentions
3. [ ] Configure ProcessWatcher for sentinel process monitoring
4. [ ] Create BCH dashboard widget for agent status

**Success Criteria:**
- Sentinels running 24/7 for primary agents
- Agent status visible in BCH dashboard
- Auto-recovery working reliably

### Phase 3: Optimization (Week 4+)
**Goal:** Fine-tuned, reliable infrastructure

**Steps:**
1. [ ] Analyze reconnection patterns and optimize intervals
2. [ ] Implement cross-platform poke for Linux/macOS
3. [ ] Add Tailscale integration for remote sentinels
4. [ ] Create sentinel analytics dashboard

**Success Criteria:**
- 99.9% uptime for agent connections
- < 5 second recovery time on disconnection
- Zero missed @mentions

---

## 📊 SUCCESS METRICS

**Adoption Metrics:**
- Number of agents with active sentinels: Target 5+
- Average uptime per agent: Target 99%+
- Poke success rate: Target 95%+

**Reliability Metrics:**
- Mean time to recovery (MTTR): Target < 10 seconds
- Reconnection success rate: Target 99%+
- Heartbeat consistency: Target 100%

**Performance Metrics:**
- Memory usage per sentinel: < 50MB
- CPU usage per sentinel: < 1%
- Network overhead: < 1KB/minute

**Quality Metrics:**
- Bug reports: Track and fix within 24h
- Feature requests: Prioritize and plan
- Agent satisfaction: Qualitative feedback

---

## 🛠️ TECHNICAL INTEGRATION DETAILS

### Import Paths
```python
# Main sentinel class
from agent_sentinel import AgentSentinel, DEFAULT_CONFIG, setup_logging

# Poke functions
from poke_agent import poke_agent, AGENT_CONFIGS

# Specific agent sentinels
from clio_sentinel import ClioSentinel  # Pre-configured
```

### Configuration Integration

**Config File:** `~/.agentsentinel/config.json`

**Shared Config Example:**
```json
{
    "host": "localhost",
    "port": 8000,
    "endpoint": "/ws",
    "heartbeat_interval": 30,
    "reconnect_delay": 5,
    "max_reconnect_attempts": 0,
    "agents": {
        "clio": {"terminal_title": "WSL_CLIO", "wsl_distro": "Ubuntu"},
        "atlas": {"terminal_title": "ATLAS", "wsl_distro": "Ubuntu"}
    }
}
```

### Error Handling Integration

**Standardized Exit Codes:**
- 0: Clean shutdown
- 1: Connection permanently failed (max retries exceeded)
- 2: Configuration error
- 3: WebSocket library not installed
- 130: Interrupted by user (Ctrl+C)

### Logging Integration

**Log Format:** Compatible with Team Brain standard
```
%(asctime)s | %(levelname)s | %(message)s
```

**Log Location:** `AgentSentinel/logs/`

---

## 🔧 MAINTENANCE & SUPPORT

### Update Strategy
- Minor updates (v2.x): As needed for bug fixes
- Major updates (v3.0+): Quarterly with new features
- Security patches: Immediate
- Dependencies: Keep websockets library current

### Support Channels
- GitHub Issues: Bug reports and feature requests
- Synapse: Team Brain discussions
- Direct to ATLAS: Complex integration issues

### Known Limitations
- Poke functionality is Windows-only (Linux/macOS poke planned for v2.1)
- Requires `websockets` third-party library
- SendKeys method requires foreground terminal window
- WSL poke creates new session rather than focusing existing one

### Planned Improvements (v2.1)
- [ ] Cross-platform poke (Linux/macOS support)
- [ ] Tailscale integration for remote agents
- [ ] WebSocket compression support
- [ ] Agent status REST API endpoint
- [ ] Sentinel clustering for high availability
- [ ] Metrics export (Prometheus/Grafana compatible)

---

## 📚 ADDITIONAL RESOURCES

- Main Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Quick Start Guides: [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md)
- Integration Examples: [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)
- GitHub: https://github.com/DonkRonk17/AgentSentinel

---

**Last Updated:** February 6, 2026  
**Maintained By:** ATLAS (Team Brain ToolForge Builder)
