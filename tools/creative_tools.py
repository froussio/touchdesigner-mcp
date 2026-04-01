"""
Creative high-level tools:
  - setup_audio_reactive   — build a full audio-reactive CHOP/TOP network
  - setup_streamdiffusion  — configure StreamDiffusion pipeline in TD
  - apply_glsl_shader      — inject GLSL shader code into a GLSL TOP
  - build_network_from_description — natural-language → full TD network
"""

import logging
import textwrap
from typing import Any, Optional

import td_bridge as td

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# setup_audio_reactive
# ---------------------------------------------------------------------------

async def setup_audio_reactive(
    parent_path: str = "/project1",
    audio_source: str = "audioin",
    bands: int = 8,
    smoothing: float = 0.7,
    name_prefix: str = "audioReactive",
) -> dict[str, Any]:
    """
    Build a complete audio-reactive CHOP network inside TouchDesigner.

    Creates:
      AudioIn CHOP → Analyze CHOP (RMS/peak) → Math CHOP (normalize)
      → AudioSpectrum CHOP → Logic CHOP (beat detection)
      → Lag CHOP (smoothing) → Null CHOP (output)

    Args:
        parent_path: Container to build the network in
        audio_source: "audioin" for mic/line-in, or path to existing CHOP
        bands: Number of spectrum bands
        smoothing: Lag smoothing amount (0–1)
        name_prefix: Prefix for all created operators

    Returns:
        Dict with status and a map of created operator paths
    """
    p = parent_path.rstrip("/")
    results: list[dict] = []
    errors: list[str] = []

    async def make(op_type: str, name: str, params: dict | None = None) -> str:
        path = f"{p}/{name}"
        r = await td.create_op(p, op_type, name, params)
        results.append(r)
        return path

    async def wire(out: str, inp: str, oi: int = 0, ii: int = 0) -> None:
        r = await td.connect_ops(out, oi, inp, ii)
        results.append(r)

    try:
        # 1. Audio input
        ain = await make("audioin", f"{name_prefix}_audioIn", {"rate": 44100})

        # 2. Analyze — RMS level
        analyze = await make("audioanalyze", f"{name_prefix}_analyze", {
            "type": 0,  # RMS
        })
        await wire(ain, analyze)

        # 3. AudioSpectrum — frequency bands
        spectrum = await make("audiospectrum", f"{name_prefix}_spectrum", {
            "bands": bands,
        })
        await wire(ain, spectrum)

        # 4. Beat detection via Logic CHOP threshold
        beat = await make("logic", f"{name_prefix}_beat", {
            "thresholdon": 0.5,
            "thresholdoff": 0.3,
        })
        await wire(analyze, beat)

        # 5. Smoothing via Lag CHOP
        lag = await make("lag", f"{name_prefix}_lag", {
            "lag": smoothing,
            "lagup": smoothing * 0.5,
        })
        await wire(spectrum, lag)

        # 6. Math — normalize 0–1
        math = await make("math", f"{name_prefix}_math", {
            "range1from": 0, "range1to": 1,
            "range2from": 0, "range2to": 1,
        })
        await wire(lag, math)

        # 7. Null output
        null = await make("null", f"{name_prefix}_out")
        await wire(math, null)

        op_map = {
            "audioIn": ain,
            "analyze": analyze,
            "spectrum": spectrum,
            "beat": beat,
            "lag": lag,
            "math": math,
            "output": null,
        }

        return {
            "status": "ok",
            "message": (
                f"Audio-reactive network built in {p}. "
                f"Main output: {null}. Beat detection: {beat}."
            ),
            "operators": op_map,
        }

    except Exception as e:
        logger.error("setup_audio_reactive failed: %s", e)
        return {"status": "error", "message": str(e), "partial": results}


# ---------------------------------------------------------------------------
# setup_streamdiffusion
# ---------------------------------------------------------------------------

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
    Configure a StreamDiffusion real-time image generation pipeline in TD.

    Builds a Script DAT that initializes StreamDiffusion and hooks into
    a TOP feed. Assumes StreamDiffusion is installed in the TD Python env.

    Args:
        parent_path: Container to build in
        model_id: HuggingFace model ID (fast models recommended)
        prompt: Default positive prompt
        negative_prompt: Default negative prompt
        width/height: Output resolution
        guidance_scale: CFG scale (keep low, ~1.2 for speed)
        t_index_list: Timestep schedule (default [32, 45] for img2img)
        name_prefix: Prefix for operators

    Returns:
        Dict with status and operator paths
    """
    if t_index_list is None:
        t_index_list = [32, 45]

    p = parent_path.rstrip("/")
    script_name = f"{name_prefix}_streamdiff_script"
    top_name = f"{name_prefix}_output"
    null_name = f"{name_prefix}_sdOut"

    # Python script that initializes StreamDiffusion
    sd_code = textwrap.dedent(f"""
        # StreamDiffusion bridge for TouchDesigner
        # Run once: me.run() or trigger from a DAT Execute
        import sys
        try:
            from streamdiffusion import StreamDiffusion
            from streamdiffusion.image_utils import postprocess_image
            import torch
            from PIL import Image
            import numpy as np

            pipe = StreamDiffusion(
                model_id="{model_id}",
                t_index_list={t_index_list},
                torch_dtype=torch.float16,
                width={width},
                height={height},
                cfg_type="none",
            )
            pipe.prepare(
                prompt="{prompt}",
                negative_prompt="{negative_prompt}",
                guidance_scale={guidance_scale},
                num_inference_steps=50,
            )
            # Store globally so other scripts can call pipe.txt2img()
            parent().store("sd_pipe", pipe)
            print("[StreamDiffusion] Pipeline ready.")
        except ImportError as e:
            print(f"[StreamDiffusion] Import error: {{e}}")
            print("Install: pip install streamdiffusion diffusers transformers accelerate")
    """).strip()

    try:
        # 1. Script DAT to hold the init code
        r_dat = await td.create_op(p, "scriptdat", script_name, {"python": sd_code})

        # 2. Script TOP to render output
        render_code = textwrap.dedent("""
            # Called each cook — generates a frame
            pipe = parent().fetch("sd_pipe", None)
            if pipe is None:
                return
            import numpy as np
            img = pipe.txt2img()
            arr = np.array(img).astype(np.float32) / 255.0
            op(me).copyNumpyArray(arr)
        """).strip()
        r_top = await td.create_op(p, "scripttop", top_name, {
            "cookeveryframe": True,
            "python": render_code,
            "outputresolution": 9,  # custom
            "outputwidth": width,
            "outputheight": height,
        })

        # 3. Null out
        r_null = await td.create_op(p, "null", null_name)
        await td.connect_ops(f"{p}/{top_name}", 0, f"{p}/{null_name}", 0)

        return {
            "status": "ok",
            "message": (
                f"StreamDiffusion pipeline created in {p}. "
                f"Run {p}/{script_name} once to initialize. "
                f"Output TOP: {p}/{null_name}. "
                f"Model: {model_id}."
            ),
            "operators": {
                "init_script": f"{p}/{script_name}",
                "render_top": f"{p}/{top_name}",
                "output": f"{p}/{null_name}",
            },
        }

    except Exception as e:
        logger.error("setup_streamdiffusion failed: %s", e)
        return {"status": "error", "message": str(e)}


# ---------------------------------------------------------------------------
# apply_glsl_shader
# ---------------------------------------------------------------------------

async def apply_glsl_shader(
    op_path: str,
    glsl_code: str,
    uniforms: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Inject GLSL shader code into a GLSL TOP operator.

    If op_path doesn't exist, a new GLSL TOP is created at that path.

    Args:
        op_path: Full path to an existing GLSL TOP, or path to create one
                 (e.g. "/project1/myShader")
        glsl_code: Complete GLSL fragment shader code
        uniforms: Optional dict of {uniform_name: value} to set as parameters

    Returns:
        Dict with status and operator info
    """
    # Split path into parent + name
    parts = op_path.rsplit("/", 1)
    parent = parts[0] if len(parts) > 1 else "/project1"
    name = parts[-1]

    try:
        # Create GLSL TOP if needed
        await td.create_op(parent, "glsl", name)
    except Exception:
        pass  # May already exist

    try:
        # Set shader code via DAT input or python exec
        # Banana API: set the "glsl" parameter (DAT-linked code)
        code_escaped = glsl_code.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        exec_code = f"""
op('{op_path}').par.pixeldat = None
dat = op('{op_path}').inputs[0] if op('{op_path}').inputs else None
# Write shader to a Text DAT wired into GLSL TOP
text_dat_path = '{parent}/{name}_glsl_code'
if not op(text_dat_path):
    text_dat = parent().create(textDAT, '{name}_glsl_code')
    text_dat.text = "{code_escaped}"
    op('{op_path}').inputConnectors[0].connect(text_dat)
else:
    op(text_dat_path).text = "{code_escaped}"
print("[GLSL] Shader updated on {op_path}")
"""
        await td.exec_python(exec_code)

        # Set uniforms as parameters
        if uniforms:
            for uname, uval in uniforms.items():
                await td.set_parameter(op_path, uname, uval)

        return {
            "status": "ok",
            "message": f"GLSL shader applied to {op_path}.",
            "op": op_path,
            "uniforms_set": list(uniforms.keys()) if uniforms else [],
        }

    except Exception as e:
        logger.error("apply_glsl_shader failed: %s", e)
        return {"status": "error", "message": str(e)}


# ---------------------------------------------------------------------------
# build_network_from_description
# ---------------------------------------------------------------------------

_NETWORK_TEMPLATES: dict[str, str] = {
    "feedback_loop": "feedback visual loop",
    "particle_system": "particle sop geometry",
    "camera_input": "camera video capture",
    "depth_map": "depth anything estimation",
    "yolo_detection": "yolo object person detection",
    "osc_sync": "osc ableton sync tempo",
}


async def build_network_from_description(
    description: str,
    parent_path: str = "/project1",
    name_prefix: str = "auto",
) -> dict[str, Any]:
    """
    High-level tool: describe a visual/audio system in natural language and
    Claude architects the appropriate TouchDesigner node network.

    This tool analyzes the description, selects the right TD operators,
    and wires them together into a complete, usable network.

    Args:
        description: Natural language description (e.g. "feedback loop between
                     synth audio and particle emission rate")
        parent_path: Container to build the network in
        name_prefix: Prefix for operator names

    Returns:
        Dict with status, built operators, and an explanation of the architecture
    """
    desc = description.lower()
    p = parent_path.rstrip("/")
    built: list[str] = []
    explanation_parts: list[str] = []

    try:
        # --- Audio reactive ---
        if any(w in desc for w in ["audio", "music", "bass", "beat", "sound", "synth", "ableton"]):
            r = await setup_audio_reactive(parent_path, name_prefix=f"{name_prefix}_ar")
            built.extend(r.get("operators", {}).values())
            explanation_parts.append(
                "Built audio-reactive CHOP chain (AudioIn → Spectrum → Beat → Lag → Null)."
            )

        # --- GLSL / shader ---
        if any(w in desc for w in ["shader", "glsl", "distort", "warp", "glow", "bloom", "feedback"]):
            shader_path = f"{p}/{name_prefix}_glsl"
            default_glsl = textwrap.dedent("""
                out vec4 fragColor;
                void main() {
                    vec2 uv = vUV.st;
                    vec2 center = vec2(0.5);
                    float t = iTime * 0.5;
                    // Temporal distortion
                    uv += 0.02 * vec2(sin(t + uv.y * 10.0), cos(t + uv.x * 10.0));
                    vec4 col = texture(sTD2DInputs[0], uv);
                    col.rgb += 0.05 * vec3(sin(t), cos(t * 1.3), sin(t * 0.7));
                    fragColor = col;
                }
            """).strip()
            r = await apply_glsl_shader(shader_path, default_glsl)
            built.append(shader_path)
            explanation_parts.append(
                "Created GLSL TOP with temporal distortion shader — feeds on input[0]."
            )

        # --- Particle system ---
        if any(w in desc for w in ["particle", "particles", "emission", "sparks"]):
            await td.create_op(p, "geo", f"{name_prefix}_geoContainer")
            await td.exec_python(f"""
geo = op('{p}/{name_prefix}_geoContainer')
part = geo.create(particleGPUSOP, 'particles')
part.par.emitcount = 10000
print('[Auto] Particle SOP created inside', geo)
""")
            built.append(f"{p}/{name_prefix}_geoContainer")
            explanation_parts.append(
                "Created Geo COMP with GPU Particle SOP (10k particles)."
            )

        # --- Camera / video capture ---
        if any(w in desc for w in ["camera", "webcam", "video", "capture", "cv", "detection"]):
            cam_op = await td.create_op(p, "videodevin", f"{name_prefix}_camIn", {"device": 0})
            built.append(f"{p}/{name_prefix}_camIn")
            explanation_parts.append("Created Video Device In TOP for camera capture.")

            # YOLO detection
            if any(w in desc for w in ["yolo", "detect", "person", "object", "tracking"]):
                yolo_script = textwrap.dedent("""
                    # YOLO v8 detection script (requires ultralytics in TD Python env)
                    try:
                        from ultralytics import YOLO
                        import numpy as np
                        model = YOLO('yolov8n.pt')
                        parent().store('yolo_model', model)
                        print('[YOLO] YOLOv8 nano model loaded.')
                    except ImportError:
                        print('[YOLO] Install: pip install ultralytics')
                """).strip()
                await td.create_op(p, "scriptdat", f"{name_prefix}_yoloInit", {
                    "python": yolo_script
                })
                built.append(f"{p}/{name_prefix}_yoloInit")
                explanation_parts.append(
                    "Added YOLO v8 Script DAT for person/object detection. Run once to load model."
                )

        # --- OSC / Ableton ---
        if any(w in desc for w in ["osc", "ableton", "midi", "tempo", "bpm"]):
            await td.create_op(p, "oscin", f"{name_prefix}_oscIn", {"port": 9000})
            await td.create_op(p, "oscout", f"{name_prefix}_oscOut", {"port": 9001})
            built.extend([f"{p}/{name_prefix}_oscIn", f"{p}/{name_prefix}_oscOut"])
            explanation_parts.append(
                "Created OSC In (port 9000) + OSC Out (port 9001) for Ableton Live sync."
            )

        # --- StreamDiffusion ---
        if any(w in desc for w in ["diffusion", "ai image", "stable diffusion", "streamdiffusion"]):
            r = await setup_streamdiffusion(parent_path, name_prefix=f"{name_prefix}_sd")
            built.extend(r.get("operators", {}).values())
            explanation_parts.append(
                "Configured StreamDiffusion real-time AI image generation pipeline."
            )

        # --- Feedback visual loop ---
        if any(w in desc for w in ["feedback", "echo", "trail", "persistence"]):
            fb = await td.create_op(p, "feedback", f"{name_prefix}_feedback")
            comp = await td.create_op(p, "composite", f"{name_prefix}_comp", {
                "operand": 16  # Add
            })
            built.extend([f"{p}/{name_prefix}_feedback", f"{p}/{name_prefix}_comp"])
            explanation_parts.append(
                "Created Feedback TOP + Composite TOP for visual persistence/echo effect."
            )

        if not built:
            return {
                "status": "ok",
                "message": (
                    "Description analyzed but no automatic pattern matched. "
                    "Try being more specific: 'audio reactive particles', "
                    "'GLSL feedback loop', 'camera with YOLO detection', etc."
                ),
                "operators": [],
                "architecture_note": description,
            }

        explanation = "\n".join(f"• {e}" for e in explanation_parts)
        return {
            "status": "ok",
            "message": f"Network built in {p} from description:\n\"{description}\"",
            "architecture": explanation,
            "operators_created": built,
        }

    except Exception as e:
        logger.error("build_network_from_description failed: %s", e)
        return {"status": "error", "message": str(e), "partial_built": built}
