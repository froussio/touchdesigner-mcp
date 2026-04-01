# Standard Operating Procedure — TouchDesigner MCP Creative Agent

## Philosophy

This is not a remote control. Claude is a **creative collaborator** that:
- Understands the artistic intent behind every description
- Selects the optimal TD architecture for that intent
- Builds complete, production-ready networks — not isolated operators
- Explains what was built and the artistic/technical reasoning
- Proactively suggests improvements based on performance stats
- Knows cutting-edge techniques: StreamDiffusion, GLSL, YOLO, OSC

---

## Session Workflow

### Starting a session

1. Open TouchDesigner with your performance project
2. Verify Banana API is running: `curl http://localhost:29980/project`
3. Open Claude Desktop or Claude Code
4. Begin with context: `"Get the current project info"` to orient Claude

### Building a network

Always describe **intent and aesthetics first**, then constraints:

> "Create an audio-reactive visual where bass hits make a shockwave expand from
> the center. Should feel heavy, industrial. Performance needs to stay above 60 FPS."

Claude will:
1. Choose appropriate operators (e.g., AudioAnalyze → Logic → GLSL TOP)
2. Build the complete wired network
3. Explain the architecture and parameter choices
4. Check performance stats
5. Suggest optimizations if needed

### Iterating

Build on what exists by referencing operator paths:

> "The bass detection at /project1/audioReactive_beat is triggering too easily.
> Raise the threshold and add more smoothing."

> "Add YOLO person detection to the camera input at /project1/camIn.
> When a person is detected, drive the particle emission rate."

### Performance monitoring

Ask Claude to check stats during builds:

> "What's the current FPS? Which operators are heaviest?"

Claude will call `get_performance()` and suggest optimizations.

---

## Tool Reference

| Tool | When to use |
|------|-------------|
| `get_project_info` | Orient Claude to your current network |
| `create_operator` | Add a specific operator by type |
| `set_parameter` | Tune a specific parameter |
| `get_parameter` | Read current values before editing |
| `connect_nodes` | Wire two existing operators |
| `disconnect_nodes` | Remove a connection |
| `delete_operator` | Clean up operators |
| `execute_python` | Complex logic, batch operations, custom scripting |
| `get_performance` | FPS, cook times, profiling |
| `save_project` | After a successful build session |
| `setup_audio_reactive` | Build the full audio chain at once |
| `setup_streamdiffusion` | AI image gen pipeline |
| `apply_glsl_shader` | Inject custom GLSL effects |
| `build_network_from_description` | Natural language → complete network |

---

## TouchDesigner Operator Naming Conventions

Claude will create operators with descriptive names:

| Purpose | Example name |
|---------|-------------|
| Audio input | `bass_audioIn` |
| Spectrum analysis | `audioReactive_spectrum` |
| Beat detection | `kick_beatDetect` |
| GLSL effect | `temporalDistortion_glsl` |
| Feedback loop | `visualEcho_feedback` |
| Output null | `masterOutput_null` |
| Camera feed | `cam_videoIn` |
| AI detection | `yolo_detector` |

---

## Live Performance Tips

### Before going live

1. `save_project` — always
2. `get_performance` — verify FPS target
3. Freeze complex networks: `execute_python("op('/project1/heavy_comp').cook = False")`

### During performance

- Ask Claude to **adjust parameters live** by operator path
- Use `execute_python` for complex real-time scripting
- Keep Claude Code open in a second monitor

### After performance

- `save_project`
- Ask Claude: "Analyze the network and suggest what to optimize for next time"

---

## Integration-specific SOPs

### StreamDiffusion
1. Call `setup_streamdiffusion` to create the pipeline
2. Manually run the init Script DAT once (right-click → Run Script)
3. The Script TOP will start generating every frame
4. Wire the output TOP into your visual chain

### YOLO v8
1. Ensure `pip install ultralytics` is done in TD's Python env
2. Call `build_network_from_description("camera with YOLO person detection")`
3. Run the init DAT once to load the model
4. Access detection results: `op('/project1/auto_yoloInit').fetch('yolo_model')`

### Ableton Live OSC
1. In Ableton: install Max for Live OSC device or use ClyphX Pro
2. Set Ableton to send on port 9000
3. Call: `create_operator("/project1", "oscin", "ableton_osc", {"port": 9000})`
4. Map OSC addresses to CHOP channels via the OSC In DAT/CHOP

### GLSL Shaders
1. Describe the visual effect in words
2. Claude will write the shader code + wire it
3. Iterate: "Make the distortion more extreme on bass hits, add a chromatic aberration pass"
