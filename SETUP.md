# Setup Guide — TouchDesigner MCP Server

## Requirements

- Windows 10/11 or macOS 12+
- TouchDesigner 2023.11 or later (free or commercial)
- Python 3.11+ (standalone, or use TD's bundled Python for certain scripts)
- Claude Desktop or Claude Code with MCP support

---

## Step 1 — Install Python dependencies

Open a terminal in this project folder and run:

```bash
pip install -r requirements.txt
```

This installs:
- `fastmcp` — MCP server framework
- `httpx` — async HTTP client for Banana API
- `pydantic`, `python-dotenv`

---

## Step 2 — Enable Banana API / iTRAP in TouchDesigner

1. Open TouchDesigner
2. Go to **Edit → Preferences → Web Server**
   - Or use the Banana API plugin: download from [derivative.ca/forum](https://forum.derivative.ca)
3. Enable the REST API on **port 29980**
4. Click **Apply**

Verify it works:
```bash
curl http://localhost:29980/project
```
You should get a JSON response with your project info.

### Optional: Web DAT fallback (port 9980)

If you prefer using a Web Server DAT instead of Banana API:
1. In TouchDesigner, create a **Web Server DAT** in `/project1`
2. Set port to `9980`
3. In the DAT's callbacks, handle POST `/exec` to run `exec(mod.dat.text)` style execution

The bridge (`td_bridge.py`) will automatically fall back to port 9980 if 29980 is unavailable.

---

## Step 3 — Register the MCP server with Claude Desktop

Edit your Claude Desktop config file:

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

Add this block inside `"mcpServers"`:

```json
{
  "mcpServers": {
    "touchdesigner": {
      "command": "python",
      "args": [
        "C:\\path\\to\\TOUCH DESIGNER - CLAUDE INTEGRATION\\mcp_server.py"
      ]
    }
  }
}
```

Replace the path with your actual project directory path.

---

## Step 4 — Test the connection

1. Start TouchDesigner and open a project
2. Make sure Banana API is enabled (Step 2)
3. Start the MCP server manually to verify:
   ```bash
   python mcp_server.py
   ```
4. Open Claude Desktop — you should see "TouchDesigner MCP" in the tools panel
5. Try: `"Get the current project info"` → should return your TD operator tree

---

## Step 5 — Using with Claude Code (CLI)

If you prefer Claude Code over Claude Desktop:

```bash
# Start the MCP server in one terminal
python mcp_server.py

# In another terminal, start Claude Code pointing at this directory
cd "TOUCH DESIGNER - CLAUDE INTEGRATION"
claude
```

Claude Code will pick up the CLAUDE.md context automatically.

---

## Optional: StreamDiffusion setup

For AI image generation at 50+ FPS:

```bash
pip install streamdiffusion diffusers transformers accelerate torch torchvision
```

Requires an NVIDIA GPU with 8GB+ VRAM for 512x512 real-time generation.

## Optional: YOLO v8 setup

For person/object detection:

```bash
pip install ultralytics
```

The first run will download `yolov8n.pt` (~6MB) automatically.

---

## Troubleshooting

**"Could not reach TouchDesigner"**
→ Make sure TD is open and Banana API is enabled on port 29980

**"Module not found: fastmcp"**
→ Run `pip install -r requirements.txt`

**MCP tools not appearing in Claude**
→ Check the config JSON for syntax errors, restart Claude Desktop

**StreamDiffusion runs slow**
→ Use a smaller model (sd-turbo), reduce resolution to 512x512, ensure CUDA is available
