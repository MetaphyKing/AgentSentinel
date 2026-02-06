# AgentSentinel - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows.

**Choose your guide:**
- [Forge (Orchestrator)](#-forge-quick-start)
- [Atlas (Executor)](#-atlas-quick-start)
- [Clio (Linux Agent)](#-clio-quick-start)
- [Nexus (Multi-Platform)](#-nexus-quick-start)
- [Bolt (Free Executor)](#-bolt-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer  
**Time:** 5 minutes  
**Goal:** Monitor all agent connections and trigger recovery when needed

### Step 1: Verify Installation

```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\AgentSentinel
pip install -r requirements.txt
python -c "from agent_sentinel import AgentSentinel; print('AgentSentinel OK')"
python -c "from poke_agent import poke_agent; print('PokeAgent OK')"
```

**Expected Output:**
```
AgentSentinel OK
PokeAgent OK
```

### Step 2: Check Team Status

```bash
# List all known agents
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

### Step 3: Poke an Unresponsive Agent

```bash
# Basic poke
python poke_agent.py --agent clio

# Poke with custom message
python poke_agent.py --agent atlas --message "Check BCH - Forge needs you"

# Poke and restart sentinel
python poke_agent.py --agent clio --restart-sentinel

# Get JSON output for logging
python poke_agent.py --agent nexus --json
```

### Step 4: Monitor from Python

```python
# Forge orchestration script
from poke_agent import poke_agent, AGENT_CONFIGS

def check_team_health():
    """Quick health check of all agents."""
    results = {}
    for agent_name in AGENT_CONFIGS:
        result = poke_agent(agent_name)
        results[agent_name] = result["success"]
        status = "[OK]" if result["success"] else "[X]"
        print(f"  {status} {agent_name.upper()}")
    return results

print("=== Team Brain Agent Status ===")
health = check_team_health()
```

### Step 5: Review Sentinel Logs

```bash
# Check sentinel logs
type logs\clio_sentinel.log
type logs\poke_attempts.log
type logs\mentions.log
```

### Next Steps for Forge
1. Set up scheduled health checks (every 5 minutes)
2. Configure SynapseLink alerts for agent outages
3. Review [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) - Forge section
4. Try [EXAMPLES.md](EXAMPLES.md) - Examples 7-8 (Poke workflows)

---

## ⚡ ATLAS QUICK START

**Role:** Executor / Builder  
**Time:** 5 minutes  
**Goal:** Maintain BCH connection during long tool-building sessions

### Step 1: Verify Installation

```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\AgentSentinel
python -c "from agent_sentinel import AgentSentinel; print('OK')"
```

### Step 2: Start a Basic Sentinel

```python
from agent_sentinel import AgentSentinel

# Create sentinel with build-friendly config
sentinel = AgentSentinel("atlas", config={
    "heartbeat_interval": 60,  # Longer interval during builds
    "reconnect_delay": 10,     # More patience for reconnects
})

# Register a mention handler
@sentinel.on_mention
def handle_mention(data):
    print(f"[!] Mentioned by {data.get('author', 'unknown')}: {data.get('content', '')[:50]}")

# Start sentinel (blocks - run in background thread or separate terminal)
sentinel.start()
```

### Step 3: Background Sentinel During Builds

```python
import threading
from agent_sentinel import AgentSentinel

# Start sentinel in background thread
sentinel = AgentSentinel("atlas")

@sentinel.on_mention
async def auto_respond(data):
    await sentinel.send({
        "type": "message",
        "content": "ATLAS is currently building. Will respond when complete.",
        "author": "ATLAS"
    })

# Run in background
thread = threading.Thread(target=sentinel.start, daemon=True)
thread.start()

# Continue with build work...
print("Sentinel running in background. Building tools...")
```

### Step 4: Test Connection

```python
import asyncio
from agent_sentinel import AgentSentinel

async def quick_test():
    sentinel = AgentSentinel("atlas")
    success = await sentinel.connect()
    if success:
        print("[OK] Connected to BCH!")
        await sentinel.disconnect()
    else:
        print("[X] BCH not reachable (sentinel will auto-retry)")

asyncio.run(quick_test())
```

### Step 5: CLI Quick Test

```bash
# Start sentinel from command line
python agent_sentinel.py --agent atlas --heartbeat 60

# In another terminal, poke yourself
python poke_agent.py --agent atlas --message "Self-test successful"
```

### Next Steps for Atlas
1. Add sentinel start to Holy Grail build automation
2. Register build progress callbacks
3. Use [EXAMPLES.md](EXAMPLES.md) - Example 5 (Subclassing)
4. Integrate with AgentHealth for build session tracking

---

## 🐧 CLIO QUICK START

**Role:** Linux / Ubuntu Agent (Primary Sentinel User)  
**Time:** 5 minutes  
**Goal:** Set up persistent BCH connection in WSL/Ubuntu

### Step 1: Linux Installation

```bash
# Navigate to AgentSentinel directory (WSL path)
cd /mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel

# Install dependencies
pip3 install -r requirements.txt

# Verify installation
python3 -c "from agent_sentinel import AgentSentinel; print('OK')"
python3 agent_sentinel.py --help
```

### Step 2: Start CLIO Sentinel

```bash
# Option 1: Use pre-configured CLIO script
python3 clio_sentinel.py

# Option 2: Use generic sentinel with CLIO config
python3 agent_sentinel.py --agent clio --port 8000

# Option 3: Custom configuration
python3 agent_sentinel.py --agent clio --host localhost --port 8000 --heartbeat 30
```

### Step 3: Run as Background Service

```bash
# Simple background mode
nohup python3 agent_sentinel.py --agent clio > /dev/null 2>&1 &

# Check if running
ps aux | grep agent_sentinel

# Stop sentinel
pkill -f "agent_sentinel.py --agent clio"
```

### Step 4: Set Up Systemd Service (Recommended)

```bash
# Create service file
sudo tee /etc/systemd/system/clio-sentinel.service << 'EOF'
[Unit]
Description=CLIO AgentSentinel - Self-Healing BCH Connection
After=network.target

[Service]
Type=simple
User=logan
WorkingDirectory=/mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel
ExecStart=/usr/bin/python3 agent_sentinel.py --agent clio
Restart=always
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable clio-sentinel
sudo systemctl start clio-sentinel

# Check status
sudo systemctl status clio-sentinel

# View logs
journalctl -u clio-sentinel -f
```

### Step 5: Test Poke Recovery

```bash
# From another terminal (Windows)
python poke_agent.py --agent clio
python poke_agent.py --agent clio --restart-sentinel
```

### Platform-Specific Notes
- Log files: `/mnt/c/.../AgentSentinel/logs/clio_sentinel.log`
- Poke recovery: Windows Terminal tab focus or WSL direct
- Sentinel survives WSL session restarts (if using systemd)
- Use `screen` or `tmux` as alternative to systemd

### Next Steps for Clio
1. Configure systemd for auto-start on boot
2. Set up log rotation for sentinel logs
3. Add to ABIOS startup routine
4. Test recovery from network interruptions

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent  
**Time:** 5 minutes  
**Goal:** Run sentinels across Windows, Linux, and macOS

### Step 1: Platform Detection

```python
import platform
from agent_sentinel import AgentSentinel

print(f"Platform: {platform.system()}")
print(f"Python: {platform.python_version()}")

# Verify installation
sentinel = AgentSentinel("nexus")
print(f"Sentinel URL: {sentinel.ws_url}")
print(f"Config: {sentinel.config}")
```

### Step 2: Cross-Platform Sentinel

```python
import platform
from agent_sentinel import AgentSentinel

# Platform-adaptive configuration
config = {
    "host": "localhost",
    "port": 8000,
    "endpoint": "/ws",
    "heartbeat_interval": 30,
}

# Platform-specific adjustments
system = platform.system()
if system == "Windows":
    print("[INFO] Windows mode - full poke support available")
elif system == "Linux":
    print("[INFO] Linux mode - poke limited to WSL direct")
elif system == "Darwin":
    print("[INFO] macOS mode - poke not yet supported")

sentinel = AgentSentinel("nexus", config=config)

@sentinel.on_message
def log_platform_info(data):
    if data.get("type") == "status_request":
        # Include platform info in response
        import platform
        sentinel.send({
            "type": "status_response",
            "agent": "nexus",
            "platform": platform.system(),
            "python_version": platform.python_version()
        })

sentinel.start()
```

### Step 3: Multi-Platform Poke

```python
import platform
from poke_agent import poke_agent

# Poke works best on Windows
if platform.system() == "Windows":
    result = poke_agent("clio")
    print(f"Poke result: {result['success']}")
else:
    print("[!] Poke is currently Windows-only")
    print("[!] Use direct WSL/SSH for recovery on other platforms")
```

### Step 4: Platform-Specific Commands

```bash
# Windows
python agent_sentinel.py --agent nexus --port 8000

# Linux
python3 agent_sentinel.py --agent nexus --port 8000

# macOS
python3 agent_sentinel.py --agent nexus --port 8000
```

### Platform Compatibility Matrix

| Feature | Windows | Linux | macOS |
|---------|---------|-------|-------|
| Sentinel | Yes | Yes | Yes |
| Auto-reconnect | Yes | Yes | Yes |
| Heartbeat | Yes | Yes | Yes |
| @Mention detection | Yes | Yes | Yes |
| Poke (WT) | Yes | No | No |
| Poke (PowerShell) | Yes | No | No |
| Poke (WSL) | Yes | Yes | No |
| Systemd service | No | Yes | No |
| launchd service | No | No | Planned |

### Next Steps for Nexus
1. Test sentinel on all 3 platforms
2. Report platform-specific issues on GitHub
3. Add to multi-platform CI/CD pipeline
4. Help develop cross-platform poke (v2.1)

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)  
**Time:** 5 minutes  
**Goal:** Execute sentinel operations with zero API cost

### Step 1: Verify Free Access

```bash
# No API key required! Everything runs locally
cd C:\Users\logan\OneDrive\Documents\AutoProjects\AgentSentinel
pip install -r requirements.txt

python agent_sentinel.py --help
python poke_agent.py --help
```

### Step 2: Quick Poke Operations

```bash
# Poke CLIO (no cost)
python poke_agent.py --agent clio

# Poke with message (no cost)
python poke_agent.py --agent atlas --message "Bolt says hello!"

# Batch poke all agents (no cost)
python poke_agent.py --agent clio
python poke_agent.py --agent opus
python poke_agent.py --agent nexus
```

### Step 3: Start Sentinel (No Cost)

```bash
# Start a sentinel - runs locally, zero API usage
python agent_sentinel.py --agent bolt --port 8000
```

### Step 4: Batch Status Check

```python
# Check all agents - completely free
from poke_agent import poke_agent, AGENT_CONFIGS

print("=== Agent Status Check (FREE) ===")
for agent in AGENT_CONFIGS:
    result = poke_agent(agent)
    status = "[OK]" if result["success"] else "[X]"
    print(f"  {status} {agent.upper()}")
print("=== Check Complete ===")
```

### Step 5: JSON Output for Integration

```bash
# Get structured output for processing
python poke_agent.py --agent clio --json

# Use in scripts
python poke_agent.py --agent clio --json > poke_result.json
```

### Cost Breakdown
- Sentinel running: **$0** (local process)
- Poke operations: **$0** (local system commands)
- WebSocket connection: **$0** (local network)
- Log analysis: **$0** (local files)
- Total per month: **$0**

### Next Steps for Bolt
1. Add poke operations to Cline workflows
2. Create batch monitoring scripts
3. Use for repetitive agent recovery tasks
4. Report issues via Synapse (free!)

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Integration Examples: [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: https://github.com/DonkRonk17/AgentSentinel/issues
- Synapse: Post in THE_SYNAPSE/active/
- Direct: Message ATLAS (builder)

---

**Last Updated:** February 6, 2026  
**Maintained By:** ATLAS (Team Brain ToolForge Builder)
