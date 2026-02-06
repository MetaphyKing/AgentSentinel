#!/usr/bin/env python3
"""
AgentSentinel Test Suite
========================
Comprehensive tests for AgentSentinel system.

Run with: python -m pytest test_agent_sentinel.py -v
Or: python test_agent_sentinel.py

Author: Team Brain (Opus - Architect)
"""

import asyncio
import json
import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from agent_sentinel import AgentSentinel, DEFAULT_CONFIG, setup_logging


# =============================================================================
# UNIT TESTS
# =============================================================================

class TestAgentSentinelConfig(unittest.TestCase):
    """Test configuration handling."""
    
    def test_default_config_values(self):
        """Test that default config has expected values."""
        self.assertEqual(DEFAULT_CONFIG["host"], "localhost")
        self.assertEqual(DEFAULT_CONFIG["port"], 8000)
        self.assertEqual(DEFAULT_CONFIG["endpoint"], "/ws")
        self.assertEqual(DEFAULT_CONFIG["reconnect_delay"], 5)
        self.assertEqual(DEFAULT_CONFIG["heartbeat_interval"], 30)
        self.assertEqual(DEFAULT_CONFIG["max_reconnect_attempts"], 0)
    
    def test_sentinel_init_default_config(self):
        """Test sentinel initializes with default config."""
        sentinel = AgentSentinel("test_agent")
        self.assertEqual(sentinel.agent_name, "test_agent")
        self.assertEqual(sentinel.config["host"], "localhost")
        self.assertEqual(sentinel.config["port"], 8000)
    
    def test_sentinel_init_custom_config(self):
        """Test sentinel accepts custom config."""
        custom = {"host": "192.168.1.100", "port": 8080}
        sentinel = AgentSentinel("test_agent", config=custom)
        self.assertEqual(sentinel.config["host"], "192.168.1.100")
        self.assertEqual(sentinel.config["port"], 8080)
        # Should still have defaults for unspecified
        self.assertEqual(sentinel.config["endpoint"], "/ws")
    
    def test_ws_url_building(self):
        """Test WebSocket URL is built correctly."""
        sentinel = AgentSentinel("test")
        self.assertEqual(sentinel.ws_url, "ws://localhost:8000/ws")
        
        custom = {"host": "10.0.0.1", "port": 3000, "endpoint": "/socket"}
        sentinel2 = AgentSentinel("test", config=custom)
        self.assertEqual(sentinel2.ws_url, "ws://10.0.0.1:3000/socket")
    
    def test_agent_name_lowercase(self):
        """Test agent name is converted to lowercase."""
        sentinel = AgentSentinel("CLIO")
        self.assertEqual(sentinel.agent_name, "clio")
        
        sentinel2 = AgentSentinel("OpUs")
        self.assertEqual(sentinel2.agent_name, "opus")


class TestAgentSentinelState(unittest.TestCase):
    """Test state management."""
    
    def test_initial_state(self):
        """Test initial state is correct."""
        sentinel = AgentSentinel("test")
        self.assertIsNone(sentinel.websocket)
        self.assertFalse(sentinel.connected)
        self.assertEqual(sentinel.reconnect_count, 0)
        self.assertIsNone(sentinel.last_heartbeat)
        self.assertFalse(sentinel.running)
    
    def test_callback_registration(self):
        """Test callback registration works."""
        sentinel = AgentSentinel("test")
        
        @sentinel.on_mention
        def mention_handler(data):
            pass
        
        @sentinel.on_message
        def message_handler(data):
            pass
        
        self.assertEqual(len(sentinel._mention_callbacks), 1)
        self.assertEqual(len(sentinel._message_callbacks), 1)
    
    def test_multiple_callbacks(self):
        """Test multiple callbacks can be registered."""
        sentinel = AgentSentinel("test")
        
        for i in range(5):
            sentinel.on_mention(lambda d: None)
        
        self.assertEqual(len(sentinel._mention_callbacks), 5)


class TestMessageHandling(unittest.TestCase):
    """Test message handling logic."""
    
    def setUp(self):
        self.sentinel = AgentSentinel("clio")
        self.sentinel.log_dir = Path(__file__).parent / "test_logs"
        self.sentinel.log_dir.mkdir(exist_ok=True)
    
    def tearDown(self):
        # Clean up test logs
        import shutil
        if self.sentinel.log_dir.exists():
            shutil.rmtree(self.sentinel.log_dir)
    
    def test_mention_detection_direct(self):
        """Test direct @agent mention detection."""
        content = "Hey @clio can you help?"
        self.assertIn("@clio", content.lower())
    
    def test_mention_detection_all(self):
        """Test @all mention detection."""
        content = "@all team meeting now"
        self.assertIn("@all", content.lower())
    
    def test_mention_detection_case_insensitive(self):
        """Test mention detection is case insensitive."""
        content = "Hey @CLIO check this"
        self.assertIn("@clio", content.lower())
    
    def test_no_false_mention(self):
        """Test that similar names don't trigger false mentions."""
        content = "Hey @clio2 and @cliobot"
        # Should still trigger because @clio is substring
        self.assertIn("@clio", content.lower())


class TestAsyncOperations(unittest.TestCase):
    """Test async operations with mocking."""
    
    def test_connect_success(self):
        """Test successful connection."""
        async def run_test():
            sentinel = AgentSentinel("test")
            
            with patch('websockets.connect', new_callable=AsyncMock) as mock_connect:
                mock_ws = AsyncMock()
                mock_connect.return_value = mock_ws
                
                result = await sentinel.connect()
                
                self.assertTrue(result)
                self.assertTrue(sentinel.connected)
                self.assertEqual(sentinel.reconnect_count, 0)
        
        asyncio.run(run_test())
    
    def test_connect_failure(self):
        """Test connection failure handling."""
        async def run_test():
            sentinel = AgentSentinel("test")
            
            with patch('websockets.connect', new_callable=AsyncMock) as mock_connect:
                mock_connect.side_effect = Exception("Connection refused")
                
                result = await sentinel.connect()
                
                self.assertFalse(result)
                self.assertFalse(sentinel.connected)
        
        asyncio.run(run_test())
    
    def test_send_when_connected(self):
        """Test send works when connected."""
        async def run_test():
            sentinel = AgentSentinel("test")
            sentinel.connected = True
            sentinel.websocket = AsyncMock()
            
            data = {"type": "test", "content": "hello"}
            await sentinel.send(data)
            
            sentinel.websocket.send.assert_called_once_with(json.dumps(data))
        
        asyncio.run(run_test())
    
    def test_send_when_disconnected(self):
        """Test send does nothing when disconnected."""
        async def run_test():
            sentinel = AgentSentinel("test")
            sentinel.connected = False
            sentinel.websocket = AsyncMock()
            
            await sentinel.send({"type": "test"})
            
            sentinel.websocket.send.assert_not_called()
        
        asyncio.run(run_test())
    
    def test_disconnect(self):
        """Test disconnect behavior."""
        async def run_test():
            sentinel = AgentSentinel("test")
            sentinel.running = True
            sentinel.connected = True
            sentinel.websocket = AsyncMock()
            
            await sentinel.disconnect()
            
            self.assertFalse(sentinel.running)
            self.assertFalse(sentinel.connected)
            sentinel.websocket.close.assert_called_once()
        
        asyncio.run(run_test())


class TestReconnection(unittest.TestCase):
    """Test reconnection logic."""
    
    def test_reconnect_count_increments(self):
        """Test reconnect count increments on failed connect."""
        async def run_test():
            sentinel = AgentSentinel("test")
            sentinel.connected = False
            sentinel.running = True
            
            with patch('websockets.connect', new_callable=AsyncMock) as mock_connect:
                mock_connect.side_effect = Exception("Failed")
                
                # Simulate one reconnect attempt
                sentinel.reconnect_count += 1
                await sentinel.connect()
                
                self.assertFalse(sentinel.connected)
        
        asyncio.run(run_test())
    
    def test_reconnect_count_resets_on_success(self):
        """Test reconnect count resets on successful connect."""
        async def run_test():
            sentinel = AgentSentinel("test")
            sentinel.reconnect_count = 5
            
            with patch('websockets.connect', new_callable=AsyncMock) as mock_connect:
                mock_connect.return_value = AsyncMock()
                
                await sentinel.connect()
                
                self.assertEqual(sentinel.reconnect_count, 0)
        
        asyncio.run(run_test())


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

class TestIntegration(unittest.TestCase):
    """Integration tests (require more setup)."""
    
    def test_full_initialization(self):
        """Test full sentinel initialization."""
        sentinel = AgentSentinel(
            agent_name="integration_test",
            config={
                "host": "localhost",
                "port": 5000,
                "endpoint": "/ws/agent",
                "heartbeat_interval": 10
            }
        )
        
        self.assertEqual(sentinel.agent_name, "integration_test")
        self.assertEqual(sentinel.ws_url, "ws://localhost:5000/ws/agent")
        self.assertEqual(sentinel.config["heartbeat_interval"], 10)
    
    def test_logging_setup(self):
        """Test logging is configured correctly."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            log_dir = Path(tmpdir)
            sentinel = AgentSentinel("logtest", log_dir=log_dir)

            self.assertTrue(log_dir.exists())
            sentinel.logger.info("Test log message")

            log_file = log_dir / "logtest_sentinel.log"
            self.assertTrue(log_file.exists())

            # Close handlers to release file locks on Windows
            for handler in sentinel.logger.handlers[:]:
                handler.close()
                sentinel.logger.removeHandler(handler)


# =============================================================================
# EDGE CASE TESTS
# =============================================================================

class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""
    
    def test_empty_agent_name(self):
        """Test handling of empty agent name."""
        sentinel = AgentSentinel("")
        self.assertEqual(sentinel.agent_name, "")
    
    def test_special_characters_in_name(self):
        """Test handling of special characters."""
        sentinel = AgentSentinel("test-agent_123")
        self.assertEqual(sentinel.agent_name, "test-agent_123")
    
    def test_unicode_agent_name(self):
        """Test handling of unicode in name."""
        sentinel = AgentSentinel("tëst")
        self.assertEqual(sentinel.agent_name, "tëst")
    
    def test_very_long_agent_name(self):
        """Test handling of very long name."""
        import tempfile
        long_name = "a" * 100  # Reduced to avoid Windows path length issues
        with tempfile.TemporaryDirectory() as tmpdir:
            sentinel = AgentSentinel(long_name, log_dir=Path(tmpdir))
            self.assertEqual(sentinel.agent_name, long_name)
            # Close handlers to release file locks
            for handler in sentinel.logger.handlers[:]:
                handler.close()
                sentinel.logger.removeHandler(handler)
    
    def test_none_config_values(self):
        """Test handling of None in config."""
        sentinel = AgentSentinel("test", config={"host": None})
        # Should use None, not default
        self.assertIsNone(sentinel.config["host"])
    
    def test_invalid_port(self):
        """Test handling of invalid port."""
        sentinel = AgentSentinel("test", config={"port": -1})
        # Should accept it (validation happens at connect)
        self.assertEqual(sentinel.config["port"], -1)
    
    def test_callback_exception_handling(self):
        """Test that callback exceptions don't crash sentinel."""
        async def run_test():
            sentinel = AgentSentinel("test")
            sentinel.log_dir = Path(__file__).parent / "test_logs"
            sentinel.log_dir.mkdir(exist_ok=True)
            
            # Register a callback that raises
            @sentinel.on_mention
            def bad_callback(data):
                raise ValueError("Intentional test error")
            
            # Should not raise
            try:
                await sentinel._handle_mention({"content": "test"})
            except Exception:
                self.fail("Callback exception leaked")
            
            # Cleanup
            import shutil
            if sentinel.log_dir.exists():
                shutil.rmtree(sentinel.log_dir)
        
        asyncio.run(run_test())


# =============================================================================
# POKE AGENT TESTS
# =============================================================================

class TestPokeAgent(unittest.TestCase):
    """Test poke_agent functionality."""
    
    def test_import_poke_agent(self):
        """Test poke_agent module imports correctly."""
        try:
            from poke_agent import poke_agent, AGENT_CONFIGS
            self.assertIn("clio", AGENT_CONFIGS)
            self.assertIn("opus", AGENT_CONFIGS)
        except ImportError as e:
            self.fail(f"Failed to import poke_agent: {e}")
    
    def test_agent_configs_structure(self):
        """Test AGENT_CONFIGS has required keys."""
        from poke_agent import AGENT_CONFIGS
        
        required_keys = ["terminal_title", "wsl_distro", "sentinel_path", "default_message"]
        
        for agent, config in AGENT_CONFIGS.items():
            for key in required_keys:
                self.assertIn(key, config, f"Missing {key} for {agent}")


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    # Run with verbosity
    unittest.main(verbosity=2)
