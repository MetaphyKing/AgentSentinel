#!/usr/bin/env python3
"""
Poke CLIO - Emergency Recovery Script for CLIO Agent
=====================================================
Part of AgentSentinel system for Metaphy LLC / Team Brain

Purpose: When CLIO's connection dies (or Claude session expires), this script
         can be called by other BCH agents to bring CLIO back online.

Methods (in order of preference):
1. Windows Terminal CLI (wt.exe) - Most reliable, focuses existing tab
2. PowerShell window activation - Fallback GUI automation
3. WSL direct - Nuclear option, starts fresh WSL terminal

Usage:
    python poke_clio.py                           # Default poke
    python poke_clio.py --message "custom msg"    # Custom message
    python poke_clio.py --restart-sentinel        # Also restart sentinel
    python poke_clio.py --json                    # JSON output for BCH integration

Author: Team Brain (Opus - Architect)
"""

import subprocess
import sys
import json
import argparse
import time
from pathlib import Path
from datetime import datetime

# Configuration
CLIO_TERMINAL_TITLE = "WSL_CLIO"  # Windows Terminal tab title
WSL_DISTRO = "Ubuntu"  # WSL distribution name
DEFAULT_MESSAGE = "I'm checking BCH now - connection restored."
SENTINEL_SCRIPT = Path(__file__).parent / "clio_sentinel.py"

# Log file for poke attempts
LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
POKE_LOG = LOG_DIR / "poke_attempts.log"


def log(message: str, level: str = "INFO"):
    """Log message to file and optionally stdout."""
    timestamp = datetime.now().isoformat()
    log_line = f"{timestamp} | {level} | {message}"
    with open(POKE_LOG, "a") as f:
        f.write(log_line + "\n")
    if not ARGS.json:
        print(f"[{level}] {message}")


def run_powershell(command: str, capture: bool = True) -> tuple[bool, str]:
    """Execute PowerShell command and return (success, output)."""
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=capture,
            text=True,
            timeout=30
        )
        return (result.returncode == 0, result.stdout.strip() if capture else "")
    except subprocess.TimeoutExpired:
        return (False, "Command timed out")
    except Exception as e:
        return (False, str(e))


def method_wt_cli() -> bool:
    """
    Method 1: Use Windows Terminal CLI to focus CLIO tab.
    Most reliable - doesn't depend on GUI automation.
    """
    log("Attempting Windows Terminal CLI method...")
    
    # Try to focus existing CLIO tab
    # wt.exe -w 0 ft --title "CLIO" focuses a tab by title
    success, output = run_powershell(
        f'wt.exe -w 0 focus-tab --title "{CLIO_TERMINAL_TITLE}"'
    )
    
    if success:
        log("[OK] Windows Terminal tab focused via CLI")
        return True
    else:
        log(f"[X] WT CLI failed: {output}", "WARNING")
        return False


def method_powershell_activation() -> bool:
    """
    Method 2: PowerShell window activation with SendKeys.
    Fallback GUI automation approach.
    """
    log("Attempting PowerShell window activation method...")
    
    # Find and activate window containing "CLIO" in title
    ps_script = '''
    Add-Type @"
    using System;
    using System.Runtime.InteropServices;
    public class Window {
        [DllImport("user32.dll")]
        public static extern bool SetForegroundWindow(IntPtr hWnd);
        [DllImport("user32.dll")]
        public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    }
"@
    $processes = Get-Process | Where-Object { $_.MainWindowTitle -like "*CLIO*" }
    if ($processes) {
        $hwnd = $processes[0].MainWindowHandle
        [Window]::ShowWindow($hwnd, 9)  # SW_RESTORE
        [Window]::SetForegroundWindow($hwnd)
        Write-Output "ACTIVATED"
    } else {
        Write-Output "NOT_FOUND"
    }
    '''
    
    success, output = run_powershell(ps_script)
    
    if success and "ACTIVATED" in output:
        log("[OK] Window activated via PowerShell")
        time.sleep(0.5)  # Give window time to come to front
        return True
    else:
        log(f"[X] PowerShell activation failed: {output}", "WARNING")
        return False


def method_wsl_direct() -> bool:
    """
    Method 3: Start fresh WSL terminal with CLIO.
    Nuclear option - use when all else fails.
    """
    log("Attempting WSL direct method (fresh terminal)...")
    
    # Open new Windows Terminal with WSL
    try:
        subprocess.Popen(
            ["wt.exe", "-w", "0", "new-tab", "--title", CLIO_TERMINAL_TITLE, 
             "wsl.exe", "-d", WSL_DISTRO],
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
        )
        log("[OK] New WSL terminal started")
        time.sleep(2)  # Give terminal time to initialize
        return True
    except Exception as e:
        log(f"[X] WSL direct failed: {e}", "ERROR")
        return False


def send_message(message: str) -> bool:
    """Send message to the active window using SendKeys."""
    log(f"Sending message: {message[:50]}...")
    
    # Escape special characters for SendKeys
    escaped_msg = message.replace("{", "{{").replace("}", "}}")
    escaped_msg = escaped_msg.replace("+", "{+}").replace("^", "{^}")
    escaped_msg = escaped_msg.replace("%", "{%}").replace("~", "{~}")
    
    ps_script = f'''
    Add-Type -AssemblyName System.Windows.Forms
    Start-Sleep -Milliseconds 500
    [System.Windows.Forms.SendKeys]::SendWait("{escaped_msg}")
    Start-Sleep -Milliseconds 200
    [System.Windows.Forms.SendKeys]::SendWait("{{ENTER}}")
    '''
    
    success, output = run_powershell(ps_script)
    
    if success:
        log("[OK] Message sent successfully")
        return True
    else:
        log(f"[X] Message send failed: {output}", "ERROR")
        return False


def restart_sentinel() -> bool:
    """Restart the CLIO sentinel script."""
    log("Restarting sentinel...")
    
    if not SENTINEL_SCRIPT.exists():
        log(f"[X] Sentinel script not found: {SENTINEL_SCRIPT}", "ERROR")
        return False
    
    # Send command to start sentinel
    sentinel_cmd = f"python3 {SENTINEL_SCRIPT.as_posix()}"
    return send_message(sentinel_cmd)


def poke_clio(message: str = None, also_restart_sentinel: bool = False) -> dict:
    """
    Main poke function - attempts all methods in order.
    Returns result dict for JSON output.
    """
    result = {
        "success": False,
        "method_used": None,
        "message_sent": False,
        "sentinel_restarted": False,
        "timestamp": datetime.now().isoformat(),
        "errors": []
    }
    
    msg = message or DEFAULT_MESSAGE
    
    log("=" * 50)
    log("POKE CLIO INITIATED")
    log("=" * 50)
    
    # Try methods in order
    methods = [
        ("wt_cli", method_wt_cli),
        ("powershell_activation", method_powershell_activation),
        ("wsl_direct", method_wsl_direct)
    ]
    
    window_focused = False
    for method_name, method_func in methods:
        if method_func():
            result["method_used"] = method_name
            window_focused = True
            break
        else:
            result["errors"].append(f"{method_name} failed")
    
    if not window_focused:
        log("[X] All window focus methods failed", "ERROR")
        result["errors"].append("All focus methods exhausted")
        return result
    
    # Send the message
    time.sleep(0.5)  # Brief pause before typing
    if send_message(msg):
        result["message_sent"] = True
    
    # Optionally restart sentinel
    if also_restart_sentinel:
        time.sleep(1)
        if restart_sentinel():
            result["sentinel_restarted"] = True
    
    result["success"] = window_focused and result["message_sent"]
    
    log("=" * 50)
    log(f"POKE RESULT: {'SUCCESS' if result['success'] else 'PARTIAL/FAILED'}")
    log("=" * 50)
    
    return result


def main():
    global ARGS
    
    parser = argparse.ArgumentParser(
        description="Poke CLIO - Emergency recovery for CLIO agent"
    )
    parser.add_argument(
        "--message", "-m",
        type=str,
        default=DEFAULT_MESSAGE,
        help="Custom message to send to CLIO terminal"
    )
    parser.add_argument(
        "--restart-sentinel", "-r",
        action="store_true",
        help="Also restart the sentinel script"
    )
    parser.add_argument(
        "--json", "-j",
        action="store_true",
        help="Output result as JSON (for BCH integration)"
    )
    parser.add_argument(
        "--method",
        choices=["wt_cli", "powershell", "wsl_direct", "auto"],
        default="auto",
        help="Force specific activation method"
    )
    
    ARGS = parser.parse_args()
    
    result = poke_clio(
        message=ARGS.message,
        also_restart_sentinel=ARGS.restart_sentinel
    )
    
    if ARGS.json:
        print(json.dumps(result, indent=2))
    
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
