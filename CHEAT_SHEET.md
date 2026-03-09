# 📱 MobileAIToolkit - Quick Reference

## CLI Commands

```bash
# Server
serve                     # Start API (port 8801)
serve --port 9000         # Custom port

# Tools
screenshot               # Take screenshot
screenshot -o file.png   # Named output
monitor                  # System metrics
network                  # Network info
ping HOST                # Ping host
shell "COMMAND"          # Execute command
dedup DIRECTORY          # Find duplicates
dedup DIR --ext .jpg     # Filter by extension
health                   # Check all tools
```

## Python API

```python
from mobile_ai_toolkit import MobileAIToolkit

toolkit = MobileAIToolkit()

# Screen
toolkit.screen.capture()
toolkit.screen.list_captures()

# Session
toolkit.session.start_session("name")
toolkit.session.record_event("type", data)
toolkit.session.stop_session()

# Network
toolkit.network.get_local_info()
toolkit.network.ping("host")
toolkit.network.port_scan("host", [80, 443])

# Logs
toolkit.logs.analyze("/path/to/log")
toolkit.logs.tail("/path/to/log", 50)

# Dedup
toolkit.dedup.scan("/directory")

# Shell
toolkit.shell.execute("echo hello")
toolkit.shell.get_history()

# Monitor
toolkit.monitor.get_metrics()
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/tools` | List tools |
| GET | `/api/monitor` | Metrics |
| POST | `/api/shell/execute` | Run command |
| POST | `/api/network/ping` | Ping |

## Default Port

```
8801
```

---
*Team Brain ⚒️*
