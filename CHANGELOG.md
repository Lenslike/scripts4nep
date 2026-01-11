# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-01-11

### Added
- Initial release of refactored scripts4nep package
- Modular package structure with organized modules
- Command-line tools:
  - `nep-rmse-plot` - NEP training result visualization
  - `nep-perturb` - Structure perturbation generator
  - `nep-convert-xdatcar` - XDATCAR to POSCAR converter
  - `nep-fps-separator` - FPS-based dataset separator
- Unified utilities:
  - `utils/file_io.py` - File I/O with error handling
  - `utils/logger.py` - Unified logging module
- Comprehensive documentation:
  - README with quick start guide
  - Migration guide from old scripts
  - Refactoring plan and summary
- Test framework setup with pytest
- Package installation support via setup.py

### Changed
- Converted hardcoded paths to command-line arguments
- Merged redundant scripts into unified tools
- Improved error handling with friendly messages
- Enhanced logging throughout the codebase

### Removed
- Hardcoded configuration values
- Duplicate code across scripts
- Shell script dependencies (converted to Python)

[0.1.0]: https://github.com/YOUR_USERNAME/scripts4nep/releases/tag/v0.1.0
