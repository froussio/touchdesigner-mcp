# Example Prompts — TouchDesigner MCP Creative Agent

Copy-paste these into Claude when the MCP server is running.

---

## Audio Reactivity

```
Create an audio-reactive particle system that explodes on bass hits.
Build it in /project1 with 50,000 particles and smooth decay.
```

```
Build a spectrum analyzer visual — 16 frequency bands driving individual
vertical bars as TOPs. Map the bars to a gradient from deep blue (bass)
to hot orange (highs).
```

```
Connect my Ableton session tempo to control the noise period on /project1/noiseTOP1.
Use OSC sync — Ableton sends BPM on port 9000.
```

---

## GLSL Shaders

```
Write a GLSL shader that creates temporal distortion — each pixel is offset
by a sine wave based on iTime and its distance from center. Wire it to
/project1/mainVisual.
```

```
Create a feedback loop shader where each frame blends 95% of the previous
frame with 5% new noise. Should create a long visual persistence effect.
```

```
Build a GLSL TOP that makes the visuals react to bass — the fragment shader
reads a CHOP uniform for bass level and distorts the UV coordinates proportionally.
```

---

## AI / ML Integrations

```
Set up StreamDiffusion in /project1 with the prompt
"bioluminescent coral reef, volumetric light, 8k, photorealistic"
at 512x512, using stabilityai/sd-turbo for max speed.
```

```
Configure YOLO v8 person detection on my webcam feed.
When a person is detected, store their bounding box in a Table DAT
so I can drive particle emission from their position.
```

```
Build a Depth Anything V2 pipeline — take the webcam TOP, run depth
estimation, and output a grayscale depth map TOP that I can use for
spatial audio panning in a CHOP.
```

---

## Complete Systems

```
Create an audio-reactive feedback system:
- AudioIn CHOP analyzes bass and treble separately
- Bass drives feedback amount (more bass = more echo)
- Treble drives color shift via a GLSL uniform
- The whole thing feeds into a composite output TOP
```

```
Build a performance system for my live set:
- Camera input with YOLO person tracking
- My position drives particle emission location
- Bass hits trigger color palette changes
- Ableton BPM syncs to noise animation speed
```

```
Make a generative terrain SOP that:
- Uses noise SOP for height displacement
- Audio RMS drives the amplitude
- A GLSL MAT renders it with a lava/heat shader
- Outputs to a render TOP at 1920x1080
```

---

## Utility Commands

```
Show me the full operator tree of /project1
```

```
What is the current FPS and which operators have the highest cook times?
```

```
Save the current project
```

```
Set the period parameter on /project1/noiseTOP1 to 3.5
```

```
Connect /project1/audioReactive_out to /project1/noiseTOP1 input 1
```

```
Delete all operators with "test" in the name from /project1
```

---

## Tips

- Be specific about your artistic intent — Claude will choose the right TD architecture
- Mention target FPS or performance constraints for optimization decisions
- Reference existing operators by path when you want to build on them
- Ask for explanations: "Why did you use a Lag CHOP here instead of a Filter CHOP?"
