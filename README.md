# Scripts4nep

A Python package for NEP (Neuroevolution Potential) workflow automation, providing tools for data preprocessing, augmentation, analysis, and specialized workflows.

## 🎯 Features

- **Data Preprocessing**: Convert between VASP, LAMMPS, and XYZ formats
- **Structure Augmentation**: Perturb atomic positions and cell parameters
- **Training/Test Splitting**: FPS-based dataset separation
- **Result Analysis**: RMSE plotting and diagnostic tools
- **Specialized Workflows**: NEMD, interface construction, VASP post-processing

## 📦 Installation

### From source

```bash
# Clone the repository
git clone https://github.com/yourusername/Scripts4nep.git
cd Scripts4nep

# Install in development mode
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

### Dependencies

Core dependencies:
- numpy >= 1.20.0
- matplotlib >= 3.3.0
- ase >= 3.22.0
- ovito >= 3.7.0
- dpdata >= 0.2.0
- pandas >= 1.3.0
- openpyxl >= 3.0.0

**Note**: OVITO installation may require conda:
```bash
conda install -c conda-forge ovito
```

## 🚀 Quick Start

After installation, you can use the command-line tools:

### 1. RMSE Plotting

Generate diagnostic plots for NEP training results:

```bash
# Use default file names in current directory
nep-rmse-plot

# Specify custom file paths
nep-rmse-plot -e energy_test.out -f force_test.out -v virial_test.out -l loss.out

# Save plot to file without displaying
nep-rmse-plot -o nep_results.png --no-show

# Use files from a different directory
nep-rmse-plot -d ./nep_output/
```

### 2. Structure Perturbation

Generate perturbed structures for training data augmentation:

```bash
# Generate 100 structures with default perturbations
nep-perturb -i POSCAR -o perturbed_structures

# Generate 50 structures with custom perturbations
nep-perturb -i POSCAR -o output -n 50 -c 0.05 -a 0.2

# Cell perturbation: -c 0.1 means ±10% variation
# Atom perturbation: -a 0.1 means max 0.1 Å displacement
```

**⚠️ Important**: Perturbed structures should be relaxed before single-point calculations!

### 3. XDATCAR Conversion

Convert VASP AIMD trajectories to POSCAR files:

```bash
# Single file mode: Extract every 10th frame
nep-convert-xdatcar -i XDATCAR -o output -n 10

# Extract frames 100-500 with interval 20
nep-convert-xdatcar -i XDATCAR -o output -n 20 --start 100 --end 500

# Batch mode: Process multiple folders
nep-convert-xdatcar --batch -d nvt-300 nvt-600 nvt-900 \
    -n 20 20 10 -o batch_output
```

### 4. FPS Dataset Separation

Separate training and test sets after FPS sampling:

```bash
# Single pair mode
nep-fps-separator -l train-REAL.xyz -s train-fps.xyz -o train_only.xyz

# Batch mode: Process all matching pairs
nep-fps-separator --batch

# Batch mode with custom suffixes
nep-fps-separator --batch -d ./data \
    --fps-suffix "-test.xyz" --real-suffix "-all.xyz"
```

## 📁 Project Structure

```
scripts4nep/
├── preprocessing/          # Data format conversions
│   ├── convert_xdatcar.py  # XDATCAR → POSCAR
│   ├── xyz2poscar.py       # XYZ → POSCAR
│   └── xyz_to_lammps.py    # XYZ → LAMMPS data
├── augmentation/           # Data augmentation
│   ├── perturb_structure.py  # Structure perturbation
│   └── scale_lattice.py      # Lattice scaling
├── analysis/               # Result analysis
│   ├── rmse_plot.py        # RMSE diagnostic plots
│   ├── force_filter.py     # Force-based filtering
│   └── structure_dedup.py  # Structure deduplication
├── sampling/               # Dataset sampling
│   ├── fps_separator.py    # FPS-based train/test split
│   └── train_test_split.py # Random train/test split
├── workflow/               # Specialized workflows
│   ├── nemd/               # NEMD analysis
│   ├── interface/          # Interface construction
│   └── vasp_postprocess/   # VASP post-processing
└── utils/                  # Common utilities
    ├── file_io.py          # File I/O with error handling
    └── logger.py           # Unified logging
```

## 📖 Usage Examples

### Python API

You can also use the package as a Python library:

```python
from scripts4nep.analysis.rmse_plot import load_nep_data, plot_nep_results
from scripts4nep.augmentation.perturb_structure import perturb_structure
from pathlib import Path

# Load and plot NEP results
energy, force, virial, loss = load_nep_data(
    Path("energy_test.out"),
    Path("force_test.out"),
    Path("virial_test.out"),
    Path("loss.out")
)
plot_nep_results(energy, force, virial, loss, output_file="results.png")

# Generate perturbed structures
perturb_structure(
    input_file=Path("POSCAR"),
    output_dir=Path("perturbed"),
    num_structures=100,
    cell_pert_fraction=0.1,
    atom_pert_distance=0.1
)
```

## 🔧 Development

### Running Tests

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=scripts4nep
```

### Code Style

This project uses:
- `black` for code formatting
- `flake8` for linting
- `mypy` for type checking

```bash
black scripts4nep/
flake8 scripts4nep/
mypy scripts4nep/
```

## 📝 Migration Guide

If you're migrating from the old script-based workflow:

| Old Script | New Command | Notes |
|------------|-------------|-------|
| `rmse4nep.py` | `nep-rmse-plot` | Now supports CLI arguments |
| `dpdataperturbposcar.py` | `nep-perturb` | Parameterized, better error handling |
| `convert_XDATCAR2POSCAR*.py` | `nep-convert-xdatcar` | Merged single/batch modes |
| `separateXYZafterFPS_*.py` | `nep-fps-separator` | Unified single/batch processing |

All new tools support `--help` for detailed usage information.

## ⚠️ Important Notes

1. **Structure Perturbation**: Always relax perturbed structures before single-point calculations
2. **OVITO Installation**: May require conda for proper installation
3. **File Paths**: All tools now accept command-line arguments instead of hardcoded paths
4. **Logging**: Use `--debug` flag for detailed logging output

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Submit a pull request

## 📄 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

This package consolidates and refactors scripts originally developed for NEP training workflows, with improvements in:
- Code organization and modularity
- Error handling and user feedback
- Command-line interface design
- Documentation and testing

## 📚 References

- [NEP (Neuroevolution Potential)](https://github.com/brucefan1983/GPUMD)
- [dpdata](https://github.com/deepmodeling/dpdata)
- [ASE (Atomic Simulation Environment)](https://wiki.fysik.dtu.dk/ase/)
- [OVITO](https://www.ovito.org/)
