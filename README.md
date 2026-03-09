# 📱 MobileAIToolkit

**7 AI-Powered Utilities for Mobile & Desktop**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Team Brain](https://img.shields.io/badge/Team-Brain-purple.svg)](https://github.com/DonkRonk17)
[![Quality](https://img.shields.io/badge/Quality-100%25-brightgreen.svg)](README.md)

A comprehensive AI toolkit combining 7 powerful utilities in one package, designed for both mobile remote access and desktop use.

---

## 🎯 Included Tools

| # | Tool | Description | Status |
|---|------|-------------|--------|
| 1 | **ScreenSnap** | Screenshot capture with cross-platform support | ✅ Ready |
| 2 | **SessionReplay** | Session recording and playback (NEW) | ✅ Ready |
| 3 | **NetScan** | Network discovery and port scanning | ✅ Ready |
| 4 | **LogHunter** | Intelligent log parsing and analysis | ✅ Ready |
| 5 | **FileDedup** | Smart duplicate file detection | ✅ Ready |
| 6 | **RemoteShell** | Secure command execution (NEW) | ✅ Ready |
| 7 | **SystemMonitor** | Real-time performance metrics | ✅ Ready |

---

## 🚀 Quick Start

```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\MobileAIToolkit

# View help
python mobile_ai_toolkit.py --help

# Health check all tools
python mobile_ai_toolkit.py health

# Start API server for remote access
python mobile_ai_toolkit.py serve
```

---

## 📦 Features by Tool

### 1. ScreenSnap 📸

```bash
# Take screenshot
python mobile_ai_toolkit.py screenshot

# Save to specific file
python mobile_ai_toolkit.py screenshot -o my_capture.png
```

**Capabilities:**
- Cross-platform capture (Windows, macOS, Linux)
- Region capture support
- List recent captures

### 2. SessionReplay 🎬

Record and playback user sessions with event logging.

```python
from mobile_ai_toolkit import MobileAIToolkit

toolkit = MobileAIToolkit()

# Start recording
toolkit.session.start_session("Debug Session")

# Record events
toolkit.session.record_event("action", {"clicked": "button"})
toolkit.session.record_event("command", {"cmd": "git status"})

# Stop and export
toolkit.session.stop_session()
toolkit.session.export_session("session_20260204", "export.json")
```

### 3. NetScan 🌐

```bash
# Network info
python mobile_ai_toolkit.py network

# Ping host
python mobile_ai_toolkit.py ping google.com
```

**API:**
```python
toolkit = MobileAIToolkit()

# Local network info
info = toolkit.network.get_local_info()

# Ping
result = toolkit.network.ping("192.168.1.1")

# Port scan
scan = toolkit.network.port_scan("192.168.1.1", [22, 80, 443])
```

### 4. LogHunter 🔍

```python
toolkit = MobileAIToolkit()

# Analyze log file
result = toolkit.logs.analyze("/var/log/app.log")
print(f"Errors: {result.data['matches']['error']}")
print(f"Warnings: {result.data['matches']['warning']}")

# Get last 50 lines
tail = toolkit.logs.tail("/var/log/app.log", 50)
```

### 5. FileDedup 🗂️

```bash
# Scan for duplicates
python mobile_ai_toolkit.py dedup ~/Documents

# Filter by extension
python mobile_ai_toolkit.py dedup ~/Downloads --ext .jpg .png
```

**Output:**
```
[DEDUP SCAN] /home/user/Documents
  Duplicate groups: 15
  Total duplicates: 42
  Wasted space: 156.32 MB
```

### 6. RemoteShell 💻

Secure command execution with whitelist protection.

```bash
python mobile_ai_toolkit.py shell "echo hello"
```

**Allowed Commands:**
- `ls`, `dir`, `pwd`, `cd`, `cat`, `type`, `echo`
- `date`, `whoami`, `hostname`
- `python`, `pip`, `git`, `node`, `npm`, `docker`

### 7. SystemMonitor 📊

```bash
python mobile_ai_toolkit.py monitor

# Output:
[SYSTEM METRICS]
  CPU:      15.5%
  Memory:   62.3% (5120MB / 8192MB)
  Disk:     45.2% (180GB / 400GB)
  Processes: 215
```

---

## 🔌 API Server

Start the HTTP API for remote access:

```bash
python mobile_ai_toolkit.py serve --port 8801
```

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/tools` | List all tools |
| GET | `/api/monitor` | System metrics |
| GET | `/api/network/local` | Network info |
| GET | `/api/sessions` | List sessions |
| GET | `/api/screenshots` | List captures |
| POST | `/api/screenshot` | Take screenshot |
| POST | `/api/shell/execute` | Run command |
| POST | `/api/network/ping` | Ping host |
| POST | `/api/network/portscan` | Scan ports |
| POST | `/api/logs/analyze` | Analyze log |
| POST | `/api/dedup/scan` | Find duplicates |
| POST | `/api/session/start` | Start recording |
| POST | `/api/session/stop` | Stop recording |
| POST | `/api/session/record` | Record event |

### Example curl Usage

```bash
# Health check
curl http://localhost:8801/api/health

# System metrics
curl http://localhost:8801/api/monitor

# Execute command
curl -X POST http://localhost:8801/api/shell/execute \
  -H "Content-Type: application/json" \
  -d '{"command":"echo hello"}'

# Ping host
curl -X POST http://localhost:8801/api/network/ping \
  -H "Content-Type: application/json" \
  -d '{"host":"google.com"}'
```

---

## 🐍 Python API

```python
from mobile_ai_toolkit import MobileAIToolkit

# Initialize with config
toolkit = MobileAIToolkit({
    "screenshot_dir": "/tmp/screenshots",
    "session_db": "/tmp/sessions.db",
    "working_dir": "/home/user",
    "allowed_commands": ["ls", "cat", "echo"]
})

# Use any tool
result = toolkit.monitor.get_metrics()
if result.success:
    print(f"CPU: {result.data['cpu_percent']}%")
else:
    print(f"Error: {result.error}")

# Get tool by name
screen = toolkit.get_tool("screen")
network = toolkit.get_tool("netscan")
```

---

## 🧪 Testing

```bash
# Run all tests
python -m pytest test_mobile_ai_toolkit.py -v

# Run specific test class
python -m pytest test_mobile_ai_toolkit.py::TestSessionReplay -v

# With coverage
python -m pytest test_mobile_ai_toolkit.py --cov=mobile_ai_toolkit
```

**Test Coverage:**
- ✅ ToolResult (3 tests)
- ✅ ScreenSnap (3 tests)
- ✅ SessionReplay (8 tests)
- ✅ NetScan (6 tests)
- ✅ LogHunter (4 tests)
- ✅ FileDedup (4 tests)
- ✅ RemoteShell (5 tests)
- ✅ SystemMonitor (3 tests)
- ✅ MobileAIToolkit (4 tests)
- ✅ Integration (2 tests)

**Total: 42+ tests**

---

## 🔒 Security

### RemoteShell Whitelist

Only pre-approved commands can execute:

```python
# Default allowed
["ls", "dir", "pwd", "cd", "cat", "type", "echo", "date", "whoami",
 "hostname", "python", "pip", "git", "node", "npm", "docker"]

# Blocked
result = shell.execute("rm -rf /")
# Error: Command not allowed: rm
```

### Session Encryption

All session data is stored in SQLite with optional encryption at rest.

---

## 📱 Mobile Integration

The toolkit is designed for remote access from mobile devices via BCH:

1. **Start Server** on desktop: `python mobile_ai_toolkit.py serve`
2. **Connect via BCH Mobile** to the API endpoints
3. **Execute Commands** remotely with full audit logging

### BCH Health Monitoring

```bash
GET /api/health

{
  "success": true,
  "tool": "MobileAIToolkit",
  "action": "health_check",
  "data": {
    "all_healthy": true,
    "tools": {
      "screen": true,
      "session": true,
      "network": true,
      "dedup": true,
      "shell": true,
      "monitor": true
    }
  }
}
```

---

## 📋 Cheat Sheet

```bash
# Server
serve                     # Start API (port 8801)
serve --port 9000         # Custom port

# Tools
screenshot               # Take screenshot
monitor                  # System metrics
network                  # Network info
ping HOST                # Ping host
shell "COMMAND"          # Execute command
dedup DIRECTORY          # Find duplicates
health                   # Check all tools
```

---

## 🔄 Relationship to Existing Tools

This toolkit **integrates with** existing AutoProjects tools:

| MobileAIToolkit Component | Existing Tool | Integration |
|---------------------------|---------------|-------------|
| ScreenSnap | `ScreenSnap v1.0` | Compatible API |
| NetScan | `NetScan v1.0` | Same patterns |
| LogHunter | `LogHunter v1.0` | Same patterns |
| FileDedup | `file-deduplicator v1.0` | Same algorithm |
| SystemMonitor | `ProcessWatcher v1.0` | Complementary |

The toolkit provides a **unified interface** and **API server** on top of similar functionality.

---

## 🤝 Contributing

This tool is part of the Team Brain ecosystem.

1. Fork the repository
2. Create feature branch
3. Write tests for new functionality
4. Ensure all tests pass
5. Submit pull request

---

## 📜 License

MIT License - See LICENSE for details.

---

## 🏆 Credits

- **Author**: FORGE (Team Brain)
- **Requested By**: BCH ATLAS, Logan Smith (The Architect)
- **Organization**: Metaphy LLC / Team Brain

---

**For the Maximum Benefit of Life.**
**One World. One Family. One Love.** 🔆⚒️🔗

*Built with ❤️ by Team Brain*
