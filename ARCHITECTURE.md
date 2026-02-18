# Private Browser Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          Main Application                        │
│                           (main.py)                              │
│  - Application lifecycle management                              │
│  - Module integration and coordination                           │
│  - Signal handling (graceful shutdown)                           │
└────────┬────────────────────────────────────────────────────────┘
         │
         ├──────────────────┬──────────────────┬──────────────────┐
         │                  │                  │                  │
         ▼                  ▼                  ▼                  ▼
┌─────────────────┐ ┌─────────────────┐ ┌────────────────┐ ┌─────────────┐
│  Browser View   │ │  Crypto Comm    │ │ Input Control  │ │   Screen    │
│                 │ │                 │ │                │ │  Recorder   │
│  - Web display  │ │  - Auth         │ │  - Mouse ops   │ │  - Record   │
│  - Navigation   │ │  - Task DL      │ │  - Keyboard    │ │  - Screenshot│
│  - JavaScript   │ │  - Info DL      │ │  - Recording   │ │  - Multi-mon│
│  - Private mode │ │  - Log upload   │ │  - Playback    │ │  - Threading│
└─────────────────┘ └─────────────────┘ └────────────────┘ └─────────────┘
         │                  │                                       
         │                  │                                       
         ▼                  ▼                                       
┌─────────────────┐ ┌─────────────────┐                            
│     Config      │ │     Logger      │                            
│                 │ │                 │                            
│  - JSON config  │ │  - Structured   │                            
│  - Dot notation │ │  - Rotation     │                            
│  - Persistence  │ │  - Multi-level  │                            
└─────────────────┘ └─────────────────┘                            

Core Dependencies:
├── PyQt5 & PyQtWebEngine (Browser UI & Web Rendering)
├── cryptography (Fernet Encryption)
├── requests (HTTP Communication)
├── pyautogui & pynput (Input Automation)
├── opencv-python & mss (Screen Capture)
└── numpy & Pillow (Image Processing)

Data Flow:
1. User → Browser View → Actions
2. Actions → Input Controller → Automation
3. Automation → Screen Recorder → Videos/Screenshots
4. Logs → Logger → Log Files
5. Tasks/Logs ↔ Crypto Comm ↔ Server (Encrypted)

Features:
✓ Private browsing (no cache, no cookies)
✓ Encrypted server communication
✓ Full keyboard/mouse automation
✓ Screen recording and screenshots
✓ Comprehensive logging
✓ Modular architecture
✓ Configuration management
✓ Security-focused design
```
