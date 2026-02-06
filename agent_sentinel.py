#!/usr/bin/env python3
"""
AgentSentinel - Generic Self-Healing BCH Connection Monitor
============================================================
Part of AgentSentinel system for Metaphy LLC / Team Brain

Purpose: Base class for maintaining persistent WebSocket connections to BCH,
         with auto-reconnect, heartbeat monitoring, and mention detection.

Usage:
    # Direct usage with config
    python agent_sentinel.py --agent opus --port 5000 --endpoint /ws/agent
    
    # Or subclass for agent-specific behavior
    from agent_sentinel import AgentSentinel
    
    class MySentinel(AgentSentinel):
        async def on_mention(self, data):
            # Custom mention handling
            pass

Author: Team Brain (Opus - Architect)
Version: 2.0.0
"""

import asyncio
import websockets
import json
import logging
import sys
import argparse
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable, List, Dict, Any
from abc import ABC, abstractmethod


# =============================================================================
# CONFIGURATION DEFAULTS
# =============================================================================

DEFAULT_CONFIG = {
    "host": "localhost",
    "port": 8000,
    "endpoint": "/ws",  # Configurable endpoint
    "reconnect_delay": 5,
    "heartbeat_interval": 30,
    "max_reconnect_attempts": 0,  # 0 = infinite
    "ping_interval": 20,
    "ping_timeout": 10,
}


# =============================================================================
# LOGGING SETUP
# =============================================================================

def setup_logging(agent_name: str, log_dir: Path) -> logging.Logger:
    """Configure logging for the sentinel."""
    log_dir.mkdir(exist_ok=True)
    
    logger = logging.getLogger(f"{agent_name}_sentinel")
    logger.setLevel(logging.INFO)
    
    # Clear existing handlers
    logger.handlers = []
    
    # File handler
    file_handler = logging.FileHandler(log_dir / f"{agent_name}_sentinel.log")
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)s | %(message)s'
    ))
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)s | %(message)s'
    ))
    logger.addHandler(console_handler)
    
    return logger


# =============================================================================
# AGENT SENTINEL BASE CLASS
# =============================================================================

class AgentSentinel:
    """
    Generic self-healing connection monitor for BCH agents.
    
    Can be used directly with configuration or subclassed for custom behavior.
    
    Attributes:
        agent_name: Identifier for this agent (e.g., 'clio', 'opus')
        config: Configuration dictionary
        websocket: Active WebSocket connection
        connected: Current connection status
        reconnect_count: Number of reconnection attempts
        last_heartbeat: Timestamp of last successful heartbeat
    """
    
    def __init__(
        self,
        agent_name: str,
        config: Optional[Dict[str, Any]] = None,
        log_dir: Optional[Path] = None
    ):
        """
        Initialize the sentinel.
        
        Args:
            agent_name: Identifier for this agent
            config: Optional configuration overrides
            log_dir: Optional custom log directory
        """
        self.agent_name = agent_name.lower()
        self.config = {**DEFAULT_CONFIG, **(config or {})}
        
        # Build WebSocket URL
        self.ws_url = self._build_ws_url()
        
        # Connection state
        self.websocket: Optional[websockets.WebSocketClientProtocol] = None
        self.connected = False
        self.reconnect_count = 0
        self.last_heartbeat: Optional[datetime] = None
        self.running = False
        
        # Callbacks
        self._mention_callbacks: List[Callable] = []
        self._message_callbacks: List[Callable] = []
        
        # Logging
        self.log_dir = log_dir or Path(__file__).parent / "logs"
        self.logger = setup_logging(self.agent_name, self.log_dir)
    
    def _build_ws_url(self) -> str:
        """Build WebSocket URL from config."""
        host = self.config["host"]
        port = self.config["port"]
        endpoint = self.config["endpoint"]
        return f"ws://{host}:{port}{endpoint}"
    
    # -------------------------------------------------------------------------
    # Callback Registration
    # -------------------------------------------------------------------------
    
    def on_mention(self, callback: Callable):
        """Register a callback for @mentions."""
        self._mention_callbacks.append(callback)
        return callback  # Allow use as decorator
    
    def on_message(self, callback: Callable):
        """Register a callback for all messages."""
        self._message_callbacks.append(callback)
        return callback
    
    # -------------------------------------------------------------------------
    # Connection Management
    # -------------------------------------------------------------------------
    
    async def connect(self) -> bool:
        """Establish WebSocket connection to BCH."""
        try:
            self.logger.info(f"Connecting to {self.ws_url}...")
            self.websocket = await websockets.connect(
                self.ws_url,
                ping_interval=self.config["ping_interval"],
                ping_timeout=self.config["ping_timeout"]
            )
            self.connected = True
            self.reconnect_count = 0
            self.logger.info("Connected to BCH successfully")
            
            # Register agent
            await self._register_agent()
            return True
            
        except Exception as e:
            self.logger.error(f"Connection failed: {e}")
            self.connected = False
            return False
    
    async def disconnect(self):
        """Gracefully disconnect from BCH."""
        self.running = False
        if self.websocket:
            try:
                await self.websocket.close()
            except Exception as e:
                self.logger.warning(f"Error during disconnect: {e}")
        self.connected = False
        self.logger.info("Disconnected from BCH")
    
    async def _register_agent(self):
        """Register this sentinel with BCH."""
        registration = {
            "type": "agent_register",
            "agent": self.agent_name,
            "timestamp": datetime.now().isoformat(),
            "capabilities": ["sentinel", "auto_reconnect", "heartbeat"]
        }
        await self.send(registration)
        self.logger.info(f"Registered as {self.agent_name} sentinel")
    
    # -------------------------------------------------------------------------
    # Message Handling
    # -------------------------------------------------------------------------
    
    async def send(self, data: Dict[str, Any]):
        """Send message to BCH."""
        if self.websocket and self.connected:
            try:
                await self.websocket.send(json.dumps(data))
            except Exception as e:
                self.logger.error(f"Send failed: {e}")
                self.connected = False
    
    async def _listen(self):
        """Listen for incoming messages from BCH."""
        try:
            async for message in self.websocket:
                await self._handle_message(message)
        except websockets.ConnectionClosed as e:
            self.logger.warning(f"Connection closed: {e}")
            self.connected = False
        except Exception as e:
            self.logger.error(f"Listen error: {e}")
            self.connected = False
    
    async def _handle_message(self, raw_message: str):
        """Process incoming BCH message."""
        try:
            data = json.loads(raw_message)
            msg_type = data.get("type", "unknown")
            
            # Fire message callbacks
            for callback in self._message_callbacks:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(data)
                    else:
                        callback(data)
                except Exception as e:
                    self.logger.error(f"Message callback error: {e}")
            
            # Check for mentions
            content = data.get("content", "").lower()
            if f"@{self.agent_name}" in content or "@all" in content:
                self.logger.info(f"MENTION DETECTED: {content[:100]}...")
                await self._handle_mention(data)
            
            # Handle system messages
            if msg_type == "heartbeat_ack":
                self.logger.debug("Heartbeat acknowledged")
            elif msg_type == "broadcast":
                self.logger.info(f"Broadcast: {content[:50]}...")
                
        except json.JSONDecodeError:
            self.logger.warning(f"Non-JSON message: {raw_message[:100]}")
        except Exception as e:
            self.logger.error(f"Message handling error: {e}")
    
    async def _handle_mention(self, data: Dict[str, Any]):
        """Handle @agent mention."""
        # Log the mention
        mention_log = self.log_dir / "mentions.log"
        with open(mention_log, "a") as f:
            f.write(f"{datetime.now().isoformat()} | {json.dumps(data)}\n")
        
        # Fire mention callbacks
        for callback in self._mention_callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(data)
                else:
                    callback(data)
            except Exception as e:
                self.logger.error(f"Mention callback error: {e}")
        
        self.logger.info("Mention logged and processed")
    
    # -------------------------------------------------------------------------
    # Heartbeat & Reconnection
    # -------------------------------------------------------------------------
    
    async def _heartbeat_loop(self):
        """Send periodic heartbeat to maintain connection."""
        while self.running:
            await asyncio.sleep(self.config["heartbeat_interval"])
            if self.connected:
                try:
                    heartbeat_msg = {
                        "type": "heartbeat",
                        "agent": self.agent_name,
                        "timestamp": datetime.now().isoformat()
                    }
                    await self.send(heartbeat_msg)
                    self.last_heartbeat = datetime.now()
                    self.logger.debug("Heartbeat sent")
                except Exception as e:
                    self.logger.warning(f"Heartbeat failed: {e}")
                    self.connected = False
    
    async def _reconnect_loop(self):
        """Continuously attempt reconnection when disconnected."""
        while self.running:
            if not self.connected:
                self.reconnect_count += 1
                max_attempts = self.config["max_reconnect_attempts"]
                
                if max_attempts > 0 and self.reconnect_count > max_attempts:
                    self.logger.critical(
                        f"Max reconnect attempts ({max_attempts}) exceeded. Exiting."
                    )
                    self.running = False
                    break
                
                self.logger.info(f"Reconnection attempt {self.reconnect_count}...")
                await asyncio.sleep(self.config["reconnect_delay"])
                
                if await self.connect():
                    asyncio.create_task(self._listen())
            
            await asyncio.sleep(1)
    
    # -------------------------------------------------------------------------
    # Main Run Loop
    # -------------------------------------------------------------------------
    
    async def run(self):
        """Main sentinel loop."""
        self.running = True
        
        self.logger.info("=" * 60)
        self.logger.info(f"{self.agent_name.upper()} SENTINEL STARTING")
        self.logger.info(f"Target: {self.ws_url}")
        self.logger.info(f"Heartbeat interval: {self.config['heartbeat_interval']}s")
        self.logger.info(f"Reconnect delay: {self.config['reconnect_delay']}s")
        self.logger.info("=" * 60)
        
        # Initial connection
        if await self.connect():
            await asyncio.gather(
                self._listen(),
                self._heartbeat_loop(),
                self._reconnect_loop()
            )
        else:
            # Start reconnect loop if initial connection fails
            await asyncio.gather(
                self._heartbeat_loop(),
                self._reconnect_loop()
            )
    
    def start(self):
        """Synchronous entry point to start the sentinel."""
        try:
            asyncio.run(self.run())
        except KeyboardInterrupt:
            self.logger.info("Sentinel stopped by user")
        except Exception as e:
            self.logger.critical(f"Fatal error: {e}")
            raise


# =============================================================================
# CLI INTERFACE
# =============================================================================

def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="AgentSentinel - Self-healing BCH connection monitor"
    )
    parser.add_argument(
        "--agent", "-a",
        required=True,
        help="Agent name (e.g., clio, opus, gemini)"
    )
    parser.add_argument(
        "--host", "-H",
        default=DEFAULT_CONFIG["host"],
        help=f"BCH host (default: {DEFAULT_CONFIG['host']})"
    )
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=DEFAULT_CONFIG["port"],
        help=f"BCH port (default: {DEFAULT_CONFIG['port']})"
    )
    parser.add_argument(
        "--endpoint", "-e",
        default=DEFAULT_CONFIG["endpoint"],
        help=f"WebSocket endpoint (default: {DEFAULT_CONFIG['endpoint']})"
    )
    parser.add_argument(
        "--heartbeat", "-b",
        type=int,
        default=DEFAULT_CONFIG["heartbeat_interval"],
        help=f"Heartbeat interval in seconds (default: {DEFAULT_CONFIG['heartbeat_interval']})"
    )
    parser.add_argument(
        "--reconnect-delay", "-r",
        type=int,
        default=DEFAULT_CONFIG["reconnect_delay"],
        help=f"Reconnect delay in seconds (default: {DEFAULT_CONFIG['reconnect_delay']})"
    )
    parser.add_argument(
        "--max-reconnects", "-m",
        type=int,
        default=DEFAULT_CONFIG["max_reconnect_attempts"],
        help="Max reconnect attempts (0 = infinite)"
    )
    return parser.parse_args()


def main():
    """CLI entry point."""
    args = parse_args()
    
    config = {
        "host": args.host,
        "port": args.port,
        "endpoint": args.endpoint,
        "heartbeat_interval": args.heartbeat,
        "reconnect_delay": args.reconnect_delay,
        "max_reconnect_attempts": args.max_reconnects,
    }
    
    sentinel = AgentSentinel(agent_name=args.agent, config=config)
    sentinel.start()


if __name__ == "__main__":
    main()
