# Cities: Skylines Asset Extractor

A set of Python tools and a visual GUI for extracting Colossal Raw Package (`.crp`) files and automatically decoding Unity Engine geometry boundary payloads (`.bin`) into readable wavefront objects (`.obj`) and associated `.png` / `.dds` texture images.

## Features
- Full extraction of `.crp` metadata headers, payloads, and textures.
- Automated dynamic `ClassID 43` binary mesh serialization overrides ensuring valid geometry builds even when standard UnityPy logic fails.
- Cross-platform graphical user interface (`gui.py`) leveraging pure Python Tkinter so there are no heavy external UI framework dependencies.

## Prerequisites

- [Python 3.10+](https://www.python.org/downloads/)
- You must install the `UnityPy` underlying library.

```bash
pip install -r requirements.txt
```

## Usage

### Using the Visual Tool (Recommended)
You can visually launch the tool natively by executing:
```bash
python gui.py
```
1. Select your `.crp` file and visually specify where you want the resulting files extracted.
2. Hit **Extract Package**.
3. Now point the secondary tool tab to the extracted folder containing any raw `.bin` geometry chunks, and hit **Decode Meshes**. Visual consoles capture precisely what happens behind the scenes.

### Command Line Overrides
If you just want to run actions locally from the command line without visual overheads:
```bash
# Extract .crp file
python extract_crp.py <file.crp> --output-dir ./Extracted_Assets
# Process Mesh Boundaries in resulting folder
python decode_mesh_bin.py ./Extracted_Assets
```

## Notice
Models correctly parsed into standard formats (.obj) maintain their strict UV maps, but due to Unity's flipped DXT5/PNG orientations, remember you may need to **vertically flip your output textures** dynamically in your editor if importing to a standard viewer (like Blender).
