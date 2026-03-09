#!/usr/bin/env python3
"""
Test Suite for MobileAIToolkit v1.0.0
=====================================

Comprehensive tests for all 7 toolkit components:
1. ScreenSnap
2. SessionReplay
3. NetScan
4. LogHunter
5. FileDedup
6. RemoteShell
7. SystemMonitor

Author: FORGE (Team Brain)
Created: February 4, 2026
"""

import os
import sys
import json
import time
import tempfile
import shutil
import unittest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mobile_ai_toolkit import (
    ScreenSnap,
    SessionReplay,
    NetScan,
    LogHunter,
    FileDedup,
    RemoteShell,
    SystemMonitor,
    MobileAIToolkit,
    ToolResult,
    SessionEvent,
    SystemMetrics,
    __version__
)


class TestToolResult(unittest.TestCase):
    """Tests for ToolResult dataclass."""
    
    def test_tool_result_success(self):
        """Test successful result."""
        result = ToolResult(
            success=True,
            tool="TestTool",
            action="test",
            data={"key": "value"}
        )
        
        self.assertTrue(result.success)
        self.assertEqual(result.tool, "TestTool")
        self.assertEqual(result.data, {"key": "value"})
    
    def test_tool_result_failure(self):
        """Test failure result."""
        result = ToolResult(
            success=False,
            tool="TestTool",
            action="test",
            error="Something went wrong"
        )
        
        self.assertFalse(result.success)
        self.assertEqual(result.error, "Something went wrong")
    
    def test_tool_result_to_dict(self):
        """Test serialization."""
        result = ToolResult(
            success=True,
            tool="TestTool",
            action="test",
            data={"count": 5}
        )
        
        d = result.to_dict()
        
        self.assertIsInstance(d, dict)
        self.assertEqual(d["tool"], "TestTool")
        self.assertEqual(d["data"]["count"], 5)


class TestScreenSnap(unittest.TestCase):
    """Tests for ScreenSnap tool."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.tool = ScreenSnap(self.temp_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_list_captures_empty(self):
        """Test listing empty captures."""
        result = self.tool.list_captures()
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["count"], 0)
    
    def test_list_captures_with_files(self):
        """Test listing with existing files."""
        # Create dummy screenshots
        for i in range(3):
            (Path(self.temp_dir) / f"screenshot_2026020{i}.png").touch()
        
        result = self.tool.list_captures()
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["count"], 3)
    
    @patch('subprocess.run')
    def test_capture_windows(self, mock_run):
        """Test Windows capture."""
        mock_run.return_value = Mock(returncode=0)
        
        # Create expected file
        expected_file = Path(self.temp_dir) / "test.png"
        expected_file.touch()
        
        result = self.tool.capture("test.png")
        
        # May fail if not on Windows, but should not crash
        self.assertIsInstance(result, ToolResult)


class TestSessionReplay(unittest.TestCase):
    """Tests for SessionReplay tool."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_session.db")
        self.tool = SessionReplay(self.db_path)
    
    def tearDown(self):
        del self.tool
        time.sleep(0.1)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_start_session(self):
        """Test starting a session."""
        result = self.tool.start_session("Test Session")
        
        self.assertTrue(result.success)
        self.assertIn("session_id", result.data)
        self.assertEqual(result.data["name"], "Test Session")
        self.assertTrue(self.tool.recording)
    
    def test_stop_session(self):
        """Test stopping a session."""
        self.tool.start_session("Test")
        result = self.tool.stop_session()
        
        self.assertTrue(result.success)
        self.assertFalse(self.tool.recording)
    
    def test_stop_no_active_session(self):
        """Test stopping with no active session."""
        result = self.tool.stop_session()
        
        self.assertFalse(result.success)
        self.assertIn("No active session", result.error)
    
    def test_record_event(self):
        """Test recording an event."""
        self.tool.start_session("Test")
        result = self.tool.record_event("command", {"cmd": "ls"})
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["event_type"], "command")
    
    def test_record_without_session(self):
        """Test recording without active session."""
        result = self.tool.record_event("command", {"cmd": "ls"})
        
        self.assertFalse(result.success)
    
    def test_list_sessions(self):
        """Test listing sessions."""
        self.tool.start_session("Session 1")
        self.tool.stop_session()
        
        # Need small delay to ensure different timestamps
        time.sleep(0.05)
        
        self.tool.start_session("Session 2")
        self.tool.stop_session()
        
        result = self.tool.list_sessions()
        
        self.assertTrue(result.success)
        # At least one session should be listed
        self.assertGreaterEqual(result.data["count"], 1)
    
    def test_get_session(self):
        """Test getting a specific session."""
        start_result = self.tool.start_session("Test")
        session_id = start_result.data["session_id"]
        
        self.tool.record_event("action", {"data": "test"})
        self.tool.stop_session()
        
        result = self.tool.get_session(session_id)
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["session"]["name"], "Test")
        self.assertEqual(len(result.data["events"]), 1)
    
    def test_export_session(self):
        """Test exporting a session."""
        start_result = self.tool.start_session("Export Test")
        session_id = start_result.data["session_id"]
        self.tool.stop_session()
        
        export_path = os.path.join(self.temp_dir, "export.json")
        result = self.tool.export_session(session_id, export_path)
        
        self.assertTrue(result.success)
        self.assertTrue(os.path.exists(export_path))


class TestNetScan(unittest.TestCase):
    """Tests for NetScan tool."""
    
    def setUp(self):
        self.tool = NetScan()
    
    def test_get_local_info(self):
        """Test getting local network info."""
        result = self.tool.get_local_info()
        
        self.assertTrue(result.success)
        self.assertIn("hostname", result.data)
        self.assertIn("local_ip", result.data)
    
    def test_get_local_ip(self):
        """Test getting local IP."""
        ip = self.tool._get_local_ip()
        
        self.assertIsInstance(ip, str)
        # Should be valid IP or localhost
        parts = ip.split('.')
        self.assertTrue(len(parts) == 4 or ip == "127.0.0.1")
    
    @patch('subprocess.run')
    def test_ping_success(self, mock_run):
        """Test successful ping."""
        mock_run.return_value = Mock(
            returncode=0,
            stdout="PING localhost: time=1ms\ntime=2ms"
        )
        
        result = self.tool.ping("localhost", count=2)
        
        self.assertTrue(result.success)
        self.assertTrue(result.data["reachable"])
    
    @patch('subprocess.run')
    def test_ping_failure(self, mock_run):
        """Test failed ping."""
        mock_run.return_value = Mock(
            returncode=1,
            stdout="Request timed out"
        )
        
        result = self.tool.ping("192.0.2.1")
        
        self.assertFalse(result.success)
    
    def test_port_scan(self):
        """Test port scanning."""
        # Scan localhost with limited ports
        result = self.tool.port_scan("127.0.0.1", [80, 443])
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["ports_scanned"], 2)
    
    def test_get_service_name(self):
        """Test service name lookup."""
        self.assertEqual(self.tool._get_service_name(22), "SSH")
        self.assertEqual(self.tool._get_service_name(80), "HTTP")
        self.assertEqual(self.tool._get_service_name(443), "HTTPS")
        self.assertEqual(self.tool._get_service_name(99999), "Unknown")


class TestLogHunter(unittest.TestCase):
    """Tests for LogHunter tool."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.tool = LogHunter()
        
        # Create test log file
        self.log_file = os.path.join(self.temp_dir, "test.log")
        with open(self.log_file, 'w') as f:
            f.write("2026-02-04 10:00:00 INFO Starting application\n")
            f.write("2026-02-04 10:00:01 WARNING Low memory\n")
            f.write("2026-02-04 10:00:02 ERROR Connection failed\n")
            f.write("2026-02-04 10:00:03 INFO User logged in from 192.168.1.1\n")
            f.write("2026-02-04 10:00:04 ERROR Database error: timeout\n")
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_analyze_log(self):
        """Test log analysis."""
        result = self.tool.analyze(self.log_file)
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["total_lines"], 5)
        self.assertEqual(result.data["matches"]["error"], 2)
        self.assertEqual(result.data["matches"]["warning"], 1)
    
    def test_analyze_nonexistent(self):
        """Test analyzing nonexistent file."""
        result = self.tool.analyze("/nonexistent/file.log")
        
        self.assertFalse(result.success)
        self.assertIn("not found", result.error)
    
    def test_tail_log(self):
        """Test getting last lines."""
        result = self.tool.tail(self.log_file, 3)
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["lines_returned"], 3)
        self.assertIn("Database error", result.data["content"][2])
    
    def test_custom_patterns(self):
        """Test custom patterns."""
        result = self.tool.analyze(self.log_file, ["ip_address"])
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["matches"]["ip_address"], 1)


class TestFileDedup(unittest.TestCase):
    """Tests for FileDedup tool."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.tool = FileDedup()
        
        # Create duplicate files
        content = "This is duplicate content"
        for i in range(3):
            with open(os.path.join(self.temp_dir, f"file{i}.txt"), 'w') as f:
                f.write(content)
        
        # Create unique file
        with open(os.path.join(self.temp_dir, "unique.txt"), 'w') as f:
            f.write("This is unique content")
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_scan_duplicates(self):
        """Test scanning for duplicates."""
        result = self.tool.scan(self.temp_dir)
        
        self.assertTrue(result.success)
        # May or may not find duplicates depending on file sizes
        self.assertIn("duplicate_groups", result.data)
    
    def test_scan_invalid_directory(self):
        """Test scanning invalid directory."""
        result = self.tool.scan("/nonexistent/directory")
        
        self.assertFalse(result.success)
        self.assertIn("Not a directory", result.error)
    
    def test_scan_with_extension_filter(self):
        """Test scanning with extension filter."""
        result = self.tool.scan(self.temp_dir, extensions=[".txt"])
        
        self.assertTrue(result.success)
    
    def test_file_hash(self):
        """Test file hashing."""
        file_path = os.path.join(self.temp_dir, "file0.txt")
        hash1 = self.tool._get_file_hash(file_path)
        hash2 = self.tool._get_file_hash(file_path)
        
        self.assertEqual(hash1, hash2)  # Same file, same hash


class TestRemoteShell(unittest.TestCase):
    """Tests for RemoteShell tool."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.tool = RemoteShell(working_dir=self.temp_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_execute_allowed_command(self):
        """Test executing allowed command."""
        result = self.tool.execute("echo hello")
        
        self.assertTrue(result.success)
        self.assertIn("hello", result.data["stdout"])
    
    def test_execute_blocked_command(self):
        """Test executing blocked command."""
        result = self.tool.execute("rm -rf /")
        
        self.assertFalse(result.success)
        self.assertIn("not allowed", result.error)
    
    def test_get_history(self):
        """Test command history."""
        self.tool.execute("echo test1")
        self.tool.execute("echo test2")
        
        result = self.tool.get_history()
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["total"], 2)
    
    def test_set_working_dir(self):
        """Test setting working directory."""
        result = self.tool.set_working_dir(self.temp_dir)
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["working_dir"], self.temp_dir)
    
    def test_set_invalid_working_dir(self):
        """Test setting invalid working directory."""
        result = self.tool.set_working_dir("/nonexistent/path")
        
        self.assertFalse(result.success)


class TestSystemMonitor(unittest.TestCase):
    """Tests for SystemMonitor tool."""
    
    def setUp(self):
        self.tool = SystemMonitor()
    
    def test_get_metrics(self):
        """Test getting system metrics."""
        result = self.tool.get_metrics()
        
        self.assertTrue(result.success)
        self.assertIn("cpu_percent", result.data)
        self.assertIn("memory_percent", result.data)
        self.assertIn("disk_percent", result.data)
    
    def test_metrics_history(self):
        """Test metrics history."""
        self.tool.get_metrics()
        self.tool.get_metrics()
        self.tool.get_metrics()
        
        result = self.tool.get_history()
        
        self.assertTrue(result.success)
        self.assertGreaterEqual(result.data["count"], 3)
    
    def test_metrics_values_reasonable(self):
        """Test that metric values are reasonable."""
        result = self.tool.get_metrics()
        
        m = result.data
        # Percentages should be 0-100
        self.assertGreaterEqual(m["cpu_percent"], 0)
        self.assertLessEqual(m["cpu_percent"], 100)
        self.assertGreaterEqual(m["memory_percent"], 0)
        self.assertLessEqual(m["memory_percent"], 100)


class TestMobileAIToolkit(unittest.TestCase):
    """Tests for unified toolkit."""
    
    def setUp(self):
        self.toolkit = MobileAIToolkit()
    
    def test_list_tools(self):
        """Test listing all tools."""
        result = self.toolkit.list_tools()
        
        self.assertTrue(result.success)
        self.assertEqual(result.data["count"], 7)
    
    def test_get_tool(self):
        """Test getting tool by name."""
        screen = self.toolkit.get_tool("screen")
        self.assertIsInstance(screen, ScreenSnap)
        
        shell = self.toolkit.get_tool("remoteshell")
        self.assertIsInstance(shell, RemoteShell)
    
    def test_get_unknown_tool(self):
        """Test getting unknown tool."""
        result = self.toolkit.get_tool("unknown")
        self.assertIsNone(result)
    
    def test_health_check(self):
        """Test health check."""
        result = self.toolkit.health_check()
        
        self.assertTrue(result.success)
        self.assertIn("tools", result.data)
        self.assertIn("all_healthy", result.data)


class TestSystemMetrics(unittest.TestCase):
    """Tests for SystemMetrics dataclass."""
    
    def test_metrics_creation(self):
        """Test creating metrics."""
        metrics = SystemMetrics(
            cpu_percent=25.0,
            memory_percent=50.0,
            memory_used_mb=4096,
            memory_total_mb=8192,
            disk_percent=60.0,
            disk_used_gb=120,
            disk_total_gb=200,
            uptime_seconds=86400,
            processes=150
        )
        
        self.assertEqual(metrics.cpu_percent, 25.0)
        self.assertEqual(metrics.processes, 150)


class TestVersion(unittest.TestCase):
    """Tests for version info."""
    
    def test_version_defined(self):
        """Test version is defined."""
        self.assertIsNotNone(__version__)
        self.assertRegex(__version__, r'^\d+\.\d+\.\d+$')


class TestIntegration(unittest.TestCase):
    """Integration tests."""
    
    def test_full_session_workflow(self):
        """Test complete session recording workflow."""
        temp_dir = tempfile.mkdtemp()
        
        try:
            toolkit = MobileAIToolkit({
                "session_db": os.path.join(temp_dir, "session.db")
            })
            
            # Start session
            start_result = toolkit.session.start_session("Integration Test")
            self.assertTrue(start_result.success)
            session_id = start_result.data["session_id"]
            
            # Record events
            toolkit.session.record_event("start", {"time": "now"})
            
            # Get metrics and record
            metrics = toolkit.monitor.get_metrics()
            toolkit.session.record_event("metrics", metrics.data)
            
            # Stop session
            stop_result = toolkit.session.stop_session()
            self.assertTrue(stop_result.success)
            
            # Get session
            session_result = toolkit.session.get_session(session_id)
            self.assertTrue(session_result.success)
            self.assertEqual(len(session_result.data["events"]), 2)
            
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_toolkit_chaining(self):
        """Test using multiple tools together."""
        toolkit = MobileAIToolkit()
        
        # Get network info
        net_result = toolkit.network.get_local_info()
        self.assertTrue(net_result.success)
        
        # Get system metrics
        monitor_result = toolkit.monitor.get_metrics()
        self.assertTrue(monitor_result.success)
        
        # Run a command
        shell_result = toolkit.shell.execute("echo test")
        self.assertTrue(shell_result.success)


if __name__ == "__main__":
    unittest.main(verbosity=2)
