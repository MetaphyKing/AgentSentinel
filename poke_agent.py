#!/usr/bin/env python3
"""
Poke Agent - Generic Emergency Recovery Script
===============================================
Part of AgentSentinel system for Metaphy LLC / Team Brain

Purpose: External recovery script that can "poke" any BCH agent back to life.
         Activates the agent's terminal and optionally restarts their sentinel.

Usage:
    python poke_agent.py --agent clio                    # Basic poke
    python poke_agent.py --agent opus --message "Hey!"   # Custom message
    python poke_agent.py --agent clio --restart-sentinel # Also restart sentinel
    python poke_agent.py --agent gemini --json           # JSON output for BCH

Author: Team Brain (Opus - Architect)
Version: 2.0.0
"""

import subprocess
import sys
import argparse
import json
import time
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

# =============================================================================
# CONFIGURATION
# =============================================================================

AGENT_CONFIGS = {
    "clio": {
        "terminal_title": "WSL_CLIO",
        "wsl_distro": "Ubuntu",
        "sentinel_path": "/mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel",
        "default_message": "I'm checking BCH now - connection restored."
    },
    "opus": {
        "terminal_title": "OPUS",
        "wsl_distro": "Ubuntu",
        "sentinel_path": "/mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel",
        "default_message": "Opus Sentinel reconnecting to BCH..."
    },
    "gemini": {
        "terminal_title": "GEMINI",
        "wsl_distro": "Ubuntu",
        "sentinel_path": "/mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel",
        "default_message": "Gemini back online and monitoring BCH."
    },
    "gpt5": {
        "terminal_title": "GPT5",
        "wsl_distro": "Ubuntu",
        "sentinel_path": "/mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel",
        "default_message": "GPT-5 Sentinel active."
    },
    "grok": {
        "terminal_title": "GROK",
        "wsl_distro": "Ubuntu",
        "sentinel_path": "/mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel",
        "default_message": "Grok monitoring BCH."
    },
    "nexus": {
        "terminal_title": "NEXUS",
        "wsl_distro": "Ubuntu",
        "sentinel_path": "/mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel",
        "default_message": "Nexus Sentinel online."
    },
    "atlas": {
        "terminal_title": "ATLAS",
        "wsl_distro": "Ubuntu",
        "sentinel_path": "/mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel",
        "default_message": "Atlas connected to BCH."
    },
}

# Logging setup
LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / "poke_attempts.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


# =============================================================================
# POKE METHODS
# =============================================================================

def try_windows_terminal(agent_config: Dict[str, Any]) -> bool:
    """
    Attempt to activate via Windows Terminal CLI.
    Most reliable if agent has a named WT profile.
    """
    try:
        title = agent_config["terminal_title"]
        # Focus the tab by title
        result = subprocess.run(
            ["wt.exe", "-w", "0", "focus-tab", "-t", title],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            logger.info(f"Windows Terminal focus succeeded for {title}")
            return True
        else:
            logger.warning(f"WT focus returned {result.returncode}: {result.stderr}")
            return False
    except FileNotFoundError:
        logger.warning("wt.exe not found - Windows Terminal not installed?")
        return False
    except subprocess.TimeoutExpired:
        logger.warning("Windows Terminal command timed out")
        return False
    except Exception as e:
        logger.error(f"Windows Terminal method failed: {e}")
        return False


def try_powershell_activation(agent_config: Dict[str, Any]) -> bool:
    """
    Attempt to activate window via PowerShell.
    Uses Win32 API to find and focus the window.
    """
    title = agent_config["terminal_title"]
    ps_script = f'''
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win32 {{
    [DllImport("user32.dll")]
    public static extern IntPtr FindWindow(string lpClassName, string lpWindowName);
    [DllImport("user32.dll")]
    public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")]
    public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
}}
"@
$hwnd = [Win32]::FindWindow([NullString]::Value, "{title}")
if ($hwnd -ne [IntPtr]::Zero) {{
    [Win32]::ShowWindow($hwnd, 9)  # SW_RESTORE
    [Win32]::SetForegroundWindow($hwnd)
    exit 0
}} else {{
    # Try partial match
    $windows = Get-Process | Where-Object {{$_.MainWindowTitle -like "*{title}*"}}
    if ($windows) {{
        $hwnd = $windows[0].MainWindowHandle
        [Win32]::ShowWindow($hwnd, 9)
        [Win32]::SetForegroundWindow($hwnd)
        exit 0
    }}
    exit 1
}}
'''
    try:
        result = subprocess.run(
            ["powershell", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            logger.info(f"PowerShell window activation succeeded for {title}")
            return True
        else:
            logger.warning(f"PowerShell activation failed: {result.stderr}")
            return False
    except Exception as e:
        logger.error(f"PowerShell method failed: {e}")
        return False


def try_wsl_direct(agent_config: Dict[str, Any]) -> bool:
    """
    Start a fresh WSL session for the agent.
    Last resort - will create new terminal if needed.
    """
    distro = agent_config["wsl_distro"]
    try:
        # Just verify WSL is accessible
        result = subprocess.run(
            ["wsl", "-d", distro, "--", "echo", "poke"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            logger.info(f"WSL direct access confirmed for {distro}")
            return True
        else:
            logger.warning(f"WSL access failed: {result.stderr}")
            return False
    except Exception as e:
        logger.error(f"WSL direct method failed: {e}")
        return False


def send_keys(agent_config: Dict[str, Any], message: str) -> bool:
    """
    Send keystrokes to the agent's terminal.
    Uses PowerShell SendKeys.
    """
    title = agent_config["terminal_title"]
    # Escape special characters for SendKeys
    safe_message = message.replace("{", "{{").replace("}", "}}").replace("+", "{+}").replace("^", "{^}").replace("%", "{%}")
    
    ps_script = f'''
Add-Type -AssemblyName System.Windows.Forms
Start-Sleep -Milliseconds 500
[System.Windows.Forms.SendKeys]::SendWait("{safe_message}")
[System.Windows.Forms.SendKeys]::SendWait("{{ENTER}}")
'''
    try:
        result = subprocess.run(
            ["powershell", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            logger.info(f"SendKeys succeeded")
            return True
        else:
            logger.warning(f"SendKeys failed: {result.stderr}")
            return False
    except Exception as e:
        logger.error(f"SendKeys failed: {e}")
        return False


def restart_sentinel(agent_name: str, agent_config: Dict[str, Any]) -> bool:
    """
    Restart the agent's sentinel process via WSL.
    """
    distro = agent_config["wsl_distro"]
    sentinel_path = agent_config["sentinel_path"]
    
    # Kill existing sentinel and start new one
    commands = [
        f"pkill -f '{agent_name}_sentinel.py' 2>/dev/null || true",
        f"cd {sentinel_path} && nohup python3 agent_sentinel.py --agent {agent_name} > /dev/null 2>&1 &"
    ]
    
    try:
        for cmd in commands:
            result = subprocess.run(
                ["wsl", "-d", distro, "--", "bash", "-c", cmd],
                capture_output=True,
                text=True,
                timeout=10
            )
        logger.info(f"Sentinel restart initiated for {agent_name}")
        return True
    except Exception as e:
        logger.error(f"Sentinel restart failed: {e}")
        return False


# =============================================================================
# MAIN POKE FUNCTION
# =============================================================================

def poke_agent(
    agent_name: str,
    message: Optional[str] = None,
    restart: bool = False,
    json_output: bool = False
) -> Dict[str, Any]:
    """
    Main poke function - attempts to revive an agent.
    
    Args:
        agent_name: Name of the agent to poke
        message: Optional custom message to send
        restart: Whether to restart the sentinel
        json_output: Whether to format output as JSON
    
    Returns:
        Dictionary with results
    """
    agent_name = agent_name.lower()
    
    # Get or create config
    if agent_name in AGENT_CONFIGS:
        config = AGENT_CONFIGS[agent_name]
    else:
        # Create generic config for unknown agents
        config = {
            "terminal_title": agent_name.upper(),
            "wsl_distro": "Ubuntu",
            "sentinel_path": "/mnt/c/Users/logan/OneDrive/Documents/AutoProjects/AgentSentinel",
            "default_message": f"{agent_name.capitalize()} Sentinel online."
        }
        logger.warning(f"Unknown agent '{agent_name}' - using generic config")
    
    result = {
        "agent": agent_name,
        "timestamp": datetime.now().isoformat(),
        "success": False,
        "methods_tried": [],
        "sentinel_restarted": False,
        "message_sent": None
    }
    
    logger.info(f"{'='*50}")
    logger.info(f"POKE INITIATED: {agent_name.upper()}")
    logger.info(f"{'='*50}")
    
    # Try activation methods in order
    methods = [
        ("windows_terminal", try_windows_terminal),
        ("powershell", try_powershell_activation),
        ("wsl_direct", try_wsl_direct)
    ]
    
    activated = False
    for method_name, method_func in methods:
        result["methods_tried"].append(method_name)
        if method_func(config):
            activated = True
            result["activation_method"] = method_name
            break
        time.sleep(0.5)
    
    if not activated:
        logger.error(f"All activation methods failed for {agent_name}")
        result["error"] = "All activation methods failed"
        if json_output:
            print(json.dumps(result, indent=2))
        return result
    
    # Send message if activated
    actual_message = message or config["default_message"]
    if send_keys(config, actual_message):
        result["message_sent"] = actual_message
    
    # Restart sentinel if requested
    if restart:
        if restart_sentinel(agent_name, config):
            result["sentinel_restarted"] = True
    
    result["success"] = True
    logger.info(f"POKE SUCCESSFUL: {agent_name.upper()}")
    
    if json_output:
        print(json.dumps(result, indent=2))
    
    return result


# =============================================================================
# CLI INTERFACE
# =============================================================================

def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Poke Agent - Emergency recovery for BCH agents"
    )
    parser.add_argument(
        "--agent", "-a",
        required=True,
        help="Agent name to poke (e.g., clio, opus, gemini)"
    )
    parser.add_argument(
        "--message", "-m",
        help="Custom message to send to the agent"
    )
    parser.add_argument(
        "--restart-sentinel", "-r",
        action="store_true",
        help="Also restart the agent's sentinel process"
    )
    parser.add_argument(
        "--json", "-j",
        action="store_true",
        help="Output results as JSON (for BCH integration)"
    )
    parser.add_argument(
        "--list-agents", "-l",
        action="store_true",
        help="List known agents and exit"
    )
    return parser.parse_args()


def main():
    """CLI entry point."""
    args = parse_args()
    
    if args.list_agents:
        print("Known agents:")
        for name in AGENT_CONFIGS:
            print(f"  - {name}")
        sys.exit(0)
    
    poke_agent(
        agent_name=args.agent,
        message=args.message,
        restart=args.restart_sentinel,
        json_output=args.json
    )


if __name__ == "__main__":
    main()
