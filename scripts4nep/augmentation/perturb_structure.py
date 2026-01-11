#!/usr/bin/env python3
"""
Structure perturbation tool using dpdata.

This script perturbs atomic structures by:
- Randomly displacing atomic positions
- Perturbing cell parameters (lattice constants and angles)

Useful for generating training data for machine learning potentials.
"""

import argparse
import sys
from pathlib import Path
import shutil

import dpdata

from scripts4nep.utils.logger import setup_logger
from scripts4nep.utils.file_io import ensure_file_exists, ensure_dir_exists

logger = setup_logger(__name__)


def perturb_structure(
    input_file: Path,
    output_dir: Path,
    num_structures: int = 100,
    cell_pert_fraction: float = 0.1,
    atom_pert_distance: float = 0.1,
    atom_pert_style: str = "normal",
    copy_original: bool = True
) -> None:
    """
    Generate perturbed structures from an input POSCAR file.

    Args:
        input_file: Path to input POSCAR file
        output_dir: Directory to save perturbed structures
        num_structures: Number of perturbed structures to generate
        cell_pert_fraction: Fraction of cell perturbation (e.g., 0.1 = 10%)
        atom_pert_distance: Maximum atomic displacement in Angstroms
        atom_pert_style: Perturbation style ('normal' or 'uniform')
        copy_original: Whether to copy the original structure to subfolder 0

    Note:
        - Cell perturbation affects both lattice constants and angles
        - Atom perturbation is applied to all atoms
        - Each perturbed structure is saved in a numbered subfolder
        - WARNING: Perturbed structures may not be physically realistic
          and should be relaxed before single-point calculations
    """
    logger.info(f"Starting structure perturbation")
    logger.info(f"Input file: {input_file}")
    logger.info(f"Output directory: {output_dir}")
    logger.info(f"Number of structures: {num_structures}")
    logger.info(f"Cell perturbation: {cell_pert_fraction * 100:.1f}%")
    logger.info(f"Atom perturbation: {atom_pert_distance:.3f} Å")

    # Create output directory
    output_dir = ensure_dir_exists(output_dir, create=True)

    # Copy original structure if requested
    if copy_original:
        original_dir = output_dir / "0"
        original_dir.mkdir(exist_ok=True)
        shutil.copy(input_file, original_dir / "POSCAR")
        logger.info(f"Copied original structure to {original_dir}")

    # Load the structure
    try:
        logger.info("Loading structure with dpdata")
        system = dpdata.System(str(input_file), fmt='vasp/poscar')
    except Exception as e:
        logger.error(f"Failed to load structure: {e}")
        raise ValueError(f"Could not parse {input_file} as VASP POSCAR format")

    # Generate perturbed structures
    logger.info(f"Generating {num_structures} perturbed structures...")

    for i in range(num_structures):
        try:
            # Perturb the structure
            perturbed = system.perturb(
                pert_num=1,
                cell_pert_fraction=cell_pert_fraction,
                atom_pert_distance=atom_pert_distance,
                atom_pert_style=atom_pert_style,
            )

            # Create output directory for this structure
            struct_dir = output_dir / str(i + 1)
            struct_dir.mkdir(exist_ok=True)

            # Save perturbed structure
            perturbed.to_vasp_poscar(str(struct_dir / "POSCAR"))

            if (i + 1) % 10 == 0:
                logger.info(f"Generated {i + 1}/{num_structures} structures")

        except Exception as e:
            logger.error(f"Error generating structure {i + 1}: {e}")
            continue

    logger.info(f"Successfully generated {num_structures} perturbed structures")
    logger.warning(
        "IMPORTANT: Perturbed structures should be relaxed before "
        "single-point calculations to ensure physical validity"
    )


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Generate perturbed atomic structures using dpdata",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate 100 structures with default perturbations
  python perturb_structure.py -i POSCAR -o perturbed_structures

  # Generate 50 structures with custom perturbations
  python perturb_structure.py -i POSCAR -o output -n 50 -c 0.05 -a 0.2

  # Generate structures without copying the original
  python perturb_structure.py -i POSCAR -o output --no-copy-original

Notes:
  - Cell perturbation fraction: 0.1 means ±10% variation in lattice parameters
  - Atom perturbation distance: Maximum displacement in Angstroms
  - Perturbation style: 'normal' (Gaussian) or 'uniform' distribution
  - WARNING: Always relax perturbed structures before using them for calculations
        """
    )

    parser.add_argument(
        '-i', '--input',
        type=str,
        default='POSCAR',
        help='Input POSCAR file (default: POSCAR)'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='perturbed',
        help='Output directory for perturbed structures (default: perturbed)'
    )
    parser.add_argument(
        '-n', '--num-structures',
        type=int,
        default=100,
        help='Number of perturbed structures to generate (default: 100)'
    )
    parser.add_argument(
        '-c', '--cell-pert',
        type=float,
        default=0.1,
        help='Cell perturbation fraction, e.g., 0.1 = 10%% (default: 0.1)'
    )
    parser.add_argument(
        '-a', '--atom-pert',
        type=float,
        default=0.1,
        help='Atomic perturbation distance in Angstroms (default: 0.1)'
    )
    parser.add_argument(
        '--atom-pert-style',
        type=str,
        choices=['normal', 'uniform'],
        default='normal',
        help='Atomic perturbation distribution (default: normal)'
    )
    parser.add_argument(
        '--no-copy-original',
        action='store_true',
        help='Do not copy the original structure to subfolder 0'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )

    args = parser.parse_args()

    # Set logging level
    if args.debug:
        logger.setLevel('DEBUG')

    # Validate arguments
    if args.num_structures <= 0:
        logger.error("Number of structures must be positive")
        return 1

    if args.cell_pert < 0 or args.cell_pert > 1:
        logger.error("Cell perturbation fraction must be between 0 and 1")
        return 1

    if args.atom_pert < 0:
        logger.error("Atom perturbation distance must be non-negative")
        return 1

    try:
        # Check input file exists
        input_file = ensure_file_exists(args.input, "Input POSCAR file")

        # Generate perturbed structures
        perturb_structure(
            input_file=input_file,
            output_dir=Path(args.output),
            num_structures=args.num_structures,
            cell_pert_fraction=args.cell_pert,
            atom_pert_distance=args.atom_pert,
            atom_pert_style=args.atom_pert_style,
            copy_original=not args.no_copy_original
        )

        logger.info("Perturbation completed successfully")
        return 0

    except FileNotFoundError as e:
        logger.error(str(e))
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=args.debug)
        return 1


if __name__ == "__main__":
    sys.exit(main())
