#!/usr/bin/env python3
"""
CLIO Sentinel - Self-Healing BCH Connection Monitor
====================================================
Part of AgentSentinel system for Metaphy LLC / Team Brain

Purpose: Maintains persistent connection to BCH, auto-reconnects on drop,
         monitors for @clio mentions, logs all activity.

Usage (in CLIO's WSL terminal):
    python3 clio_sentinel.py

Author: Team Brain (Opus - Architect)
"""

import asyncio
import websockets
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

# Configuration
BCH_HOST = "localhost"
BCH_PORT = 8000  # BCH WebSocket port
BCH_WS_ENDPOINT = f"ws://{BCH_HOST}:{BCH_PORT}/ws"

AGENT_NAME = "clio"
RECONNECT_DELAY = 5  # seconds between reconnect attempts
HEARTBEAT_INTERVAL = 30  # seconds between heartbeats
MAX_RECONNECT_ATTEMPTS = 0  # 0 = infinite

# Logging setup
LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / f"{AGENT_NAME}_sentinel.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class CLIOSentinel:
    """Self-healing connection monitor for CLIO agent."""
    
    def __init__(self):
        self.websocket = None
        self.connected = False
        self.reconnect_count = 0
        self.last_heartbeat = None
        self.mention_callbacks = []
        
    async def connect(self) -> bool:
        """Establish WebSocket connection to BCH."""
        try:
            logger.info(f"Attempting connection to {BCH_WS_ENDPOINT}...")
            self.websocket = await websockets.connect(
                BCH_WS_ENDPOINT,
                ping_interval=20,
                ping_timeout=10
            )
            self.connected = True
            self.reconnect_count = 0
            logger.info("Connected to BCH successfully")
            
            # Register as CLIO agent
            await self.register_agent()
            return True
            
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            self.connected = False
            return False
    
    async def register_agent(self):
        """Register this sentinel as CLIO with BCH."""
        registration = {
            "type": "agent_register",
            "agent": AGENT_NAME,
            "timestamp": datetime.now().isoformat(),
            "capabilities": ["sentinel", "auto_reconnect"]
        }
        await self.send(registration)
        logger.info(f"Registered as {AGENT_NAME} sentinel")
    
    async def send(self, data: dict):
        """Send message to BCH."""
        if self.websocket and self.connected:
            await self.websocket.send(json.dumps(data))
    
    async def heartbeat(self):
        """Send periodic heartbeat to maintain connection."""
        while True:
            await asyncio.sleep(HEARTBEAT_INTERVAL)
            if self.connected:
                try:
                    heartbeat_msg = {
                        "type": "heartbeat",
                        "agent": AGENT_NAME,
                        "timestamp": datetime.now().isoformat()
                    }
                    await self.send(heartbeat_msg)
                    self.last_heartbeat = datetime.now()
                    logger.debug(f"Heartbeat sent")
                except Exception as e:
                    logger.warning(f"Heartbeat failed: {e}")
                    self.connected = False
    
    async def listen(self):
        """Listen for incoming messages from BCH."""
        try:
            async for message in self.websocket:
                await self.handle_message(message)
        except websockets.ConnectionClosed as e:
            logger.warning(f"Connection closed: {e}")
            self.connected = False
        except Exception as e:
            logger.error(f"Listen error: {e}")
            self.connected = False
    
    async def handle_message(self, raw_message: str):
        """Process incoming BCH message."""
        try:
            data = json.loads(raw_message)
            msg_type = data.get("type", "unknown")
            
            # Check for @clio mentions
            content = data.get("content", "").lower()
            if f"@{AGENT_NAME}" in content or "@all" in content:
                logger.info(f"MENTION DETECTED: {content[:100]}...")
                await self.handle_mention(data)
            
            # Log other message types
            if msg_type == "heartbeat_ack":
                logger.debug("Heartbeat acknowledged")
            elif msg_type == "broadcast":
                logger.info(f"Broadcast: {content[:50]}...")
                
        except json.JSONDecodeError:
            logger.warning(f"Non-JSON message: {raw_message[:100]}")
        except Exception as e:
            logger.error(f"Message handling error: {e}")
    
    async def handle_mention(self, data: dict):
        """Handle @clio mention - this is where we'd trigger response."""
        # Log the mention for now
        mention_log = LOG_DIR / "mentions.log"
        with open(mention_log, "a") as f:
            f.write(f"{datetime.now().isoformat()} | {json.dumps(data)}\n")
        
        # Future: trigger actual response mechanism
        # For now, this ensures we're monitoring successfully
        logger.info("Mention logged for processing")
    
    async def reconnect_loop(self):
        """Continuously attempt reconnection when disconnected."""
        while True:
            if not self.connected:
                self.reconnect_count += 1
                
                if MAX_RECONNECT_ATTEMPTS > 0 and self.reconnect_count > MAX_RECONNECT_ATTEMPTS:
                    logger.critical(f"Max reconnect attempts ({MAX_RECONNECT_ATTEMPTS}) exceeded. Exiting.")
                    sys.exit(1)
                
                logger.info(f"Reconnection attempt {self.reconnect_count}...")
                await asyncio.sleep(RECONNECT_DELAY)
                
                if await self.connect():
                    # Restart listener after reconnect
                    asyncio.create_task(self.listen())
            
            await asyncio.sleep(1)
    
    async def run(self):
        """Main sentinel loop."""
        logger.info("=" * 50)
        logger.info(f"CLIO SENTINEL STARTING")
        logger.info(f"Target: {BCH_WS_ENDPOINT}")
        logger.info(f"Heartbeat interval: {HEARTBEAT_INTERVAL}s")
        logger.info(f"Reconnect delay: {RECONNECT_DELAY}s")
        logger.info("=" * 50)
        
        # Initial connection
        if await self.connect():
            # Start all concurrent tasks
            await asyncio.gather(
                self.listen(),
                self.heartbeat(),
                self.reconnect_loop()
            )
        else:
            # Start reconnect loop if initial connection fails
            await self.reconnect_loop()


async def main():
    sentinel = CLIOSentinel()
    try:
        await sentinel.run()
    except KeyboardInterrupt:
        logger.info("Sentinel stopped by user")
    except Exception as e:
        logger.critical(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
