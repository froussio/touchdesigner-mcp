"""
TouchDesigner MCP Server — main entry point.

Exposes 14 tools to Claude via the Model Context Protocol (FastMCP).
Run with:
    python mcp_server.py
Or register in Claude Desktop's MCP config (see SETUP.md).
"""

import asyncio
import logging
import sys
from typing import Any, Optional

from fastmcp import FastMCP

# Internal modules
import td_bridge as td
from tools import project_tools, operator_tools, connection_tools, python_tools, creative_tools

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("td_mcp")

# ---------------------------------------------------------------------------
# MCP Server instance
# ---------------------------------------------------------------------------
mcp = FastMCP(
    name="TouchDesigner MCP",
    instructions=(
        "AI creative collaborator for TouchDesigner. "
        "Build complete audiovisual networks from natural language. "
        "Understands TOPs, CHOPs, SOPs, DATs, MATs, COMPs, GLSL, "
        "StreamDiffusion, YOLO, OSC, Ableton, and more."
    ),
)

# ---------------------------------------------------------------------------
# Tool 1: get_project_info
# ---------------------------------------------------------------------------
@mcp.tool()
async def get_project_info() -> dict[str, Any]:
    """
    Get the full operator tree, network structure, and project statistics
    from the currently open TouchDesigner project.
    """
    return await project_tools.get_project_info()


# ---------------------------------------------------------------------------
# Tool 2: create_operator
# ---------------------------------------------------------------------------
@mcp.tool()
async def create_operator(
    parent_path: str,
    op_type: str,
    name: str,
    params: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Create a new TouchDesigner operator.

    Args:
        parent_path: Network container path (e.g. "/project1")
        op_type: TD operator type (e.g. "noiseTOP", "audioin", "geo",
                 "glsl", "moviefilein", "null", "merge", "scriptdat", ...)
        name: Name for the new operator
        params: Optional {param_name: value} dict to set on creation

    Operator families:
    - TOP: noiseTOP, moviefilein, glsl, scripttop, ramp, constant, blur, composite, feedback, videodevin
    - CHOP: audioin, audioanalyze, audiospectrum, lag, math, null, constant, lfo, oscin, oscout
    - SOP: geo, sphere, torus, noise, particlegpusop
    - DAT: textdat, scriptdat, webdat, tabledat
    - MAT: phong, pbr, glsl
    - COMP: container, base, window
    """
    return await operator_tools.create_operator(parent_path, op_type, name, params)


# ---------------------------------------------------------------------------
# Tool 3: set_parameter
# ---------------------------------------------------------------------------
@mcp.tool()
async def set_parameter(op_path: str, param: str, value: Any) -> dict[str, Any]:
    """
    Set a parameter on any TouchDesigner operator.

    Args:
        op_path: Full path (e.g. "/project1/noiseTOP1")
        param: Parameter name (e.g. "tx", "level", "file", "resolution",
               "monotype", "period", "amplitude", "cookeveryframe")
        value: New value — string, int, float, or list for multi-component pars
    """
    return await operator_tools.set_parameter(op_path, param, value)


# ---------------------------------------------------------------------------
# Tool 4: get_parameter
# ---------------------------------------------------------------------------
@mcp.tool()
async def get_parameter(op_path: str, param: str) -> dict[str, Any]:
    """
    Read the current value of a parameter from any TouchDesigner operator.

    Args:
        op_path: Full operator path
        param: Parameter name to read
    """
    return await operator_tools.get_parameter(op_path, param)


# ---------------------------------------------------------------------------
# Tool 5: connect_nodes
# ---------------------------------------------------------------------------
@mcp.tool()
async def connect_nodes(
    out_op: str,
    in_op: str,
    out_index: int = 0,
    in_index: int = 0,
) -> dict[str, Any]:
    """
    Wire the output of one operator into the input of another.

    Args:
        out_op: Full path of source operator
        in_op: Full path of destination operator
        out_index: Source output index (default 0)
        in_index: Destination input index (default 0)
    """
    return await connection_tools.connect_nodes(out_op, in_op, out_index, in_index)


# ---------------------------------------------------------------------------
# Tool 6: disconnect_nodes
# ---------------------------------------------------------------------------
@mcp.tool()
async def disconnect_nodes(
    out_op: str,
    in_op: str,
    out_index: int = 0,
    in_index: int = 0,
) -> dict[str, Any]:
    """
    Remove the connection between two TouchDesigner operators.

    Args:
        out_op: Full path of source operator
        in_op: Full path of destination operator
        out_index: Output connector index (default 0)
        in_index: Input connector index (default 0)
    """
    return await connection_tools.disconnect_nodes(out_op, in_op, out_index, in_index)


# ---------------------------------------------------------------------------
# Tool 7: delete_operator
# ---------------------------------------------------------------------------
@mcp.tool()
async def delete_operator(op_path: str) -> dict[str, Any]:
    """
    Delete an operator from the TouchDesigner network.

    Args:
        op_path: Full path of the operator to delete (e.g. "/project1/noiseTOP1")
    """
    return await operator_tools.delete_operator(op_path)


# ---------------------------------------------------------------------------
# Tool 8: execute_python
# ---------------------------------------------------------------------------
@mcp.tool()
async def execute_python(code: str) -> dict[str, Any]:
    """
    Execute arbitrary Python code inside the live TouchDesigner runtime.

    Has full access to TD's Python API: op(), me, project, ui, app, tdu,
    absTime, CHOP channels, TOP pixels, and everything else TD exposes.

    Tries Banana API (port 29980) first, falls back to Web DAT (port 9980).

    Args:
        code: Valid Python code to run inside TD

    Example:
        op('/project1/noiseTOP1').par.period = 2.0
        print(op('/project1').children)
    """
    return await python_tools.execute_python(code)


# ---------------------------------------------------------------------------
# Tool 9: get_performance
# ---------------------------------------------------------------------------
@mcp.tool()
async def get_performance() -> dict[str, Any]:
    """
    Get real-time performance statistics from TouchDesigner:
    FPS, cook times per operator, GPU memory usage, CPU load.
    """
    return await project_tools.get_performance()


# ---------------------------------------------------------------------------
# Tool 10: save_project
# ---------------------------------------------------------------------------
@mcp.tool()
async def save_project() -> dict[str, Any]:
    """Save the current TouchDesigner project (.toe file)."""
    return await project_tools.save_project()


# ---------------------------------------------------------------------------
# Tool 11: setup_audio_reactive
# ---------------------------------------------------------------------------
@mcp.tool()
async def setup_audio_reactive(
    parent_path: str = "/project1",
    audio_source: str = "audioin",
    bands: int = 8,
    smoothing: float = 0.7,
    name_prefix: str = "audioReactive",
) -> dict[str, Any]:
    """
    Build a complete, production-quality audio-reactive CHOP network.

    Creates: AudioIn → AudioAnalyze (RMS) → AudioSpectrum → Beat Detection
             → Lag (smoothing) → Math (normalize) → Null output

    Args:
        parent_path: Container to build the network in
        audio_source: "audioin" or path to an existing audio CHOP
        bands: Number of frequency spectrum bands (4, 8, 16, 32)
        smoothing: Lag smoothing 0–1 (higher = smoother, slower response)
        name_prefix: Prefix for all created operator names
    """
    return await creative_tools.setup_audio_reactive(
        parent_path, audio_source, bands, smoothing, name_prefix
    )


# ---------------------------------------------------------------------------
# Tool 12: setup_streamdiffusion
# ---------------------------------------------------------------------------
@mcp.tool()
async def setup_streamdiffusion(
    parent_path: str = "/project1",
    model_id: str = "KBlueLeaf/kohaku-v2.1",
    prompt: str = "abstract light painting, cinematic, 8k",
    negative_prompt: str = "blurry, low quality, artifacts",
    width: int = 512,
    height: int = 512,
    guidance_scale: float = 1.2,
    t_index_list: Optional[list[int]] = None,
    name_prefix: str = "sd",
) -> dict[str, Any]:
    """
    Configure a StreamDiffusion real-time AI image generation pipeline in TD.

    StreamDiffusion can generate at 50+ FPS with a capable GPU. This tool
    creates the initialization Script DAT and a render Script TOP that
    calls txt2img() or img2img() each frame.

    Args:
        parent_path: Container to build in
        model_id: HuggingFace model (fast models: KBlueLeaf/kohaku-v2.1,
                  stabilityai/sd-turbo, latent-consistency/lcm-lora-sdxl)
        prompt: Positive generation prompt
        negative_prompt: Negative prompt
        width/height: Output resolution (512x512 recommended for speed)
        guidance_scale: CFG scale (1.0–2.0 for StreamDiffusion)
        t_index_list: Timestep schedule for denoising
        name_prefix: Prefix for operator names
    """
    return await creative_tools.setup_streamdiffusion(
        parent_path, model_id, prompt, negative_prompt,
        width, height, guidance_scale, t_index_list, name_prefix
    )


# ---------------------------------------------------------------------------
# Tool 13: apply_glsl_shader
# ---------------------------------------------------------------------------
@mcp.tool()
async def apply_glsl_shader(
    op_path: str,
    glsl_code: str,
    uniforms: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Inject GLSL fragment shader code into a GLSL TOP operator.

    Creates the GLSL TOP if it doesn't exist. Also creates a Text DAT
    wired as the pixel shader source.

    Standard uniforms available in TD GLSL TOPs:
      iTime (float), iResolution (vec2), sTD2DInputs[0] (sampler2D),
      uv (vec2), vUV (vec4)

    Args:
        op_path: Full path to GLSL TOP (creates if missing)
        glsl_code: Complete GLSL fragment shader (no need for main wrapper)
        uniforms: Optional {name: value} dict for custom uniform parameters
    """
    return await creative_tools.apply_glsl_shader(op_path, glsl_code, uniforms)


# ---------------------------------------------------------------------------
# Tool 14: build_network_from_description
# ---------------------------------------------------------------------------
@mcp.tool()
async def build_network_from_description(
    description: str,
    parent_path: str = "/project1",
    name_prefix: str = "auto",
) -> dict[str, Any]:
    """
    Describe a visual/audio system in natural language — Claude builds it.

    This is the highest-level tool: it parses the description, selects
    the right TouchDesigner operators and architecture, builds the network,
    and explains what was created and why.

    Supported patterns (combinable):
    - Audio reactivity: "bass-reactive", "beat-driven", "spectrum analyzer"
    - GLSL effects: "feedback loop", "temporal distortion", "shader warp"
    - 3D particles: "particle system", "GPU particles"
    - Camera input: "webcam", "video capture"
    - AI detection: "YOLO", "person detection", "object tracking"
    - OSC/Ableton: "sync with Ableton", "tempo-driven", "MIDI"
    - StreamDiffusion: "AI image generation", "diffusion"
    - Feedback: "trail", "echo", "persistence"

    Args:
        description: Free-form description of what you want to build
        parent_path: Container to build the network in
        name_prefix: Prefix for all created operators

    Examples:
        "Create an audio-reactive particle system that reacts to bass"
        "Build a feedback loop between my synth and the visual output"
        "Set up camera input with YOLO person detection"
        "Make a temporal distortion GLSL shader with audio reactivity"
    """
    return await creative_tools.build_network_from_description(
        description, parent_path, name_prefix
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    logger.info("Starting TouchDesigner MCP Server...")
    logger.info("Connecting to TD Banana API on port 29980 / Web DAT on port 9980")
    mcp.run()
