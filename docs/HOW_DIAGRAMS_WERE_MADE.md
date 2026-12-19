# How the block diagrams were made without MATLAB

GitHub shows `.slx` files as binary, so visitors cannot see the block diagrams without MATLAB. To make the project easy to read, the diagrams were rebuilt from the model files themselves.

## What an .slx file is

An `.slx` file is a zip package. You can rename it to `.zip` and open it. Inside, `simulink/systems/*.xml` has one XML file per diagram (the top level and every subsystem). Each file lists:

- every block: type, name, position on the canvas, and parameters (gain values, step times, FIR coefficients and so on),
- every signal line: source port, destination port(s) and the route points.

So the structure of the model can be read without MATLAB.

## What `tools/slx_to_diagrams.py` does

```
pip install matplotlib
python tools/slx_to_diagrams.py DVL_Project/dvl_model3.slx docs/images/diagrams/dvl_model3
```

It reads the XML directly from the `.slx` file (the file is only read, never changed), redraws each diagram as PNG and SVG using the saved block positions and wire routes, and writes `overview.md`, a table of every block with its main parameters.

## Checks that were done

- The redrawn top level of `dvl_model3` and `dvl_model2` was compared with real Simulink screenshots taken earlier. The layout, block names and wiring matched.
- The connections of `dvl_model3` were read from the XML and used for the Mermaid diagram in the README.

## Limits (please read)

- These are **redrawings**, not official Simulink screenshots. Block icons are simplified (for example the Switch block is drawn as a plain box with the text "switch").
- Wires near some ports can be routed slightly differently from Simulink.
- It does not simulate anything. The numerical results come from the original Simulink runs, shown in the result plots.
- The real screenshots in `docs/images/screenshots` are the exact Simulink view.
