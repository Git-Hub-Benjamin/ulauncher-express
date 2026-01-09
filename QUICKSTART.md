# Quick Start Guide

## Installation

### 1. Install Dependencies
```bash
./install-fork-deps.sh
```

Or manually:
```bash
# WebKit2GTK
sudo apt install gir1.2-webkit2-4.1  # Ubuntu/Debian

# Ollama
curl -fsSL https://ollama.com/install.sh | sh
ollama pull mistral
```

### 2. Start Ollama (for AI features)
```bash
ollama serve
```

### 3. Run Ulauncher
```bash
python3 -m ulauncher
```

## Usage Examples

### Web Search Preview
```
Alt+Space → g python async programming → Enter
```
- Opens 60% x 40% preview window with Google search results
- Full JavaScript/CSS rendering via WebKit
- Press ESC or click ✕ to close

### AI Query
```
Alt+Space → a explain kubernetes pods → Enter
```
- Queries local Ollama (Mistral)
- Shows concise 2-3 sentence response
- Styled preview window
- No browser needed

## Visual Flow

```
┌─────────────────────────────────────────┐
│  Ulauncher                           ⚙  │
│  ┌────────────────────────────────────┐ │
│  │ g python async                     │ │
│  └────────────────────────────────────┘ │
│  🔍 Search Google for: python async     │
│     Press Enter to preview results      │
└─────────────────────────────────────────┘
                  ↓ Press Enter
┌─────────────────────────────────────────┐
│  Ulauncher Preview                   ✕  │
│ ┌───────────────────────────────────────┤
│ │ Google Search Results                 │
│ │                                       │
│ │ [Actual Google page with JS/CSS]     │
│ │                                       │
│ │ • Python Asyncio Documentation        │
│ │ • Real Python - Async IO Tutorial     │
│ │ • Stack Overflow discussions          │
│ │                                       │
│ └───────────────────────────────────────┘
└─────────────────────────────────────────┘
```

## Keyboard Shortcuts

- `Alt+Space` - Open Ulauncher
- `g <query>` - Google search preview
- `a <query>` - AI query
- `ESC` - Close preview window
- All existing Ulauncher shortcuts still work

## Configuration

### Change AI Model
Edit `ulauncher/modes/ai_query/ai_query_mode.py`:
```python
_ollama_model = "llama2"  # or codellama, mistral, etc.
```

### Change Preview Window Size
Edit `ulauncher/ui/windows/preview_window.py`:
```python
width = int(geometry.width * 0.8)   # 80% width
height = int(geometry.height * 0.6)  # 60% height
```

### Remote Ollama Server
Edit `ulauncher/modes/ai_query/ai_query_mode.py`:
```python
_ollama_host = "http://192.168.1.100:11434"  # Your homelab IP
```

## Troubleshooting

**"WebKit2GTK not available" warning:**
```bash
sudo apt install gir1.2-webkit2-4.1
```

**AI queries don't work:**
```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# If not, start it
ollama serve

# Verify model exists
ollama list
```

**Preview window doesn't appear:**
- Check logs: `~/.cache/ulauncher/last.log`
- Try running from terminal to see error messages

## Performance Tips

- First AI query is slower (model loading)
- Subsequent queries are fast (~1-2 seconds)
- Preview window uses same WebKit instance (no repeated startup)
- Consider using smaller models (e.g., `phi3`) for faster responses

## What's Next?

See [FORK_FEATURES.md](FORK_FEATURES.md#future-enhancements) for planned features:
- AI command generation (`c <description>`)
- Browser open mode (`g o <query>`)
- Custom search engines
- Screenshot context for AI
