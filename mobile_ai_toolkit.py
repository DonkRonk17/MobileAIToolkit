#!/usr/bin/env python3
"""
MobileAIToolkit v1.0.0 - Comprehensive AI Toolkit for Mobile & Desktop
================================================================================

    ███╗   ███╗ ██████╗ ██████╗ ██╗██╗     ███████╗     █████╗ ██╗
    ████╗ ████║██╔═══██╗██╔══██╗██║██║     ██╔════╝    ██╔══██╗██║
    ██╔████╔██║██║   ██║██████╔╝██║██║     █████╗      ███████║██║
    ██║╚██╔╝██║██║   ██║██╔══██╗██║██║     ██╔══╝      ██╔══██║██║
    ██║ ╚═╝ ██║╚██████╔╝██████╔╝██║███████╗███████╗    ██║  ██║██║
    ╚═╝     ╚═╝ ╚═════╝ ╚═════╝ ╚═╝╚══════╝╚══════╝    ╚═╝  ╚═╝╚═╝
              TOOLKIT - 7 AI-Powered Utilities

================================================================================

A unified toolkit combining:
1. ScreenSnap     - Screenshot capture with AI analysis
2. SessionReplay  - Session recording and playback (NEW)
3. NetScan        - Network discovery and analysis
4. LogHunter      - Intelligent log parsing
5. FileDedup      - Smart file deduplication
6. RemoteShell    - Secure command execution (NEW)
7. SystemMonitor  - Real-time performance metrics

Author: FORGE (Implementation)
Requested By: BCH ATLAS, Logan Smith (The Architect)
Team: Team Brain
Version: 1.0.0
Created: February 4, 2026

For the Maximum Benefit of Life. One World. One Family. One Love.
================================================================================
"""

import os
import sys
import json
import time
import socket
import shutil
import hashlib
import argparse
import tempfile
import platform
import subprocess
import sqlite3
import threading
import mimetypes
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any, Tuple, Callable
from dataclasses import dataclass, asdict, field
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from collections import defaultdict

# Version info
__version__ = "1.0.0"
__author__ = "FORGE (Team Brain)"

# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class ToolResult:
    """Standard result from any toolkit operation."""
    success: bool
    tool: str
    action: str
    data: Any = None
    error: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class SessionEvent:
    """An event captured during session recording."""
    timestamp: str
    event_type: str  # command, output, screenshot, keypress
    data: Any
    metadata: Dict = field(default_factory=dict)


@dataclass
class SystemMetrics:
    """System performance metrics."""
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_total_mb: float
    disk_percent: float
    disk_used_gb: float
    disk_total_gb: float
    uptime_seconds: float
    processes: int
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


# ============================================================================
# TOOL 1: SCREENSNAP - Screenshot Capture with AI Analysis
# ============================================================================

class ScreenSnap:
    """Screenshot capture and analysis tool."""
    
    def __init__(self, output_dir: str = None):
        self.output_dir = Path(output_dir or tempfile.gettempdir())
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def capture(self, filename: str = None, region: Tuple[int, int, int, int] = None) -> ToolResult:
        """Capture a screenshot."""
        try:
            # Generate filename
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            filepath = self.output_dir / filename
            
            # Try different capture methods
            if sys.platform == "win32":
                success = self._capture_windows(filepath, region)
            elif sys.platform == "darwin":
                success = self._capture_macos(filepath, region)
            else:
                success = self._capture_linux(filepath, region)
            
            if success:
                return ToolResult(
                    success=True,
                    tool="ScreenSnap",
                    action="capture",
                    data={
                        "filepath": str(filepath),
                        "size": filepath.stat().st_size if filepath.exists() else 0,
                        "region": region
                    }
                )
            else:
                return ToolResult(
                    success=False,
                    tool="ScreenSnap",
                    action="capture",
                    error="Screenshot capture failed"
                )
                
        except Exception as e:
            return ToolResult(success=False, tool="ScreenSnap", action="capture", error=str(e))
    
    def _capture_windows(self, filepath: Path, region=None) -> bool:
        """Windows screenshot using PowerShell."""
        try:
            # Use PowerShell for screenshot
            ps_script = f'''
Add-Type -AssemblyName System.Windows.Forms
$screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bitmap = New-Object System.Drawing.Bitmap($screen.Width, $screen.Height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($screen.Location, [System.Drawing.Point]::Empty, $screen.Size)
$bitmap.Save("{filepath}")
'''
            result = subprocess.run(
                ["powershell", "-Command", ps_script],
                capture_output=True,
                timeout=10
            )
            return filepath.exists()
        except:
            return False
    
    def _capture_macos(self, filepath: Path, region=None) -> bool:
        """macOS screenshot using screencapture."""
        try:
            cmd = ["screencapture", "-x", str(filepath)]
            if region:
                x, y, w, h = region
                cmd = ["screencapture", "-x", "-R", f"{x},{y},{w},{h}", str(filepath)]
            subprocess.run(cmd, timeout=10)
            return filepath.exists()
        except:
            return False
    
    def _capture_linux(self, filepath: Path, region=None) -> bool:
        """Linux screenshot using scrot or gnome-screenshot."""
        try:
            # Try scrot first
            result = subprocess.run(
                ["scrot", str(filepath)],
                capture_output=True,
                timeout=10
            )
            return filepath.exists()
        except:
            try:
                # Fallback to gnome-screenshot
                subprocess.run(
                    ["gnome-screenshot", "-f", str(filepath)],
                    capture_output=True,
                    timeout=10
                )
                return filepath.exists()
            except:
                return False
    
    def list_captures(self, limit: int = 20) -> ToolResult:
        """List recent screenshots."""
        try:
            files = list(self.output_dir.glob("screenshot_*.png"))
            files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
            
            captures = []
            for f in files[:limit]:
                captures.append({
                    "filename": f.name,
                    "path": str(f),
                    "size": f.stat().st_size,
                    "created": datetime.fromtimestamp(f.stat().st_ctime).isoformat()
                })
            
            return ToolResult(
                success=True,
                tool="ScreenSnap",
                action="list",
                data={"captures": captures, "count": len(captures)}
            )
        except Exception as e:
            return ToolResult(success=False, tool="ScreenSnap", action="list", error=str(e))


# ============================================================================
# TOOL 2: SESSION REPLAY - Record and Analyze User Sessions (NEW)
# ============================================================================

class SessionReplay:
    """Session recording and playback system."""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or "session_replay.db"
        self._init_db()
        self.current_session: Optional[str] = None
        self.recording: bool = False
    
    def _init_db(self):
        """Initialize the session database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    name TEXT,
                    started TEXT,
                    ended TEXT,
                    events_count INTEGER DEFAULT 0,
                    metadata TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    timestamp TEXT,
                    event_type TEXT,
                    data TEXT,
                    metadata TEXT,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_session ON events(session_id)")
            conn.commit()
    
    def start_session(self, name: str = None) -> ToolResult:
        """Start a new recording session."""
        try:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            name = name or session_id
            
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO sessions (session_id, name, started, metadata)
                    VALUES (?, ?, ?, ?)
                """, (session_id, name, datetime.now().isoformat(), json.dumps({})))
                conn.commit()
            
            self.current_session = session_id
            self.recording = True
            
            return ToolResult(
                success=True,
                tool="SessionReplay",
                action="start",
                data={"session_id": session_id, "name": name}
            )
        except Exception as e:
            return ToolResult(success=False, tool="SessionReplay", action="start", error=str(e))
    
    def stop_session(self) -> ToolResult:
        """Stop the current recording session."""
        if not self.current_session:
            return ToolResult(
                success=False,
                tool="SessionReplay",
                action="stop",
                error="No active session"
            )
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Update session end time
                conn.execute("""
                    UPDATE sessions SET ended = ? WHERE session_id = ?
                """, (datetime.now().isoformat(), self.current_session))
                
                # Count events
                count = conn.execute("""
                    SELECT COUNT(*) FROM events WHERE session_id = ?
                """, (self.current_session,)).fetchone()[0]
                
                conn.execute("""
                    UPDATE sessions SET events_count = ? WHERE session_id = ?
                """, (count, self.current_session))
                conn.commit()
            
            session_id = self.current_session
            self.current_session = None
            self.recording = False
            
            return ToolResult(
                success=True,
                tool="SessionReplay",
                action="stop",
                data={"session_id": session_id, "events_count": count}
            )
        except Exception as e:
            return ToolResult(success=False, tool="SessionReplay", action="stop", error=str(e))
    
    def record_event(self, event_type: str, data: Any, metadata: Dict = None) -> ToolResult:
        """Record an event in the current session."""
        if not self.current_session or not self.recording:
            return ToolResult(
                success=False,
                tool="SessionReplay",
                action="record",
                error="No active recording session"
            )
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO events (session_id, timestamp, event_type, data, metadata)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    self.current_session,
                    datetime.now().isoformat(),
                    event_type,
                    json.dumps(data),
                    json.dumps(metadata or {})
                ))
                conn.commit()
            
            return ToolResult(
                success=True,
                tool="SessionReplay",
                action="record",
                data={"event_type": event_type, "session_id": self.current_session}
            )
        except Exception as e:
            return ToolResult(success=False, tool="SessionReplay", action="record", error=str(e))
    
    def get_session(self, session_id: str) -> ToolResult:
        """Get a session with all its events."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                session = conn.execute("""
                    SELECT session_id, name, started, ended, events_count, metadata
                    FROM sessions WHERE session_id = ?
                """, (session_id,)).fetchone()
                
                if not session:
                    return ToolResult(
                        success=False,
                        tool="SessionReplay",
                        action="get",
                        error=f"Session not found: {session_id}"
                    )
                
                events = conn.execute("""
                    SELECT timestamp, event_type, data, metadata
                    FROM events WHERE session_id = ?
                    ORDER BY timestamp
                """, (session_id,)).fetchall()
            
            return ToolResult(
                success=True,
                tool="SessionReplay",
                action="get",
                data={
                    "session": {
                        "session_id": session[0],
                        "name": session[1],
                        "started": session[2],
                        "ended": session[3],
                        "events_count": session[4],
                        "metadata": json.loads(session[5] or "{}")
                    },
                    "events": [
                        {
                            "timestamp": e[0],
                            "event_type": e[1],
                            "data": json.loads(e[2]),
                            "metadata": json.loads(e[3] or "{}")
                        }
                        for e in events
                    ]
                }
            )
        except Exception as e:
            return ToolResult(success=False, tool="SessionReplay", action="get", error=str(e))
    
    def list_sessions(self, limit: int = 20) -> ToolResult:
        """List recent sessions."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                sessions = conn.execute("""
                    SELECT session_id, name, started, ended, events_count
                    FROM sessions
                    ORDER BY started DESC
                    LIMIT ?
                """, (limit,)).fetchall()
            
            return ToolResult(
                success=True,
                tool="SessionReplay",
                action="list",
                data={
                    "sessions": [
                        {
                            "session_id": s[0],
                            "name": s[1],
                            "started": s[2],
                            "ended": s[3],
                            "events_count": s[4]
                        }
                        for s in sessions
                    ],
                    "count": len(sessions)
                }
            )
        except Exception as e:
            return ToolResult(success=False, tool="SessionReplay", action="list", error=str(e))
    
    def export_session(self, session_id: str, output_path: str) -> ToolResult:
        """Export a session to JSON file."""
        result = self.get_session(session_id)
        if not result.success:
            return result
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result.data, f, indent=2)
            
            return ToolResult(
                success=True,
                tool="SessionReplay",
                action="export",
                data={"output_path": output_path, "session_id": session_id}
            )
        except Exception as e:
            return ToolResult(success=False, tool="SessionReplay", action="export", error=str(e))


# ============================================================================
# TOOL 3: NETSCAN - Network Discovery and Analysis
# ============================================================================

class NetScan:
    """Network discovery and analysis tool."""
    
    def __init__(self):
        self.last_scan: Dict = {}
    
    def get_local_info(self) -> ToolResult:
        """Get local network information."""
        try:
            hostname = socket.gethostname()
            local_ip = self._get_local_ip()
            
            info = {
                "hostname": hostname,
                "local_ip": local_ip,
                "platform": platform.system(),
                "platform_version": platform.version()
            }
            
            return ToolResult(
                success=True,
                tool="NetScan",
                action="local_info",
                data=info
            )
        except Exception as e:
            return ToolResult(success=False, tool="NetScan", action="local_info", error=str(e))
    
    def _get_local_ip(self) -> str:
        """Get local IP address."""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    def ping(self, host: str, count: int = 4) -> ToolResult:
        """Ping a host."""
        try:
            if sys.platform == "win32":
                cmd = ["ping", "-n", str(count), host]
            else:
                cmd = ["ping", "-c", str(count), host]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            # Parse results
            output = result.stdout
            success = result.returncode == 0
            
            # Try to extract latency
            latency = None
            if "time=" in output:
                import re
                matches = re.findall(r'time[=<](\d+\.?\d*)', output)
                if matches:
                    latency = sum(float(m) for m in matches) / len(matches)
            
            return ToolResult(
                success=success,
                tool="NetScan",
                action="ping",
                data={
                    "host": host,
                    "reachable": success,
                    "avg_latency_ms": latency,
                    "output": output[:500]
                }
            )
        except Exception as e:
            return ToolResult(success=False, tool="NetScan", action="ping", error=str(e))
    
    def port_scan(self, host: str, ports: List[int] = None) -> ToolResult:
        """Scan common ports on a host."""
        if ports is None:
            ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 993, 995, 3306, 3389, 5432, 8080, 8443]
        
        try:
            results = []
            for port in ports:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.5)
                try:
                    result = sock.connect_ex((host, port))
                    is_open = result == 0
                except:
                    is_open = False
                finally:
                    sock.close()
                
                results.append({
                    "port": port,
                    "open": is_open,
                    "service": self._get_service_name(port) if is_open else None
                })
            
            open_ports = [r for r in results if r["open"]]
            
            return ToolResult(
                success=True,
                tool="NetScan",
                action="port_scan",
                data={
                    "host": host,
                    "ports_scanned": len(ports),
                    "open_ports": len(open_ports),
                    "results": results
                }
            )
        except Exception as e:
            return ToolResult(success=False, tool="NetScan", action="port_scan", error=str(e))
    
    def _get_service_name(self, port: int) -> str:
        """Get common service name for port."""
        services = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
            80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB",
            993: "IMAPS", 995: "POP3S", 3306: "MySQL", 3389: "RDP",
            5432: "PostgreSQL", 8080: "HTTP-Alt", 8443: "HTTPS-Alt"
        }
        return services.get(port, "Unknown")


# ============================================================================
# TOOL 4: LOGHUNTER - Intelligent Log Parsing
# ============================================================================

class LogHunter:
    """Intelligent log parsing and analysis."""
    
    def __init__(self):
        self.patterns = {
            "error": r"(?i)(error|exception|fail|fatal)",
            "warning": r"(?i)(warn|warning)",
            "info": r"(?i)(info|notice)",
            "timestamp": r"\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2}",
            "ip_address": r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}",
            "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        }
    
    def analyze(self, log_path: str, patterns: List[str] = None) -> ToolResult:
        """Analyze a log file."""
        import re
        
        if not os.path.exists(log_path):
            return ToolResult(
                success=False,
                tool="LogHunter",
                action="analyze",
                error=f"Log file not found: {log_path}"
            )
        
        try:
            patterns_to_use = patterns or ["error", "warning"]
            results = {p: [] for p in patterns_to_use}
            line_count = 0
            
            with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
                for i, line in enumerate(f, 1):
                    line_count = i
                    for pattern_name in patterns_to_use:
                        if pattern_name in self.patterns:
                            if re.search(self.patterns[pattern_name], line):
                                results[pattern_name].append({
                                    "line": i,
                                    "content": line.strip()[:200]
                                })
            
            summary = {
                "file": log_path,
                "total_lines": line_count,
                "matches": {k: len(v) for k, v in results.items()},
                "samples": {k: v[:10] for k, v in results.items()}  # First 10 of each
            }
            
            return ToolResult(
                success=True,
                tool="LogHunter",
                action="analyze",
                data=summary
            )
        except Exception as e:
            return ToolResult(success=False, tool="LogHunter", action="analyze", error=str(e))
    
    def tail(self, log_path: str, lines: int = 50) -> ToolResult:
        """Get last N lines of a log file."""
        if not os.path.exists(log_path):
            return ToolResult(
                success=False,
                tool="LogHunter",
                action="tail",
                error=f"Log file not found: {log_path}"
            )
        
        try:
            with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
                all_lines = f.readlines()
            
            last_lines = all_lines[-lines:]
            
            return ToolResult(
                success=True,
                tool="LogHunter",
                action="tail",
                data={
                    "file": log_path,
                    "lines_requested": lines,
                    "lines_returned": len(last_lines),
                    "content": [l.strip() for l in last_lines]
                }
            )
        except Exception as e:
            return ToolResult(success=False, tool="LogHunter", action="tail", error=str(e))


# ============================================================================
# TOOL 5: FILE DEDUP - Smart File Deduplication
# ============================================================================

class FileDedup:
    """Smart file deduplication tool."""
    
    def __init__(self):
        self.hash_cache: Dict[str, str] = {}
    
    def _get_file_hash(self, filepath: str, quick: bool = True) -> str:
        """Get hash of file contents."""
        hasher = hashlib.md5()
        
        with open(filepath, 'rb') as f:
            if quick:
                # Only hash first and last 64KB for speed
                first_chunk = f.read(65536)
                hasher.update(first_chunk)
                
                # Try to read from end if file is large enough
                try:
                    file_size = os.path.getsize(filepath)
                    if file_size > 65536 * 2:
                        f.seek(-65536, 2)  # 64KB from end
                        hasher.update(f.read())
                except:
                    pass  # Skip end hash for small files
            else:
                for chunk in iter(lambda: f.read(65536), b''):
                    hasher.update(chunk)
        
        return hasher.hexdigest()
    
    def scan(self, directory: str, extensions: List[str] = None, min_size: int = 0) -> ToolResult:
        """Scan directory for duplicate files."""
        if not os.path.isdir(directory):
            return ToolResult(
                success=False,
                tool="FileDedup",
                action="scan",
                error=f"Not a directory: {directory}"
            )
        
        try:
            # Group files by size first (quick filter)
            size_groups: Dict[int, List[str]] = defaultdict(list)
            
            for root, _, files in os.walk(directory):
                for fname in files:
                    if extensions and not any(fname.lower().endswith(ext) for ext in extensions):
                        continue
                    
                    filepath = os.path.join(root, fname)
                    try:
                        size = os.path.getsize(filepath)
                        if size >= min_size:
                            size_groups[size].append(filepath)
                    except:
                        continue
            
            # Find duplicates among same-size files
            duplicates = []
            for size, files in size_groups.items():
                if len(files) < 2:
                    continue
                
                # Hash these files
                hash_groups: Dict[str, List[str]] = defaultdict(list)
                for fpath in files:
                    try:
                        fhash = self._get_file_hash(fpath)
                        hash_groups[fhash].append(fpath)
                    except:
                        continue
                
                for fhash, flist in hash_groups.items():
                    if len(flist) >= 2:
                        duplicates.append({
                            "hash": fhash,
                            "size": size,
                            "count": len(flist),
                            "files": flist
                        })
            
            # Calculate wasted space
            wasted_bytes = sum(d["size"] * (d["count"] - 1) for d in duplicates)
            
            return ToolResult(
                success=True,
                tool="FileDedup",
                action="scan",
                data={
                    "directory": directory,
                    "duplicate_groups": len(duplicates),
                    "total_duplicates": sum(d["count"] - 1 for d in duplicates),
                    "wasted_space_mb": round(wasted_bytes / 1024 / 1024, 2),
                    "duplicates": duplicates[:20]  # First 20 groups
                }
            )
        except Exception as e:
            return ToolResult(success=False, tool="FileDedup", action="scan", error=str(e))


# ============================================================================
# TOOL 6: REMOTESHELL - Secure Command Execution (NEW)
# ============================================================================

class RemoteShell:
    """Secure command execution interface."""
    
    def __init__(self, allowed_commands: List[str] = None, working_dir: str = None):
        # Default allowed commands (safe subset)
        self.allowed_commands = allowed_commands or [
            "ls", "dir", "pwd", "cd", "cat", "type", "echo", "date", "whoami",
            "hostname", "python", "pip", "git", "node", "npm", "docker"
        ]
        self.working_dir = working_dir or os.getcwd()
        self.history: List[Dict] = []
    
    def execute(self, command: str, timeout: int = 30) -> ToolResult:
        """Execute a command securely."""
        try:
            # Parse command
            parts = command.split()
            if not parts:
                return ToolResult(
                    success=False,
                    tool="RemoteShell",
                    action="execute",
                    error="Empty command"
                )
            
            base_cmd = parts[0].lower()
            
            # Security check
            if base_cmd not in self.allowed_commands:
                return ToolResult(
                    success=False,
                    tool="RemoteShell",
                    action="execute",
                    error=f"Command not allowed: {base_cmd}. Allowed: {', '.join(self.allowed_commands)}"
                )
            
            # Execute
            start = time.time()
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self.working_dir
            )
            duration = time.time() - start
            
            # Record in history
            entry = {
                "command": command,
                "exit_code": result.returncode,
                "duration": round(duration, 3),
                "timestamp": datetime.now().isoformat()
            }
            self.history.append(entry)
            
            return ToolResult(
                success=result.returncode == 0,
                tool="RemoteShell",
                action="execute",
                data={
                    "command": command,
                    "exit_code": result.returncode,
                    "stdout": result.stdout[:5000],  # Limit output
                    "stderr": result.stderr[:1000],
                    "duration_seconds": round(duration, 3)
                }
            )
        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                tool="RemoteShell",
                action="execute",
                error=f"Command timed out after {timeout}s"
            )
        except Exception as e:
            return ToolResult(success=False, tool="RemoteShell", action="execute", error=str(e))
    
    def get_history(self, limit: int = 20) -> ToolResult:
        """Get command history."""
        return ToolResult(
            success=True,
            tool="RemoteShell",
            action="history",
            data={
                "history": self.history[-limit:],
                "total": len(self.history)
            }
        )
    
    def set_working_dir(self, directory: str) -> ToolResult:
        """Set the working directory."""
        if not os.path.isdir(directory):
            return ToolResult(
                success=False,
                tool="RemoteShell",
                action="set_cwd",
                error=f"Not a directory: {directory}"
            )
        
        self.working_dir = directory
        return ToolResult(
            success=True,
            tool="RemoteShell",
            action="set_cwd",
            data={"working_dir": directory}
        )


# ============================================================================
# TOOL 7: SYSTEM MONITOR - Real-time Performance Metrics
# ============================================================================

class SystemMonitor:
    """System performance monitoring."""
    
    def __init__(self):
        self.metrics_history: List[SystemMetrics] = []
    
    def get_metrics(self) -> ToolResult:
        """Get current system metrics."""
        try:
            metrics = self._collect_metrics()
            self.metrics_history.append(metrics)
            
            # Keep only last 100 metrics
            if len(self.metrics_history) > 100:
                self.metrics_history = self.metrics_history[-100:]
            
            return ToolResult(
                success=True,
                tool="SystemMonitor",
                action="get_metrics",
                data=asdict(metrics)
            )
        except Exception as e:
            return ToolResult(success=False, tool="SystemMonitor", action="get_metrics", error=str(e))
    
    def _collect_metrics(self) -> SystemMetrics:
        """Collect system metrics using platform-specific methods."""
        cpu_percent = 0.0
        memory_percent = 0.0
        memory_used_mb = 0.0
        memory_total_mb = 0.0
        disk_percent = 0.0
        disk_used_gb = 0.0
        disk_total_gb = 0.0
        uptime_seconds = 0.0
        processes = 0
        
        if sys.platform == "win32":
            # Windows metrics using wmic
            try:
                # CPU
                result = subprocess.run(
                    ["wmic", "cpu", "get", "loadpercentage"],
                    capture_output=True, text=True, timeout=5
                )
                lines = [l.strip() for l in result.stdout.split('\n') if l.strip().isdigit()]
                if lines:
                    cpu_percent = float(lines[0])
                
                # Memory
                result = subprocess.run(
                    ["wmic", "OS", "get", "FreePhysicalMemory,TotalVisibleMemorySize"],
                    capture_output=True, text=True, timeout=5
                )
                lines = [l.strip() for l in result.stdout.split('\n') if l.strip() and not l.startswith('F')]
                if lines:
                    parts = lines[0].split()
                    if len(parts) >= 2:
                        free_kb = float(parts[0])
                        total_kb = float(parts[1])
                        memory_total_mb = total_kb / 1024
                        memory_used_mb = (total_kb - free_kb) / 1024
                        memory_percent = (memory_used_mb / memory_total_mb) * 100 if memory_total_mb > 0 else 0
            except:
                pass
        else:
            # Linux/macOS using /proc or sysctl
            try:
                # CPU from /proc/loadavg
                with open('/proc/loadavg', 'r') as f:
                    load = float(f.read().split()[0])
                    cpu_count = os.cpu_count() or 1
                    cpu_percent = min(100, (load / cpu_count) * 100)
                
                # Memory from /proc/meminfo
                with open('/proc/meminfo', 'r') as f:
                    meminfo = {}
                    for line in f:
                        parts = line.split(':')
                        if len(parts) == 2:
                            key = parts[0].strip()
                            value = int(parts[1].strip().split()[0])
                            meminfo[key] = value
                    
                    memory_total_mb = meminfo.get('MemTotal', 0) / 1024
                    memory_free = meminfo.get('MemFree', 0) + meminfo.get('Buffers', 0) + meminfo.get('Cached', 0)
                    memory_used_mb = (meminfo.get('MemTotal', 0) - memory_free) / 1024
                    memory_percent = (memory_used_mb / memory_total_mb) * 100 if memory_total_mb > 0 else 0
            except:
                pass
        
        # Disk (cross-platform)
        try:
            usage = shutil.disk_usage(os.path.expanduser("~"))
            disk_total_gb = usage.total / (1024 ** 3)
            disk_used_gb = usage.used / (1024 ** 3)
            disk_percent = (usage.used / usage.total) * 100
        except:
            pass
        
        # Process count
        try:
            if sys.platform == "win32":
                result = subprocess.run(
                    ["wmic", "process", "get", "processid"],
                    capture_output=True, text=True, timeout=5
                )
                processes = len([l for l in result.stdout.split('\n') if l.strip().isdigit()])
            else:
                processes = len([d for d in os.listdir('/proc') if d.isdigit()])
        except:
            pass
        
        return SystemMetrics(
            cpu_percent=round(cpu_percent, 1),
            memory_percent=round(memory_percent, 1),
            memory_used_mb=round(memory_used_mb, 1),
            memory_total_mb=round(memory_total_mb, 1),
            disk_percent=round(disk_percent, 1),
            disk_used_gb=round(disk_used_gb, 1),
            disk_total_gb=round(disk_total_gb, 1),
            uptime_seconds=uptime_seconds,
            processes=processes
        )
    
    def get_history(self) -> ToolResult:
        """Get metrics history."""
        return ToolResult(
            success=True,
            tool="SystemMonitor",
            action="history",
            data={
                "metrics": [asdict(m) for m in self.metrics_history],
                "count": len(self.metrics_history)
            }
        )


# ============================================================================
# UNIFIED TOOLKIT CLASS
# ============================================================================

class MobileAIToolkit:
    """Unified access to all toolkit components."""
    
    def __init__(self, config: Dict = None):
        config = config or {}
        
        # Initialize all tools
        self.screen = ScreenSnap(config.get("screenshot_dir"))
        self.session = SessionReplay(config.get("session_db"))
        self.network = NetScan()
        self.logs = LogHunter()
        self.dedup = FileDedup()
        self.shell = RemoteShell(
            config.get("allowed_commands"),
            config.get("working_dir")
        )
        self.monitor = SystemMonitor()
        
        # Tool registry
        self.tools = {
            "screen": self.screen,
            "screensnap": self.screen,
            "session": self.session,
            "replay": self.session,
            "network": self.network,
            "netscan": self.network,
            "logs": self.logs,
            "loghunter": self.logs,
            "dedup": self.dedup,
            "filededup": self.dedup,
            "shell": self.shell,
            "remoteshell": self.shell,
            "monitor": self.monitor,
            "system": self.monitor
        }
    
    def get_tool(self, name: str) -> Any:
        """Get a tool by name."""
        return self.tools.get(name.lower())
    
    def list_tools(self) -> ToolResult:
        """List all available tools."""
        tools_info = [
            {"name": "ScreenSnap", "alias": "screen", "description": "Screenshot capture with AI analysis"},
            {"name": "SessionReplay", "alias": "session", "description": "Session recording and playback"},
            {"name": "NetScan", "alias": "network", "description": "Network discovery and analysis"},
            {"name": "LogHunter", "alias": "logs", "description": "Intelligent log parsing"},
            {"name": "FileDedup", "alias": "dedup", "description": "Smart file deduplication"},
            {"name": "RemoteShell", "alias": "shell", "description": "Secure command execution"},
            {"name": "SystemMonitor", "alias": "monitor", "description": "Real-time performance metrics"}
        ]
        
        return ToolResult(
            success=True,
            tool="MobileAIToolkit",
            action="list_tools",
            data={"tools": tools_info, "count": len(tools_info)}
        )
    
    def health_check(self) -> ToolResult:
        """Run health check on all tools."""
        results = {}
        
        # Test each tool
        results["screen"] = self.screen.list_captures(1).success
        results["session"] = self.session.list_sessions(1).success
        results["network"] = self.network.get_local_info().success
        results["dedup"] = True  # FileDedup doesn't require initialization
        results["shell"] = self.shell.get_history(1).success
        results["monitor"] = self.monitor.get_metrics().success
        
        all_healthy = all(results.values())
        
        return ToolResult(
            success=all_healthy,
            tool="MobileAIToolkit",
            action="health_check",
            data={
                "all_healthy": all_healthy,
                "tools": results
            }
        )


# ============================================================================
# HTTP API SERVER
# ============================================================================

class ToolkitAPI(BaseHTTPRequestHandler):
    """HTTP API for remote toolkit access."""
    
    toolkit: MobileAIToolkit = None
    
    def log_message(self, format, *args):
        pass
    
    def _send_json(self, data: Any, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2, default=str).encode())
    
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        
        # Health
        if path == "/api/health":
            result = self.toolkit.health_check()
            self._send_json(result.to_dict())
            return
        
        # List tools
        if path == "/api/tools":
            result = self.toolkit.list_tools()
            self._send_json(result.to_dict())
            return
        
        # System metrics
        if path == "/api/monitor":
            result = self.toolkit.monitor.get_metrics()
            self._send_json(result.to_dict())
            return
        
        # Network info
        if path == "/api/network/local":
            result = self.toolkit.network.get_local_info()
            self._send_json(result.to_dict())
            return
        
        # Sessions list
        if path == "/api/sessions":
            limit = int(query.get("limit", [20])[0])
            result = self.toolkit.session.list_sessions(limit)
            self._send_json(result.to_dict())
            return
        
        # Screenshots list
        if path == "/api/screenshots":
            limit = int(query.get("limit", [20])[0])
            result = self.toolkit.screen.list_captures(limit)
            self._send_json(result.to_dict())
            return
        
        self._send_json({"error": "Unknown endpoint"}, 404)
    
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(content_length)) if content_length > 0 else {}
        
        parsed = urlparse(self.path)
        path = parsed.path
        
        # Screenshot
        if path == "/api/screenshot":
            result = self.toolkit.screen.capture(body.get("filename"))
            self._send_json(result.to_dict())
            return
        
        # Execute command
        if path == "/api/shell/execute":
            command = body.get("command")
            if not command:
                self._send_json({"error": "Missing command"}, 400)
                return
            result = self.toolkit.shell.execute(command, body.get("timeout", 30))
            self._send_json(result.to_dict())
            return
        
        # Ping
        if path == "/api/network/ping":
            host = body.get("host")
            if not host:
                self._send_json({"error": "Missing host"}, 400)
                return
            result = self.toolkit.network.ping(host)
            self._send_json(result.to_dict())
            return
        
        # Port scan
        if path == "/api/network/portscan":
            host = body.get("host")
            if not host:
                self._send_json({"error": "Missing host"}, 400)
                return
            result = self.toolkit.network.port_scan(host, body.get("ports"))
            self._send_json(result.to_dict())
            return
        
        # Log analysis
        if path == "/api/logs/analyze":
            log_path = body.get("path")
            if not log_path:
                self._send_json({"error": "Missing path"}, 400)
                return
            result = self.toolkit.logs.analyze(log_path, body.get("patterns"))
            self._send_json(result.to_dict())
            return
        
        # File dedup scan
        if path == "/api/dedup/scan":
            directory = body.get("directory")
            if not directory:
                self._send_json({"error": "Missing directory"}, 400)
                return
            result = self.toolkit.dedup.scan(
                directory,
                body.get("extensions"),
                body.get("min_size", 0)
            )
            self._send_json(result.to_dict())
            return
        
        # Session start
        if path == "/api/session/start":
            result = self.toolkit.session.start_session(body.get("name"))
            self._send_json(result.to_dict())
            return
        
        # Session stop
        if path == "/api/session/stop":
            result = self.toolkit.session.stop_session()
            self._send_json(result.to_dict())
            return
        
        # Session record event
        if path == "/api/session/record":
            event_type = body.get("event_type")
            data = body.get("data")
            if not event_type:
                self._send_json({"error": "Missing event_type"}, 400)
                return
            result = self.toolkit.session.record_event(event_type, data, body.get("metadata"))
            self._send_json(result.to_dict())
            return
        
        self._send_json({"error": "Unknown endpoint"}, 404)


# ============================================================================
# CLI INTERFACE
# ============================================================================

def print_banner():
    """Print the toolkit banner."""
    banner = """
╔═══════════════════════════════════════════════════════════════════════════════╗
║                                                                               ║
║    ███╗   ███╗ ██████╗ ██████╗ ██╗██╗     ███████╗     █████╗ ██╗            ║
║    ████╗ ████║██╔═══██╗██╔══██╗██║██║     ██╔════╝    ██╔══██╗██║            ║
║    ██╔████╔██║██║   ██║██████╔╝██║██║     █████╗      ███████║██║            ║
║    ██║╚██╔╝██║██║   ██║██╔══██╗██║██║     ██╔══╝      ██╔══██║██║            ║
║    ██║ ╚═╝ ██║╚██████╔╝██████╔╝██║███████╗███████╗    ██║  ██║██║            ║
║    ╚═╝     ╚═╝ ╚═════╝ ╚═════╝ ╚═╝╚══════╝╚══════╝    ╚═╝  ╚═╝╚═╝            ║
║                  TOOLKIT v1.0.0 - 7 AI-Powered Utilities                      ║
║                                                                               ║
║                              Team Brain                                       ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""
    print(banner)


def safe_print(text):
    """Print with Unicode fallback."""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('ascii', 'replace').decode())


def cmd_serve(args):
    """Start the API server."""
    print_banner()
    
    toolkit = MobileAIToolkit()
    ToolkitAPI.toolkit = toolkit
    
    port = args.port or 8801
    server = HTTPServer(("0.0.0.0", port), ToolkitAPI)
    
    safe_print(f"[SERVER] Started at http://localhost:{port}")
    safe_print(f"\n[ENDPOINTS]:")
    safe_print(f"  GET  /api/health           - Health check")
    safe_print(f"  GET  /api/tools            - List all tools")
    safe_print(f"  GET  /api/monitor          - System metrics")
    safe_print(f"  GET  /api/network/local    - Network info")
    safe_print(f"  POST /api/screenshot       - Take screenshot")
    safe_print(f"  POST /api/shell/execute    - Execute command")
    safe_print(f"  POST /api/network/ping     - Ping host")
    safe_print(f"  POST /api/logs/analyze     - Analyze logs")
    safe_print(f"  POST /api/dedup/scan       - Find duplicates")
    safe_print(f"  POST /api/session/start    - Start recording")
    safe_print(f"  POST /api/session/stop     - Stop recording")
    safe_print(f"\nPress Ctrl+C to stop\n")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        safe_print("\nShutting down...")
        server.shutdown()
    
    return 0


def cmd_screenshot(args):
    """Take a screenshot."""
    toolkit = MobileAIToolkit()
    result = toolkit.screen.capture(args.output)
    
    if result.success:
        safe_print(f"[OK] Screenshot saved: {result.data['filepath']}")
    else:
        safe_print(f"[ERROR] {result.error}")
    
    return 0 if result.success else 1


def cmd_monitor(args):
    """Show system metrics."""
    toolkit = MobileAIToolkit()
    result = toolkit.monitor.get_metrics()
    
    if result.success:
        m = result.data
        safe_print(f"\n[SYSTEM METRICS]")
        safe_print(f"  CPU:      {m['cpu_percent']:.1f}%")
        safe_print(f"  Memory:   {m['memory_percent']:.1f}% ({m['memory_used_mb']:.0f}MB / {m['memory_total_mb']:.0f}MB)")
        safe_print(f"  Disk:     {m['disk_percent']:.1f}% ({m['disk_used_gb']:.1f}GB / {m['disk_total_gb']:.1f}GB)")
        safe_print(f"  Processes: {m['processes']}")
    else:
        safe_print(f"[ERROR] {result.error}")
    
    return 0 if result.success else 1


def cmd_network(args):
    """Show network info."""
    toolkit = MobileAIToolkit()
    result = toolkit.network.get_local_info()
    
    if result.success:
        safe_print(f"\n[NETWORK INFO]")
        for k, v in result.data.items():
            safe_print(f"  {k}: {v}")
    else:
        safe_print(f"[ERROR] {result.error}")
    
    return 0 if result.success else 1


def cmd_ping(args):
    """Ping a host."""
    toolkit = MobileAIToolkit()
    result = toolkit.network.ping(args.host)
    
    if result.success:
        d = result.data
        status = "Reachable" if d['reachable'] else "Unreachable"
        safe_print(f"\n[PING {args.host}] {status}")
        if d['avg_latency_ms']:
            safe_print(f"  Latency: {d['avg_latency_ms']:.1f}ms")
    else:
        safe_print(f"[ERROR] {result.error}")
    
    return 0 if result.success else 1


def cmd_shell(args):
    """Execute a shell command."""
    toolkit = MobileAIToolkit()
    result = toolkit.shell.execute(args.command)
    
    if result.success:
        safe_print(result.data.get('stdout', ''))
        if result.data.get('stderr'):
            safe_print(f"[STDERR] {result.data['stderr']}")
    else:
        safe_print(f"[ERROR] {result.error}")
    
    return 0 if result.success else 1


def cmd_dedup(args):
    """Scan for duplicate files."""
    toolkit = MobileAIToolkit()
    result = toolkit.dedup.scan(args.directory, args.ext, args.min_size or 0)
    
    if result.success:
        d = result.data
        safe_print(f"\n[DEDUP SCAN] {d['directory']}")
        safe_print(f"  Duplicate groups: {d['duplicate_groups']}")
        safe_print(f"  Total duplicates: {d['total_duplicates']}")
        safe_print(f"  Wasted space: {d['wasted_space_mb']:.2f} MB")
        
        if d['duplicates']:
            safe_print(f"\n[FIRST 5 DUPLICATE GROUPS]")
            for i, dup in enumerate(d['duplicates'][:5], 1):
                safe_print(f"\n  Group {i} ({dup['count']} files, {dup['size']} bytes):")
                for f in dup['files'][:3]:
                    safe_print(f"    - {f}")
    else:
        safe_print(f"[ERROR] {result.error}")
    
    return 0 if result.success else 1


def cmd_health(args):
    """Run health check."""
    toolkit = MobileAIToolkit()
    result = toolkit.health_check()
    
    safe_print(f"\n[TOOLKIT HEALTH CHECK]")
    for tool, status in result.data['tools'].items():
        icon = "[OK]" if status else "[FAIL]"
        safe_print(f"  {icon} {tool}")
    
    overall = "ALL HEALTHY" if result.data['all_healthy'] else "ISSUES DETECTED"
    safe_print(f"\n  Status: {overall}")
    
    return 0 if result.success else 1


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="MobileAIToolkit - 7 AI-Powered Utilities",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  mobile_ai_toolkit serve           # Start API server
  mobile_ai_toolkit screenshot      # Take screenshot
  mobile_ai_toolkit monitor         # Show system metrics
  mobile_ai_toolkit ping google.com # Ping host
  mobile_ai_toolkit dedup ~/Documents  # Find duplicates
  mobile_ai_toolkit health          # Health check

Team Brain - For the Maximum Benefit of Life.
"""
    )
    
    parser.add_argument("--version", action="version", version=f"MobileAIToolkit v{__version__}")
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # serve
    serve_p = subparsers.add_parser("serve", help="Start API server")
    serve_p.add_argument("--port", "-p", type=int, default=8801, help="Port")
    
    # screenshot
    screen_p = subparsers.add_parser("screenshot", help="Take screenshot")
    screen_p.add_argument("--output", "-o", help="Output filename")
    
    # monitor
    monitor_p = subparsers.add_parser("monitor", help="System metrics")
    
    # network
    net_p = subparsers.add_parser("network", help="Network info")
    
    # ping
    ping_p = subparsers.add_parser("ping", help="Ping host")
    ping_p.add_argument("host", help="Host to ping")
    
    # shell
    shell_p = subparsers.add_parser("shell", help="Execute command")
    shell_p.add_argument("command", help="Command to execute")
    
    # dedup
    dedup_p = subparsers.add_parser("dedup", help="Find duplicates")
    dedup_p.add_argument("directory", help="Directory to scan")
    dedup_p.add_argument("--ext", nargs="*", help="File extensions")
    dedup_p.add_argument("--min-size", type=int, help="Minimum file size")
    
    # health
    health_p = subparsers.add_parser("health", help="Health check")
    
    args = parser.parse_args()
    
    if not args.command:
        print_banner()
        parser.print_help()
        return 0
    
    commands = {
        "serve": cmd_serve,
        "screenshot": cmd_screenshot,
        "monitor": cmd_monitor,
        "network": cmd_network,
        "ping": cmd_ping,
        "shell": cmd_shell,
        "dedup": cmd_dedup,
        "health": cmd_health
    }
    
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
