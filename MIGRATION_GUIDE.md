# Migration Guide: From Scripts to Package

This guide helps you transition from the old script-based workflow to the new `scripts4nep` package.

## Overview of Changes

### What's New?
- ✅ **Modular structure**: Organized by functionality
- ✅ **Command-line tools**: No more editing Python files
- ✅ **Better error handling**: Friendly error messages
- ✅ **Logging**: Track what's happening
- ✅ **Unified utilities**: Shared code for file I/O and logging
- ✅ **Type hints**: Better code documentation
- ✅ **Installable package**: Use `pip install`

### What's the Same?
- ✅ Same underlying algorithms
- ✅ Same file formats (VASP, LAMMPS, XYZ)
- ✅ Same dependencies (numpy, ase, ovito, dpdata)
- ✅ Compatible with existing workflows

## Installation

### Step 1: Backup Your Work
```bash
# Make sure you have Git initialized
git status

# If not, initialize Git
git init
git add .
git commit -m "Backup before migration"
```

### Step 2: Install the Package
```bash
# From the Scripts4nep directory
pip install -e .
```

### Step 3: Verify Installation
```bash
# Check that commands are available
nep-rmse-plot --help
nep-perturb --help
nep-convert-xdatcar --help
nep-fps-separator --help
```

## Script-by-Script Migration

### 1. rmse4nep.py → nep-rmse-plot

**Old way** (editing the script):
```python
# rmse4nep.py
energy_test = np.loadtxt('energy_test.out')
virial_test = np.loadtxt('virial_test.out')
force_test = np.loadtxt('force_test.out')
loss = np.loadtxt('loss.out')
# ... rest of the code
```

**New way** (command-line):
```bash
# Default files in current directory
nep-rmse-plot

# Custom file paths
nep-rmse-plot -e my_energy.out -f my_force.out -v my_virial.out -l my_loss.out

# Save to file
nep-rmse-plot -o results.png --no-show

# Files in another directory
nep-rmse-plot -d ./nep_run_001/
```

**Benefits**:
- No need to edit Python code
- Can process multiple directories easily
- Better error messages if files are missing
- Can save plots automatically

---

### 2. dpdataperturbposcar.py → nep-perturb

**Old way**:
```python
# dpdataperturbposcar.py
for i in range(100):  # Edit this number
    s = dpdata.System("./POSCAR").perturb(
        pert_num=1,
        cell_pert_fraction=0.1,  # Edit this
        atom_pert_distance=0.1,  # Edit this
        atom_pert_style="normal",
    )
    # ... rest of the code
```

**New way**:
```bash
# Default: 100 structures, 10% cell, 0.1 Å atom
nep-perturb -i POSCAR -o perturbed

# Custom parameters
nep-perturb -i POSCAR -o output -n 50 -c 0.05 -a 0.2

# Different input file
nep-perturb -i CONTCAR -o perturbed_contcar -n 200
```

**Benefits**:
- Easy to experiment with different parameters
- No risk of accidentally committing modified code
- Progress logging
- Better error handling

---

### 3. convert_XDATCAR2POSCAR*.py → nep-convert-xdatcar

**Old way** (two separate scripts):
```python
# convert_XDATCAR2POSCAR.py - for single folder
input_file = "XDATCAR"
frame_interval = 5  # Edit this
output_folder = "POSCAR_output"

# convert_XDACAR2POSCAR_enhance.py - for multiple folders
input_folders = ["./nvt-300", "./nvt-600", "./nvt-900"]  # Edit this
frame_intervals = {
    "./nvt-300": 200,  # Edit these
    "./nvt-600": 20,
    "./nvt-900": 20,
}
```

**New way** (one unified tool):
```bash
# Single folder mode
nep-convert-xdatcar -i XDATCAR -o output -n 10

# Batch mode with same interval
nep-convert-xdatcar --batch -d nvt-300 nvt-600 nvt-900 -n 20 -o output

# Batch mode with different intervals
nep-convert-xdatcar --batch -d nvt-300 nvt-600 nvt-900 -n 200 20 20 -o output

# Using a config file (recommended for complex setups)
nep-convert-xdatcar --batch --config batch_config.json -o output
```

**Config file example** (`batch_config.json`):
```json
{
  "folders": ["nvt-300", "nvt-600", "nvt-900", "npt-300", "npt-600", "npt-900"],
  "intervals": {
    "nvt-300": 200,
    "nvt-600": 20,
    "nvt-900": 20,
    "npt-300": 40,
    "npt-600": 40,
    "npt-900": 40
  },
  "output_dir": "batch_output",
  "start_frame": 0
}
```

**Benefits**:
- Single tool for both use cases
- Config file for complex batch jobs
- Progress tracking
- Better error messages

---

### 4. separateXYZafterFPS_*.py → nep-fps-separator

**Old way** (two separate scripts):
```python
# separateXYZafterFPS_singlepair.py
file_large = "large_modules.xyz"  # Edit this
file_small = "small_modules.xyz"  # Edit this
output_file = "unique_modules.xyz"  # Edit this

# separateXYZafterFPS_polypair.py
# Automatically processes all *-fps.xyz and *-REAL.xyz pairs
```

**New way**:
```bash
# Single pair mode
nep-fps-separator -l train-REAL.xyz -s train-fps.xyz -o train_only.xyz

# Batch mode (auto-detect pairs)
nep-fps-separator --batch

# Batch mode with custom suffixes
nep-fps-separator --batch -d ./data \
    --fps-suffix "-test.xyz" \
    --real-suffix "-all.xyz" \
    --output-suffix "_train.xyz"
```

**Benefits**:
- Unified interface for both modes
- Flexible file naming patterns
- Progress tracking for large files
- Summary statistics

---

## Common Patterns

### Pattern 1: Processing Multiple Directories

**Old way**:
```bash
cd nvt-300
python ../rmse4nep.py
cd ../nvt-600
python ../rmse4nep.py
cd ../nvt-900
python ../rmse4nep.py
```

**New way**:
```bash
for dir in nvt-300 nvt-600 nvt-900; do
    nep-rmse-plot -d $dir -o ${dir}_results.png --no-show
done
```

### Pattern 2: Batch Processing with Different Parameters

**Old way**: Edit script, run, edit again, run again...

**New way**: Use a shell script or config file
```bash
#!/bin/bash
# process_all.sh

# Generate perturbed structures with different parameters
nep-perturb -i POSCAR_300K -o pert_300K -n 100 -c 0.1 -a 0.1
nep-perturb -i POSCAR_600K -o pert_600K -n 100 -c 0.15 -a 0.15
nep-perturb -i POSCAR_900K -o pert_900K -n 100 -c 0.2 -a 0.2

# Convert XDATCAR files
nep-convert-xdatcar --batch --config batch_config.json -o scf_input

# Separate training and test sets
nep-fps-separator --batch -d ./datasets
```

### Pattern 3: Debugging

**Old way**: Add `print()` statements, run, remove them

**New way**: Use `--debug` flag
```bash
# Enable detailed logging
nep-rmse-plot --debug

# Or set logging level in Python
from scripts4nep.utils.logger import setup_logger
import logging

logger = setup_logger(__name__, level=logging.DEBUG)
```

## Troubleshooting

### Issue: "Command not found"

**Solution**: Make sure the package is installed
```bash
pip install -e .

# Or reinstall
pip uninstall scripts4nep
pip install -e .
```

### Issue: "Module not found: scripts4nep"

**Solution**: You're trying to run the old scripts. Use the new commands instead:
```bash
# Don't do this
python rmse4nep.py

# Do this
nep-rmse-plot
```

### Issue: "File not found" errors

**Solution**: The new tools don't assume file locations. Specify them:
```bash
# Old script assumed files in current directory
# New tool requires explicit paths
nep-rmse-plot -e ./results/energy_test.out -f ./results/force_test.out ...
```

### Issue: Import errors in old scripts

**Solution**: Old scripts may have relative imports that don't work anymore. Use the new command-line tools instead, or update imports:
```python
# Old
from utils import something

# New
from scripts4nep.utils import something
```

## Best Practices

### 1. Use Config Files for Complex Workflows

Instead of editing scripts, create config files:
```json
{
  "input_dir": "./raw_data",
  "output_dir": "./processed",
  "parameters": {
    "cell_pert": 0.1,
    "atom_pert": 0.1,
    "num_structures": 100
  }
}
```

### 2. Use Shell Scripts for Pipelines

Create reusable workflows:
```bash
#!/bin/bash
# nep_workflow.sh

set -e  # Exit on error

echo "Step 1: Generate perturbed structures"
nep-perturb -i POSCAR -o perturbed -n 100

echo "Step 2: Convert XDATCAR to POSCAR"
nep-convert-xdatcar --batch --config xdatcar_config.json -o scf_input

echo "Step 3: Separate training and test sets"
nep-fps-separator --batch -d ./datasets

echo "Step 4: Plot results"
nep-rmse-plot -d ./nep_output -o final_results.png

echo "Workflow completed successfully!"
```

### 3. Keep Old Scripts as Reference

Don't delete the old scripts immediately. Keep them in an `old_scripts/` folder for reference:
```bash
mkdir old_scripts
mv *.py old_scripts/  # Move old scripts
mv *.sh old_scripts/  # Move old shell scripts
```

## Getting Help

### Command-line Help
```bash
# General help
nep-rmse-plot --help
nep-perturb --help
nep-convert-xdatcar --help
nep-fps-separator --help
```

### Python API Documentation
```python
from scripts4nep.analysis import rmse_plot
help(rmse_plot.plot_nep_results)
```

### Debugging
```bash
# Enable debug logging
nep-rmse-plot --debug

# This will show:
# - File paths being accessed
# - Data being loaded
# - Processing steps
# - Any warnings or errors
```

## Summary

| Aspect | Old Way | New Way |
|--------|---------|---------|
| **Configuration** | Edit Python files | Command-line arguments |
| **Reusability** | Copy-paste scripts | Install once, use everywhere |
| **Error handling** | Cryptic tracebacks | Friendly error messages |
| **Logging** | `print()` statements | Structured logging |
| **Documentation** | Comments in code | `--help` and docstrings |
| **Testing** | Manual testing | Automated tests |
| **Maintenance** | Update each script | Update package once |

## Next Steps

1. ✅ Install the package: `pip install -e .`
2. ✅ Try the new commands with `--help`
3. ✅ Convert one workflow at a time
4. ✅ Create shell scripts for common tasks
5. ✅ Keep old scripts as backup
6. ✅ Report issues or suggest improvements

Happy computing! 🚀
