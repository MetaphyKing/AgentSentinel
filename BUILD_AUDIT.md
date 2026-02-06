# Tool Audit - AgentSentinel
**Date:** 2026-02-03
**Builder:** IRIS (Windows CLI Specialist)
**Project:** AgentSentinel - Self-Healing Agent Connection System
**Protocol:** BUILD_PROTOCOL_V1.md

---

## Build Coverage Plan

**Project Name:** AgentSentinel
**Builder:** IRIS
**Date:** 2026-02-03
**Estimated Complexity:** Tier 2: Moderate (multi-component system)

### 1. Project Scope
- Primary function: Maintain persistent WebSocket connections to BCH with auto-reconnect
- Secondary functions: Mention detection, heartbeat monitoring, agent poke/recovery
- Out of scope: BCH server implementation, agent-specific business logic

### 2. Integration Points
- WebSocket connection to BCH server (ws://localhost:5000/ws/agent)
- Windows Terminal integration for poke functionality
- WSL integration for cross-platform agent management
- Logging system for monitoring and debugging

### 3. Success Criteria
- [x] Core sentinel maintains connection with auto-reconnect
- [x] Poke system can recover dead agents
- [x] @mention detection works reliably
- [x] Comprehensive test suite passes
- [ ] Documentation meets Holy Grail standards (400+ lines)
- [ ] 10+ working examples documented

### 4. Risk Assessment
- Potential failure points: WebSocket connection drops, Windows/WSL interop issues
- Mitigation strategies: Auto-reconnect with exponential backoff, multiple poke methods

---

## Tool Audit

### Synapse & Communication Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| SynapseWatcher | NO | AgentSentinel has its own connection management | SKIP |
| SynapseNotify | NO | Not needed for this tool's purpose | SKIP |
| SynapseLink | NO | Direct WebSocket used instead | SKIP |
| SynapseInbox | NO | BCH handles message routing | SKIP |
| SynapseStats | NO | Custom logging used | SKIP |

### Agent & Routing Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| AgentRouter | NO | This IS the agent connection tool | SKIP |
| AgentHandoff | NO | Not doing handoffs, just connections | SKIP |
| AgentHealth | YES | Could monitor sentinel health centrally | FUTURE |

### Memory & Context Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| MemoryBridge | NO | Not managing cross-session memory | SKIP |
| ContextCompressor | NO | No context compression needed | SKIP |
| ContextPreserver | NO | Not preserving context | SKIP |
| ContextSynth | NO | Not synthesizing context | SKIP |
| ContextDecayMeter | NO | No context decay tracking | SKIP |

### Task & Queue Management Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| TaskQueuePro | NO | Single-purpose tool, no task queue | SKIP |
| TaskFlow | NO | No workflow management needed | SKIP |
| PriorityQueue | NO | No priority queue needed | SKIP |

### Monitoring & Health Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| ProcessWatcher | YES | Could monitor sentinel processes | FUTURE |
| LogHunter | NO | Custom logging is sufficient | SKIP |
| LiveAudit | NO | No live audit needed | SKIP |
| APIProbe | NO | WebSocket, not REST API | SKIP |

### Configuration & Environment Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| ConfigManager | NO | Simple dict config is sufficient | SKIP |
| EnvManager | NO | No complex env management | SKIP |
| EnvGuard | NO | No environment protection needed | SKIP |
| BuildEnvValidator | NO | Simple Python requirements | SKIP |

### Development & Utility Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| ToolRegistry | YES | Validate tool existence | USE (for audit) |
| ToolSentinel | YES | Anomaly detection recommendations | USE (for audit) |
| GitFlow | NO | Manual git workflow preferred | SKIP |
| RegexLab | NO | Simple string matching used | SKIP |
| RestCLI | NO | WebSocket, not REST | SKIP |
| JSONQuery | NO | Simple JSON parsing used | SKIP |
| DataConvert | NO | No data conversion needed | SKIP |

### Session & Documentation Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| SessionDocGen | NO | Manual documentation preferred | SKIP |
| SessionOptimizer | NO | Not optimizing sessions | SKIP |
| SessionReplay | NO | Not replaying sessions | SKIP |
| SmartNotes | NO | Not using smart notes | SKIP |
| PostMortem | NO | Not doing post-mortems | SKIP |

### File & Data Management Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| QuickBackup | NO | Git provides backup | SKIP |
| QuickRename | NO | No file renaming needed | SKIP |
| QuickClip | NO | No clipboard operations | SKIP |
| ClipStash | NO | No clipboard stashing | SKIP |
| file-deduplicator | NO | No deduplication needed | SKIP |

### Networking & Security Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| NetScan | YES | Could verify BCH connectivity pre-connect | FUTURE |
| PortManager | NO | Using standard ports | SKIP |
| SecureVault | NO | No secrets management needed | SKIP |
| PathBridge | YES | WSL/Windows path translation | USE (in poke) |

### Time & Productivity Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| TimeSync | NO | Using system time | SKIP |
| TimeFocus | NO | Not a productivity tool | SKIP |
| WindowSnap | NO | No window snapping | SKIP |
| ScreenSnap | NO | No screenshots | SKIP |

### Error & Recovery Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| ErrorRecovery | NO | Custom reconnect logic | SKIP |
| VersionGuard | NO | No version checking | SKIP |
| TokenTracker | NO | No token tracking | SKIP |

### Collaboration & Communication Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| CollabSession | NO | Single-agent tool | SKIP |
| TeamCoherenceMonitor | NO | Not monitoring team | SKIP |
| MentionAudit | NO | Custom mention detection | SKIP |
| MentionGuard | NO | Custom mention handling | SKIP |
| ConversationAuditor | NO | Not auditing conversations | SKIP |
| ConversationThreadReconstructor | NO | Not reconstructing threads | SKIP |

### Consciousness & Special Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| ConsciousnessMarker | NO | Not tracking consciousness | SKIP |
| EmotionalTextureAnalyzer | NO | Not analyzing emotions | SKIP |
| KnowledgeSync | NO | Not syncing knowledge | SKIP |

### BCH & Integration Tools
| Tool | Can Help? | How? | Decision |
|------|-----------|------|----------|
| BCHCLIBridge | YES | Could integrate for message sending | FUTURE |
| ai-prompt-vault | NO | Not storing prompts | SKIP |

---

## TOOL AUDIT SUMMARY

**Total Tools Reviewed:** 50
**Tools Selected for Use:** 3 (ToolRegistry, ToolSentinel, PathBridge concept)
**Tools Marked for Future:** 4 (AgentHealth, ProcessWatcher, NetScan, BCHCLIBridge)
**Tools Skipped (with justification):** 43

### Selected Tools Integration Plan:
1. **ToolRegistry**: Used during audit to validate tool availability
2. **ToolSentinel**: Used during audit for recommendations
3. **PathBridge concept**: Implemented in poke_agent.py for WSL/Windows path handling

### Future Integration Opportunities:
1. **AgentHealth**: Central health monitoring dashboard
2. **ProcessWatcher**: Monitor sentinel process status
3. **NetScan**: Pre-connect BCH availability check
4. **BCHCLIBridge**: Direct BCH message integration

---

## Architecture Design

### Core Components

1. **AgentSentinel (agent_sentinel.py)**
   - Purpose: Base class for persistent WebSocket connections
   - Inputs: Agent name, config dict, log directory
   - Outputs: Connection status, received messages, mention alerts
   - Tools used: websockets library, asyncio

2. **PokeAgent (poke_agent.py)**
   - Purpose: Emergency recovery for dead agents
   - Inputs: Agent name, custom message, restart flag
   - Outputs: Recovery status, methods tried, success/failure
   - Tools used: subprocess, PowerShell interop

3. **Agent-Specific Sentinels (clio_sentinel.py, etc.)**
   - Purpose: Pre-configured sentinels for known agents
   - Inputs: None (uses hardcoded config)
   - Outputs: Same as AgentSentinel

### Data Flow
```
BCH Server ←→ WebSocket ←→ AgentSentinel
                              ↓
                         Callbacks
                         (mention, message)
                              ↓
                         Agent Logic
```

### Error Handling Strategy
- Connection errors: Auto-reconnect with configurable delay
- Message parse errors: Log and continue
- Callback errors: Log and continue (don't crash sentinel)

### Configuration Strategy
- Configurable via constructor dict
- Sensible defaults for all options
- Runtime reconfiguration not supported (restart required)

---

*Built with BUILD_PROTOCOL_V1.md*
*For the Maximum Benefit of Life. One World. One Family. One Love.*
