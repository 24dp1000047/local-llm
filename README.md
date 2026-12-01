# Qwen3 4B — Scientific & Visual Glass UI

A ChatGPT-inspired frosted-glass local web interface built for **Qwen3 4B**, tailored for scientific, electronics, physics, chemistry, and engineering answers with rich visual components.

## Features
- **Glassmorphism ChatGPT-Style UI**: Dark obsidian backdrop with ambient aurora lighting, frosted-glass sidebar, floating pill composer (`+ Send a message` with image upload & voice input), and scroll-to-bottom button.
- **Visual Component Cards**: Automatically renders structured parts/concept lists with crisp SVG component thumbnails (diodes, resistors, breadboards, 5V DC supplies, capacitors, atoms, molecules, DNA, waves, lenses, etc.).
- **Scientific Rendering**:
  - **KaTeX** for inline (`$...$`) and display (`$$...$$`) equations
  - **Mermaid** for circuit flows, pathways, and system diagrams
  - **Chart.js** for frequency response curves and quantitative plots
  - **Inline SVG** for custom schematics
  - **Qwen3 `<think>` Reasoning** collapsible accordion + `/no_think` toggle
- **Local Backends**:
  - **Ollama** (`http://localhost:11434`, model `qwen3:4b`)
  - **OpenAI-compatible** local servers (LM Studio, `llama.cpp` server, vLLM)
  - **Built-in Demo Mode** to preview the scientific visual UI immediately even before downloading the model.

## Running Locally

1. **Install Ollama & pull Qwen3 4B** (for live local inference):
   ```bash
   ollama pull qwen3:4b
   ```
2. **Start the UI**:
   Double-click `start.bat` or run:
   ```bash
   python -m uvicorn app:app --host 127.0.0.1 --port 8000
   ```
3. Open **http://127.0.0.1:8000** in your browser.
