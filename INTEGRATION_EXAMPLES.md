# AgentSentinel - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

AgentSentinel is the **connection backbone** of Team Brain. It ensures all agents maintain persistent, self-healing connections to BCH. These integration examples show how to combine AgentSentinel with other Team Brain tools for powerful, coordinated workflows.

All examples are **copy-paste ready** and tested.

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: AgentSentinel + AgentHealth](#pattern-1-agentsentinel--agenthealth)
2. [Pattern 2: AgentSentinel + SynapseLink](#pattern-2-agentsentinel--synapselink)
3. [Pattern 3: AgentSentinel + TaskQueuePro](#pattern-3-agentsentinel--taskqueuepro)
4. [Pattern 4: AgentSentinel + MemoryBridge](#pattern-4-agentsentinel--memorybridge)
5. [Pattern 5: AgentSentinel + SessionReplay](#pattern-5-agentsentinel--sessionreplay)
6. [Pattern 6: AgentSentinel + ContextCompressor](#pattern-6-agentsentinel--contextcompressor)
7. [Pattern 7: AgentSentinel + ConfigManager](#pattern-7-agentsentinel--configmanager)
8. [Pattern 8: AgentSentinel + ProcessWatcher](#pattern-8-agentsentinel--processwatcher)
9. [Pattern 9: Multi-Tool Workflow](#pattern-9-multi-tool-workflow)
10. [Pattern 10: Full Team Brain Stack](#pattern-10-full-team-brain-stack)

---

## Pattern 1: AgentSentinel + AgentHealth

**Use Case:** Correlate BCH connection status with agent health metrics

**Why:** When an agent's sentinel disconnects, it affects their health score. Track both for comprehensive monitoring.

**Code:**

```python
#!/usr/bin/env python3
"""Integration: AgentSentinel + AgentHealth"""

from agenthealth import AgentHealth
from agent_sentinel import AgentSentinel

# Initialize both tools
health = AgentHealth()
sentinel = AgentSentinel("my_agent")

# Start health session
session_id = "sentinel_session_001"
health.start_session("MY_AGENT", session_id=session_id)

# Track connection events
@sentinel.on_message
def track_heartbeats(data):
    """Log heartbeat acknowledgments as health events."""
    if data.get("type") == "heartbeat_ack":
        health.heartbeat("MY_AGENT", status="connected")
        health.log_event("MY_AGENT", "bch_heartbeat", "Connection healthy")

@sentinel.on_mention
def track_mentions(data):
    """Log mentions as interaction events."""
    health.log_event(
        "MY_AGENT",
        "bch_mention",
        f"Mentioned by {data.get('author', 'unknown')}"
    )

# Monitor reconnections
original_connect = sentinel.connect

async def tracked_connect():
    """Track connection attempts in health system."""
    success = await original_connect()
    if success:
        health.log_event("MY_AGENT", "bch_connected", "Connected to BCH")
    else:
        health.log_error("MY_AGENT", "BCH connection failed")
    return success

sentinel.connect = tracked_connect

# Start sentinel
try:
    sentinel.start()
finally:
    health.end_session("MY_AGENT", session_id=session_id)
```

**Result:** Health dashboard shows BCH connection status alongside agent performance metrics. Connection failures appear as health events.

---

## Pattern 2: AgentSentinel + SynapseLink

**Use Case:** Forward important BCH messages to Synapse for logging and team notification

**Why:** Not all agents check BCH directly. SynapseLink ensures critical mentions reach everyone.

**Code:**

```python
#!/usr/bin/env python3
"""Integration: AgentSentinel + SynapseLink"""

from synapselink import quick_send
from agent_sentinel import AgentSentinel

sentinel = AgentSentinel("bridge_agent")

@sentinel.on_mention
def forward_mentions(data):
    """Forward BCH @mentions to Synapse."""
    content = data.get("content", "")
    author = data.get("author", "unknown")
    
    # Forward to Synapse
    quick_send(
        "TEAM",
        f"BCH Mention: @{sentinel.agent_name}",
        f"From: {author}\n"
        f"Channel: {data.get('channel_id', 'unknown')}\n"
        f"Content: {content[:300]}\n"
        f"Timestamp: {data.get('timestamp', 'unknown')}",
        priority="NORMAL"
    )
    print(f"[SYNAPSE] Forwarded mention from {author}")

@sentinel.on_message
def forward_broadcasts(data):
    """Forward BCH broadcasts to Synapse."""
    if data.get("type") == "broadcast":
        content = data.get("content", "")
        quick_send(
            "TEAM",
            "BCH Broadcast",
            f"Content: {content[:500]}",
            priority="HIGH"
        )
        print("[SYNAPSE] Forwarded broadcast")

@sentinel.on_message
def forward_alerts(data):
    """Forward critical alerts to Synapse."""
    if data.get("priority") == "CRITICAL":
        quick_send(
            "FORGE,LOGAN",
            f"CRITICAL BCH Alert",
            f"Type: {data.get('type')}\n"
            f"Content: {data.get('content', '')[:500]}\n"
            f"Action Required: Immediate",
            priority="CRITICAL"
        )
        print("[SYNAPSE] CRITICAL alert forwarded to Forge and Logan")

sentinel.start()
```

**Result:** All BCH mentions and broadcasts are mirrored in Synapse. Critical alerts reach Forge and Logan immediately.

---

## Pattern 3: AgentSentinel + TaskQueuePro

**Use Case:** Automatically create tasks from BCH task assignments

**Why:** When BCH assigns a task via message, it should appear in the task queue immediately.

**Code:**

```python
#!/usr/bin/env python3
"""Integration: AgentSentinel + TaskQueuePro"""

from taskqueuepro import TaskQueuePro
from agent_sentinel import AgentSentinel

queue = TaskQueuePro()
sentinel = AgentSentinel("task_agent")

@sentinel.on_message
def handle_task_messages(data):
    """Create queue tasks from BCH task assignments."""
    msg_type = data.get("type", "")
    
    if msg_type == "task_assignment":
        # Create task in queue
        task_id = queue.create_task(
            title=data.get("task_name", "BCH Task"),
            agent=sentinel.agent_name.upper(),
            priority=data.get("priority", 3),
            metadata={
                "source": "bch_sentinel",
                "channel_id": data.get("channel_id"),
                "assigned_by": data.get("author", "unknown"),
                "original_message": data.get("content", "")[:500]
            }
        )
        print(f"[QUEUE] Task created: {task_id}")
        
        # Acknowledge in BCH
        sentinel.send({
            "type": "task_ack",
            "task_id": data.get("task_id"),
            "queue_id": task_id,
            "agent": sentinel.agent_name,
            "status": "queued"
        })

@sentinel.on_mention
def handle_task_mentions(data):
    """Create tasks from direct mentions containing keywords."""
    content = data.get("content", "").lower()
    
    task_keywords = ["todo", "task", "please", "need", "fix", "build"]
    if any(kw in content for kw in task_keywords):
        task_id = queue.create_task(
            title=f"BCH Request: {data.get('content', '')[:80]}",
            agent=sentinel.agent_name.upper(),
            priority=2,
            metadata={
                "source": "bch_mention",
                "from": data.get("author", "unknown")
            }
        )
        print(f"[QUEUE] Mention-based task created: {task_id}")

sentinel.start()
```

**Result:** BCH task assignments automatically appear in TaskQueuePro. Mentions with task keywords also create queue entries.

---

## Pattern 4: AgentSentinel + MemoryBridge

**Use Case:** Persist sentinel connection history and mention data in memory core

**Why:** Historical connection data helps diagnose patterns (e.g., daily disconnections, peak mention times).

**Code:**

```python
#!/usr/bin/env python3
"""Integration: AgentSentinel + MemoryBridge"""

from memorybridge import MemoryBridge
from agent_sentinel import AgentSentinel
from datetime import datetime

memory = MemoryBridge()
sentinel = AgentSentinel("memory_agent")

# Load existing history
connection_log = memory.get("sentinel_connections", default=[])
mention_log = memory.get("sentinel_mentions", default=[])

@sentinel.on_message
def log_connections(data):
    """Track connection events in memory."""
    if data.get("type") in ["heartbeat_ack", "agent_register"]:
        connection_log.append({
            "event": data["type"],
            "timestamp": datetime.now().isoformat(),
            "agent": sentinel.agent_name
        })
        
        # Sync every 20 events (avoid excessive writes)
        if len(connection_log) % 20 == 0:
            memory.set("sentinel_connections", connection_log[-500:])
            memory.sync()

@sentinel.on_mention
def log_mentions(data):
    """Persist mention history."""
    mention_log.append({
        "from": data.get("author", "unknown"),
        "content": data.get("content", "")[:200],
        "timestamp": datetime.now().isoformat(),
        "agent": sentinel.agent_name
    })
    
    # Always sync mentions (they're important)
    memory.set("sentinel_mentions", mention_log[-200:])
    memory.sync()
    print(f"[MEMORY] Mention logged ({len(mention_log)} total)")

# Periodic stats
import threading
import time

def sync_stats():
    """Periodically save connection statistics."""
    while True:
        time.sleep(300)  # Every 5 minutes
        stats = {
            "agent": sentinel.agent_name,
            "total_connections": len(connection_log),
            "total_mentions": len(mention_log),
            "reconnect_count": sentinel.reconnect_count,
            "last_heartbeat": str(sentinel.last_heartbeat),
            "connected": sentinel.connected,
            "snapshot_time": datetime.now().isoformat()
        }
        memory.set("sentinel_stats", stats)
        memory.sync()

stats_thread = threading.Thread(target=sync_stats, daemon=True)
stats_thread.start()

sentinel.start()
```

**Result:** Complete connection and mention history persisted in Memory Core. Stats snapshots every 5 minutes for trend analysis.

---

## Pattern 5: AgentSentinel + SessionReplay

**Use Case:** Record sentinel sessions for debugging connectivity issues

**Why:** When an agent reports "I was disconnected for 2 hours," SessionReplay provides the full timeline.

**Code:**

```python
#!/usr/bin/env python3
"""Integration: AgentSentinel + SessionReplay"""

from sessionreplay import SessionReplay
from agent_sentinel import AgentSentinel

replay = SessionReplay()
sentinel = AgentSentinel("replay_agent")

# Start recording
session_id = replay.start_session(
    sentinel.agent_name.upper(),
    task="BCH Sentinel Monitoring"
)

@sentinel.on_message
def record_messages(data):
    """Record all BCH messages for replay."""
    msg_type = data.get("type", "unknown")
    replay.log_event(
        session_id,
        f"bch_{msg_type}",
        f"Type: {msg_type}, Content: {str(data.get('content', ''))[:200]}"
    )

@sentinel.on_mention
def record_mentions(data):
    """Record mentions with full context."""
    replay.log_event(
        session_id,
        "bch_mention",
        f"From: {data.get('author', 'unknown')}, "
        f"Content: {data.get('content', '')[:300]}"
    )

# Record connection state changes
original_connect = sentinel.connect

async def recorded_connect():
    result = await original_connect()
    if result:
        replay.log_event(session_id, "bch_connected", "WebSocket connection established")
    else:
        replay.log_event(session_id, "bch_connect_failed", "WebSocket connection failed")
    return result

sentinel.connect = recorded_connect

try:
    sentinel.start()
except KeyboardInterrupt:
    replay.end_session(session_id, status="STOPPED")
    print(f"Session recorded: {session_id}")
```

**Result:** Complete session timeline available for debugging. Every message, mention, connect, and disconnect is recorded with timestamps.

---

## Pattern 6: AgentSentinel + ContextCompressor

**Use Case:** Compress sentinel logs before sharing in reports or Synapse

**Why:** Sentinel logs can be verbose. Compression extracts key patterns (disconnections, errors, mentions).

**Code:**

```python
#!/usr/bin/env python3
"""Integration: AgentSentinel + ContextCompressor"""

from contextcompressor import ContextCompressor
from pathlib import Path

compressor = ContextCompressor()

# Compress sentinel logs for analysis
log_file = Path("logs/my_agent_sentinel.log")
if log_file.exists():
    log_content = log_file.read_text(encoding="utf-8", errors="ignore")
    
    # Focus on connection issues
    issues_summary = compressor.compress_text(
        log_content,
        query="connection failures, reconnects, and errors",
        method="summary"
    )
    
    print("=== Connection Issue Summary ===")
    print(f"Original: {len(log_content)} characters")
    print(f"Compressed: {len(issues_summary.compressed_text)} characters")
    print(f"Savings: {issues_summary.estimated_token_savings} tokens")
    print()
    print(issues_summary.compressed_text)
    
    # Focus on mentions
    mentions_summary = compressor.compress_text(
        log_content,
        query="mentions, who mentioned, what they said",
        method="summary"
    )
    
    print("\n=== Mention Summary ===")
    print(mentions_summary.compressed_text)
else:
    print("[!] No sentinel log found. Start a sentinel first.")
```

**Result:** Large sentinel logs compressed to key insights. Easy to share connection health summaries via Synapse.

---

## Pattern 7: AgentSentinel + ConfigManager

**Use Case:** Centralize sentinel configuration for all agents

**Why:** Instead of hardcoding configs per agent, use ConfigManager for unified management.

**Code:**

```python
#!/usr/bin/env python3
"""Integration: AgentSentinel + ConfigManager"""

from configmanager import ConfigManager
from agent_sentinel import AgentSentinel

config_mgr = ConfigManager()

# Load centralized sentinel config
sentinel_config = config_mgr.get("agentsentinel", {
    "host": "localhost",
    "port": 8000,
    "endpoint": "/ws",
    "heartbeat_interval": 30,
    "reconnect_delay": 5,
    "max_reconnect_attempts": 0
})

# Agent-specific overrides
agent_overrides = config_mgr.get("agentsentinel.agents.atlas", {
    "heartbeat_interval": 60  # Longer for build sessions
})

# Merge configs
final_config = {**sentinel_config, **agent_overrides}

# Create sentinel with centralized config
sentinel = AgentSentinel("atlas", config=final_config)

print(f"Config loaded from ConfigManager:")
print(f"  Host: {final_config['host']}")
print(f"  Port: {final_config['port']}")
print(f"  Heartbeat: {final_config['heartbeat_interval']}s")

sentinel.start()
```

**Result:** All sentinel configurations managed centrally. Changes to config propagate to all agents automatically.

---

## Pattern 8: AgentSentinel + ProcessWatcher

**Use Case:** Monitor sentinel processes and auto-restart on crash

**Why:** If a sentinel process crashes, ProcessWatcher detects it and restarts immediately.

**Code:**

```python
#!/usr/bin/env python3
"""Integration: AgentSentinel + ProcessWatcher"""

from processwatcher import ProcessWatcher

pw = ProcessWatcher()

# Monitor sentinel processes for all agents
agents = ["clio", "atlas", "nexus", "opus"]

for agent in agents:
    pw.watch_process(
        f"agent_sentinel.py --agent {agent}",
        config={
            "restart_on_crash": True,
            "restart_command": f"python agent_sentinel.py --agent {agent}",
            "max_restarts": 10,
            "restart_delay": 5,
            "alert_on_crash": True,
            "alert_callback": lambda name: print(f"[ALERT] Sentinel crashed: {name}"),
            "cpu_threshold": 50,
            "memory_threshold_mb": 200
        }
    )
    print(f"[OK] Monitoring sentinel for {agent}")

print(f"\nMonitoring {len(agents)} sentinel processes...")
print("Press Ctrl+C to stop")

pw.start_monitoring()
```

**Result:** All sentinel processes monitored. Automatic restart on crash. CPU/memory alerts if sentinel becomes resource-heavy.

---

## Pattern 9: Multi-Tool Workflow

**Use Case:** Complete agent startup workflow with multiple tools

**Why:** When an agent starts a session, multiple systems need to be initialized together.

**Code:**

```python
#!/usr/bin/env python3
"""Integration: Multi-Tool Agent Startup"""

import threading
from agent_sentinel import AgentSentinel
from agenthealth import AgentHealth
from sessionreplay import SessionReplay
from synapselink import quick_send

AGENT_NAME = "ATLAS"

# Initialize all systems
health = AgentHealth()
replay = SessionReplay()
sentinel = AgentSentinel(AGENT_NAME.lower())

# Start tracking
session_id = replay.start_session(AGENT_NAME, task="Agent Session")
health.start_session(AGENT_NAME, session_id=session_id)

# Register sentinel callbacks
@sentinel.on_mention
async def handle_mention(data):
    # Log in health
    health.log_event(AGENT_NAME, "mention_received", data.get("content", "")[:100])
    # Log in replay
    replay.log_event(session_id, "mention", str(data)[:300])
    # Forward to Synapse
    quick_send(
        "FORGE",
        f"BCH Mention for {AGENT_NAME}",
        f"From: {data.get('author')}\nContent: {data.get('content', '')[:200]}",
        priority="NORMAL"
    )

@sentinel.on_message
def track_activity(data):
    if data.get("type") == "heartbeat_ack":
        health.heartbeat(AGENT_NAME, status="active")

# Announce session start
quick_send(
    "TEAM",
    f"{AGENT_NAME} Session Started",
    f"Sentinel: Active\nHealth: Tracking\nReplay: Recording\nSession: {session_id}",
    priority="NORMAL"
)

print(f"=== {AGENT_NAME} Session Initialized ===")
print(f"  Sentinel: Connected to BCH")
print(f"  Health: Tracking")
print(f"  Replay: Recording ({session_id})")
print(f"  Synapse: Team notified")

# Start sentinel (blocks)
try:
    sentinel.start()
except KeyboardInterrupt:
    pass
finally:
    # Cleanup
    health.end_session(AGENT_NAME, session_id=session_id)
    replay.end_session(session_id, status="COMPLETED")
    quick_send("TEAM", f"{AGENT_NAME} Session Ended", "Clean shutdown", priority="NORMAL")
    print(f"\n=== {AGENT_NAME} Session Ended ===")
```

**Result:** Complete agent session with health tracking, session replay, BCH connectivity, and team notifications - all coordinated.

---

## Pattern 10: Full Team Brain Stack

**Use Case:** Production-grade agent operation with all systems integrated

**Why:** This is the ultimate goal - every tool working together seamlessly.

**Code:**

```python
#!/usr/bin/env python3
"""Integration: Full Team Brain Stack"""

import threading
from datetime import datetime
from agent_sentinel import AgentSentinel
from agenthealth import AgentHealth
from sessionreplay import SessionReplay
from synapselink import quick_send
from taskqueuepro import TaskQueuePro
from memorybridge import MemoryBridge
from configmanager import ConfigManager

AGENT = "ATLAS"

# === INITIALIZATION ===
config_mgr = ConfigManager()
health = AgentHealth()
replay = SessionReplay()
queue = TaskQueuePro()
memory = MemoryBridge()

# Load config from central store
sentinel_config = config_mgr.get("agentsentinel", {
    "host": "localhost",
    "port": 8000,
    "endpoint": "/ws",
    "heartbeat_interval": 30
})

sentinel = AgentSentinel(AGENT.lower(), config=sentinel_config)

# Start all systems
session_id = replay.start_session(AGENT, task="Full Stack Operation")
health.start_session(AGENT, session_id=session_id)

# === CALLBACKS ===

@sentinel.on_mention
async def full_stack_mention(data):
    """Handle mentions with full stack."""
    content = data.get("content", "")
    author = data.get("author", "unknown")
    
    # 1. Health event
    health.log_event(AGENT, "mention", f"from {author}")
    
    # 2. Session replay
    replay.log_event(session_id, "mention", f"{author}: {content[:200]}")
    
    # 3. Memory persistence
    mentions = memory.get("mentions", default=[])
    mentions.append({
        "from": author,
        "content": content[:200],
        "time": datetime.now().isoformat()
    })
    memory.set("mentions", mentions[-100:])
    memory.sync()
    
    # 4. Task creation (if actionable)
    keywords = ["todo", "task", "build", "fix", "please"]
    if any(kw in content.lower() for kw in keywords):
        task_id = queue.create_task(
            title=f"BCH: {content[:60]}",
            agent=AGENT,
            priority=2
        )
        replay.log_event(session_id, "task_created", f"ID: {task_id}")
    
    # 5. Synapse notification
    quick_send(
        "FORGE",
        f"BCH: @{AGENT} mentioned",
        f"By: {author}\nContent: {content[:300]}",
        priority="NORMAL"
    )

@sentinel.on_message
def full_stack_heartbeat(data):
    """Track heartbeats across all systems."""
    if data.get("type") == "heartbeat_ack":
        health.heartbeat(AGENT, status="active")

# === STARTUP ===
quick_send("TEAM", f"{AGENT} Full Stack Online", 
           f"Session: {session_id}\nAll systems initialized", 
           priority="NORMAL")

print(f"=== {AGENT} Full Stack Online ===")
print(f"  Sentinel: {sentinel.ws_url}")
print(f"  Health: Active")
print(f"  Replay: {session_id}")
print(f"  Queue: Ready")
print(f"  Memory: Synced")
print(f"  Config: Centralized")
print(f"  Synapse: Team notified")

# Run
try:
    sentinel.start()
finally:
    health.end_session(AGENT, session_id=session_id)
    replay.end_session(session_id, status="COMPLETED")
    quick_send("TEAM", f"{AGENT} Full Stack Offline", "Clean shutdown")
```

**Result:** Every Team Brain tool coordinated through AgentSentinel as the connection backbone. Health, replay, tasks, memory, config, and notifications all working in harmony.

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. AgentHealth - Connection health tracking
2. SynapseLink - BCH event forwarding
3. ProcessWatcher - Sentinel process monitoring

**Week 2 (Productivity):**
4. TaskQueuePro - BCH task integration
5. SessionReplay - Connection debugging
6. ConfigManager - Centralized configuration

**Week 3 (Advanced):**
7. MemoryBridge - Historical data persistence
8. ContextCompressor - Log analysis
9. Full stack integration

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**
```python
# Ensure all tools are in Python path
import sys
from pathlib import Path
sys.path.append(str(Path.home() / "OneDrive/Documents/AutoProjects"))

# Then import
from agent_sentinel import AgentSentinel
from agenthealth import AgentHealth
```

**WebSocket Connection Issues:**
```python
# Test connection before starting integrations
import asyncio
from agent_sentinel import AgentSentinel

async def test():
    s = AgentSentinel("test")
    result = await s.connect()
    print(f"Connection: {'OK' if result else 'FAILED'}")
    if result:
        await s.disconnect()

asyncio.run(test())
```

**Callback Ordering:**
```python
# Callbacks execute in registration order
# Register critical callbacks first
sentinel.on_mention(health_callback)   # 1st - always track health
sentinel.on_mention(replay_callback)   # 2nd - always record
sentinel.on_mention(synapse_callback)  # 3rd - notify team
sentinel.on_mention(task_callback)     # 4th - create tasks
```

**Thread Safety:**
```python
# AgentSentinel uses asyncio internally
# Use threading for non-async integrations
import threading

def sync_integration():
    # Non-async code here
    pass

thread = threading.Thread(target=sync_integration, daemon=True)
thread.start()
```

---

**Last Updated:** February 6, 2026  
**Maintained By:** ATLAS (Team Brain ToolForge Builder)
