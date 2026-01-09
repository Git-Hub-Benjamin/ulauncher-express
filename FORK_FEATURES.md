# Ulauncher Fork - AI & Web Search Features

This fork adds AI query and web search preview capabilities to Ulauncher.

## New Features

### 1. Web Search Preview (`g <query>`)

Search Google and preview results in a lightweight WebKit window instead of opening your browser.

**Usage:**
- Type `g python tutorial` → Press Enter
- A preview window (60% screen width, 40% height) opens with Google search results
- Press ESC or click ✕ to close the preview

### 2. AI Query (`a <query>`)

Ask questions to your local Ollama AI and get concise responses in a preview window.

**Usage:**
- Type `a what is kubernetes` → Press Enter
- AI response appears in a styled preview window
- Responses are limited to 2-3 sentences for quick answers

**Requirements:**
- Ollama must be running: `ollama serve`
- Mistral model installed: `ollama pull mistral`

## Dependencies

### Required
All standard Ulauncher dependencies, plus:

**WebKit2GTK** (for preview window):
```bash
# Ubuntu/Debian
sudo apt install gir1.2-webkit2-4.0

# Fedora
sudo dnf install webkit2gtk3

# Arch
sudo pacman -S webkit2gtk
```

**Ollama** (for AI features):
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull mistral
ollama serve
```

## Configuration

### Ollama Settings

Edit [`ulauncher/modes/ai_query/ai_query_mode.py`](ulauncher/modes/ai_query/ai_query_mode.py) to customize:

```python
_ollama_host = "http://localhost:11434"  # Change for remote Ollama
_ollama_model = "mistral"                # Change to llama2, codellama, etc.
```

### Preview Window Size

Edit [`ulauncher/ui/windows/preview_window.py`](ulauncher/ui/windows/preview_window.py):

```python
width = int(geometry.width * 0.6)   # 60% width
height = int(geometry.height * 0.4) # 40% height
```

## Architecture

### New Files
- `ulauncher/ui/windows/preview_window.py` - WebKit2GTK preview window
- `ulauncher/modes/web_search/` - Google search mode
- `ulauncher/modes/ai_query/` - AI query mode

### Modified Files
- `ulauncher/core.py` - Registered new modes in `get_modes()`

## How It Works

1. **Mode Detection**: When you type `g ` or `a `, the respective mode's `matches_query_str()` returns True
2. **Query Handling**: `handle_query()` creates a result with your query
3. **Activation**: When you press Enter, `activate_result()` opens the preview window
4. **Rendering**: 
   - `g` queries load Google's URL directly in WebKit
   - `a` queries call Ollama API and render styled HTML response

## Graceful Degradation

- If WebKit2GTK is not installed, warnings are logged but Ulauncher still works
- If Ollama is not running, AI queries show an error message in the preview
- All existing Ulauncher features remain unchanged

## Future Enhancements

Planned features from your project plan:
- [ ] `g o <query>` - Open search in browser instead of preview
- [ ] `c <description>` - AI command generation with confirmation
- [ ] Custom search engines (DuckDuckGo, GitHub, etc.)
- [ ] Configurable AI system prompts
- [ ] Response caching for faster repeated queries
- [ ] Screenshot context for AI queries (inspired by Gemini)

## Testing

```bash
# Run Ulauncher from source
python3 -m ulauncher

# Test web search
# Type: g machine learning
# Press Enter, verify preview window opens with Google results

# Test AI query (ensure Ollama is running)
# Type: a explain docker containers
# Press Enter, verify AI response appears
```

## Troubleshooting

**Preview window doesn't open:**
- Check if WebKit2GTK is installed: `dpkg -l | grep webkit2`
- Check logs: `~/.cache/ulauncher/last.log`

**AI queries fail:**
- Verify Ollama is running: `curl http://localhost:11434/api/tags`
- Check if model exists: `ollama list`
- Ensure Mistral is pulled: `ollama pull mistral`

**Window positioning issues:**
- Preview window uses `Gtk.WindowPosition.CENTER`
- On Wayland, compositor may override positioning

## Contributing

This is a personal fork exploring AI integration in Ulauncher. Feel free to adapt for your own workflow!
