# BeamUtil - Quick Start Guide with `uv`

This guide shows you how to set up and run BeamUtil using `uv`, a fast Python package installer and resolver.

## Prerequisites

Install `uv` if you haven't already:

**Windows:**
```bash
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Setup Steps

### 1. Navigate to Project Directory

```bash
cd D:\myproject\BeamUtil
```

### 2. Create Virtual Environment

```bash
uv venv
```

This creates a `.venv` directory in your project folder.

### 3. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
uv pip install -r requirements.txt
```

`uv` will install all required packages much faster than standard `pip`.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will automatically open in your default web browser at `http://localhost:8501`.

## Run Tests

With the virtual environment activated:

```bash
pytest tests/test_solver.py -v
```

## Deactivate Virtual Environment

When you're done:

```bash
deactivate
```

## One-Line Setup (After `uv` is installed)

```bash
cd D:\myproject\BeamUtil && uv venv && .venv\Scripts\Activate.ps1 && uv pip install -r requirements.txt && streamlit run app.py
```

**For Linux/macOS:**
```bash
cd D:\myproject\BeamUtil && uv venv && source .venv/bin/activate && uv pip install -r requirements.txt && streamlit run app.py
```

## Why Use `uv`?

- ⚡ **10-100x faster** than pip
- 🔒 **Better dependency resolution**
- 📦 **Smaller disk footprint**
- 🎯 **Drop-in replacement** for pip

## Troubleshooting

### Issue: `uv: command not found`
**Solution:** Restart your terminal after installing `uv`, or add it to your PATH manually.

### Issue: `Activate.ps1 cannot be loaded` (Windows)
**Solution:** Run this command in PowerShell as Administrator:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: Port 8501 already in use
**Solution:** Stop the existing Streamlit process or use a different port:
```bash
streamlit run app.py --server.port 8502
```

## Alternative: Using `uv run` (No Activation Needed)

`uv` can manage the virtual environment automatically:

```bash
# Install dependencies
uv pip install -r requirements.txt

# Run without activating
uv run streamlit run app.py

# Run tests without activating
uv run pytest tests/test_solver.py -v
```

## Next Steps

Once the app is running:

1. Define your beam length
2. Add supports (Pin, Roller, or Fixed)
3. Add loads (Point Loads, UDL, or Point Moments)
4. Click "Calculate SFD & BMD"
5. View diagrams and download results to Excel

Enjoy using BeamUtil! 🔧
