# BeamUtil - Beam Analysis Tool

A modular web-based beam analysis tool for generating Shear Force Diagrams (SFD) and Bending Moment Diagrams (BMD).

## Project Structure

```
BeamUtil/
├── app.py                  # Main Streamlit UI
├── beam_solver.py          # Core structural analysis (StructuralBeam class)
├── plotting.py             # Matplotlib plotting functions
├── utils.py                # Helper functions (Excel export)
├── requirements.txt        # Python dependencies
├── tests/
│   └── test_solver.py     # Unit tests for beam solver
└── README.md              # This file
```

## Installation

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
streamlit run app.py
```

## Run Tests

```bash
cd tests
pytest test_solver.py -v
```

Or from the root directory:

```bash
pytest tests/test_solver.py -v
```

## Features

- **Beam Definition**: Define beam length
- **Supports**: Add Pin, Roller, and Fixed supports
- **Loads**:
  - Point Loads
  - Uniformly Distributed Loads (UDL)
  - Point Moments
- **Analysis**: Generate SFD and BMD diagrams
- **Export**: Download results to Excel (.xlsx)
- **Reactions**: View calculated reaction forces and moments
- **Debug Mode**: Enable detailed logging for troubleshooting

## Supported Beam Configurations

### ✅ Statically Determinate Beams (Fully Supported)

- **Cantilever**: Single Fixed support (3 reactions)
- **Simply-Supported**: Pin + Roller (3 reactions)
- **Two-Pin Beam**: Pin + Pin (with proper constraints)

### ⚠️ Statically Indeterminate Beams (Limited Support)

Beams with **more than 3 reactions** (e.g., Fixed + Pin, Fixed + Roller) are **statically indeterminate**.

**Current behavior:**
- App will **attempt to solve** these configurations
- A **warning message** will be displayed
- Results **may be unreliable** due to SymPy limitations

**For accurate indeterminate analysis**, consider:
- Specialized FEA software (SAP2000, ETABS, STAAD.Pro)
- Python libraries: `anastruct`, `PyNite`, `OpenSeesPy`

See [INDETERMINATE_BEAMS.md](INDETERMINATE_BEAMS.md) for technical details.

## Technology Stack

- **Solver**: SymPy (continuum_mechanics.beam module)
- **Frontend**: Streamlit
- **Plotting**: Matplotlib
- **Data Export**: pandas + openpyxl
- **Testing**: pytest

## Architecture

The application follows a modular architecture with separation of concerns:

1. **beam_solver.py**: Contains the `StructuralBeam` class that wraps SymPy's beam analysis
2. **plotting.py**: Handles all Matplotlib visualization
3. **utils.py**: Provides utility functions like Excel export
4. **app.py**: Streamlit UI and state management (orchestrates the other modules)

## Example Usage (API)

```python
from beam_solver import StructuralBeam
from plotting import create_plots
from utils import generate_excel_download

# Create beam
beam = StructuralBeam(length=10.0)

# Add supports and loads
beam.add_support(0, 'pin')
beam.add_support(10, 'roller')
beam.add_load('point', -10, 5)  # -10kN at 5m

# Solve
reactions = beam.solve()

# Get plot data
df = beam.get_plot_data()

# Create plots
fig = create_plots(df)

# Export to Excel
buffer = generate_excel_download(df)
```
