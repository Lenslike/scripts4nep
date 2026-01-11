#!/usr/bin/env python3
"""
XYZ structure separator after FPS (Farthest Point Sampling).

This script separates training and test sets by extracting structures from
a large XYZ file that are NOT present in a smaller FPS-sampled file.

Supports two modes:
- Single pair: Process one pair of files
- Batch mode: Automatically process all matching file pairs in a directory
"""

import argparse
import sys
from pathlib import Path
from typing import List, Tuple, Optional

import numpy as np

from scripts4nep.utils.logger import setup_logger
from scripts4nep.utils.file_io import ensure_file_exists

logger = setup_logger(__name__)


def read_xyz_structure(file_path: Path, start_line: int) -> Tuple[Optional[int], Optional[str], Optional[np.ndarray]]:
    """
    Read a single structure from an XYZ file starting at a specific line.

    Args:
        file_path: Path to XYZ file
        start_line: Line number to start reading from (0-indexed)

    Returns:
        Tuple of (num_atoms, comment, coordinates_array) or (None, None, None) if EOF

    XYZ format:
        Line n: number of atoms
        Line n+1: comment line
        Lines n+2 to n+1+m: atom_symbol x y z [additional columns...]
    """
    try:
        with open(file_path, 'r') as f:
            lines = f.readlines()[start_line:]

        if not lines:
            return None, None, None

        # Parse number of atoms
        num_atoms = int(lines[0].strip())
        if len(lines) < num_atoms + 2:
            return None, None, None

        # Parse comment line
        comment = lines[1].strip()

        # Parse coordinates (element symbol + x, y, z)
        coords = []
        for line in lines[2:num_atoms + 2]:
            parts = line.split()
            if len(parts) < 4:
                logger.warning(f"Invalid line format at line {start_line + len(coords) + 2}")
                return None, None, None

            coords.append([parts[0], float(parts[1]), float(parts[2]), float(parts[3])])

        return num_atoms, comment, np.array(coords, dtype=object)

    except (ValueError, IndexError) as e:
        logger.debug(f"Error reading structure at line {start_line}: {e}")
        return None, None, None


def structures_equal(coords1: np.ndarray, coords2: np.ndarray, tolerance: float = 1e-5) -> bool:
    """
    Compare two structures for equality within a tolerance.

    Args:
        coords1: First structure coordinates [N x 4] (element, x, y, z)
        coords2: Second structure coordinates [N x 4]
        tolerance: Numerical tolerance for coordinate comparison

    Returns:
        True if structures are identical within tolerance
    """
    if coords1.shape != coords2.shape:
        return False

    # Element symbols must match exactly
    if not np.all(coords1[:, 0] == coords2[:, 0]):
        return False

    # Coordinates must match within tolerance
    numeric_diff = np.abs(
        coords1[:, 1:4].astype(float) - coords2[:, 1:4].astype(float)
    )
    return np.all(numeric_diff < tolerance)


def load_all_structures(file_path: Path) -> List[np.ndarray]:
    """
    Load all structures from an XYZ file.

    Args:
        file_path: Path to XYZ file

    Returns:
        List of coordinate arrays
    """
    logger.info(f"Loading structures from {file_path}")
    structures = []
    line_num = 0

    with open(file_path, 'r') as f:
        total_lines = len(f.readlines())

    while line_num < total_lines:
        num_atoms, comment, coords = read_xyz_structure(file_path, line_num)
        if num_atoms is None:
            break

        structures.append(coords)
        line_num += num_atoms + 2

    logger.info(f"Loaded {len(structures)} structures")
    return structures


def extract_unique_structures(
    large_file: Path,
    small_file: Path,
    output_file: Path,
    tolerance: float = 1e-5
) -> int:
    """
    Extract structures from large_file that are NOT in small_file.

    Args:
        large_file: File with all structures (e.g., *-REAL.xyz)
        small_file: File with FPS-sampled structures (e.g., *-fps.xyz)
        output_file: Output file for unique structures
        tolerance: Numerical tolerance for structure comparison

    Returns:
        Number of unique structures extracted
    """
    logger.info(f"Extracting unique structures")
    logger.info(f"  Large file: {large_file}")
    logger.info(f"  Small file: {small_file}")
    logger.info(f"  Output: {output_file}")

    # Load all structures from small file (test set)
    small_structures = load_all_structures(small_file)

    # Process large file and extract unique structures
    unique_lines = []
    unique_count = 0
    line_num = 0

    with open(large_file, 'r') as f:
        lines_large = f.readlines()

    total_structures = 0
    while line_num < len(lines_large):
        num_atoms, comment, coords = read_xyz_structure(large_file, line_num)
        if num_atoms is None:
            break

        total_structures += 1

        # Check if this structure exists in small file
        is_duplicate = False
        for small_coords in small_structures:
            if structures_equal(coords, small_coords, tolerance):
                is_duplicate = True
                break

        if not is_duplicate:
            # Keep this structure
            module_lines = lines_large[line_num:line_num + num_atoms + 2]
            unique_lines.extend(module_lines)
            unique_count += 1

        line_num += num_atoms + 2

        if total_structures % 100 == 0:
            logger.debug(f"Processed {total_structures} structures, found {unique_count} unique")

    # Write unique structures to output file
    if unique_lines:
        with open(output_file, 'w') as f:
            f.writelines(unique_lines)
        logger.info(f"Extracted {unique_count}/{total_structures} unique structures to {output_file}")
    else:
        logger.warning("No unique structures found")

    return unique_count


def process_batch(
    directory: Path,
    fps_suffix: str = "-fps.xyz",
    real_suffix: str = "-REAL.xyz",
    output_suffix: str = "_train.xyz",
    tolerance: float = 1e-5
) -> dict:
    """
    Batch process all matching file pairs in a directory.

    Args:
        directory: Directory containing XYZ files
        fps_suffix: Suffix for FPS-sampled files (test set)
        real_suffix: Suffix for complete files (all structures)
        output_suffix: Suffix for output files (training set)
        tolerance: Numerical tolerance for structure comparison

    Returns:
        Dictionary mapping prefixes to number of unique structures extracted
    """
    logger.info(f"Batch processing directory: {directory}")

    # Find all XYZ files
    all_files = list(directory.glob("*.xyz"))

    # Categorize files by suffix
    fps_files = {}
    real_files = {}

    for file in all_files:
        filename = file.name
        if filename.endswith(fps_suffix):
            prefix = filename[:-len(fps_suffix)]
            fps_files[prefix] = file
        elif filename.endswith(real_suffix):
            prefix = filename[:-len(real_suffix)]
            real_files[prefix] = file

    # Find matching pairs
    fps_prefixes = set(fps_files.keys())
    real_prefixes = set(real_files.keys())

    unpaired = fps_prefixes.symmetric_difference(real_prefixes)
    if unpaired:
        logger.warning(f"Found {len(unpaired)} unpaired files (will be skipped):")
        for prefix in sorted(unpaired):
            logger.warning(f"  - {prefix}")

    paired_prefixes = fps_prefixes.intersection(real_prefixes)
    if not paired_prefixes:
        logger.error("No matching file pairs found!")
        return {}

    logger.info(f"Found {len(paired_prefixes)} matching file pairs")

    # Process each pair
    results = {}
    for prefix in sorted(paired_prefixes):
        logger.info(f"\nProcessing pair: {prefix}")

        try:
            count = extract_unique_structures(
                large_file=real_files[prefix],
                small_file=fps_files[prefix],
                output_file=directory / f"{prefix}{output_suffix}",
                tolerance=tolerance
            )
            results[prefix] = count

        except Exception as e:
            logger.error(f"Failed to process {prefix}: {e}")
            results[prefix] = 0

    # Summary
    logger.info("\n" + "=" * 50)
    logger.info("Batch processing summary:")
    for prefix, count in results.items():
        logger.info(f"  {prefix}: {count} unique structures")
    logger.info(f"Total unique structures: {sum(results.values())}")

    return results


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Separate training and test sets after FPS sampling",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single pair mode
  python fps_separator.py -l train-REAL.xyz -s train-fps.xyz -o train_only.xyz

  # Batch mode: Process all matching pairs in current directory
  python fps_separator.py --batch

  # Batch mode with custom suffixes
  python fps_separator.py --batch -d ./data \\
      --fps-suffix "-test.xyz" --real-suffix "-all.xyz" --output-suffix "_train.xyz"

File naming convention for batch mode:
  - FPS files (test set): prefix-fps.xyz
  - Complete files (all structures): prefix-REAL.xyz
  - Output files (training set): prefix_train.xyz
        """
    )

    # Mode selection
    parser.add_argument(
        '--batch',
        action='store_true',
        help='Enable batch processing mode for all matching file pairs'
    )

    # Single pair mode arguments
    parser.add_argument(
        '-l', '--large',
        type=str,
        help='Large XYZ file with all structures (single mode)'
    )
    parser.add_argument(
        '-s', '--small',
        type=str,
        help='Small XYZ file with FPS-sampled structures (single mode)'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Output file for unique structures (single mode)'
    )

    # Batch mode arguments
    parser.add_argument(
        '-d', '--directory',
        type=str,
        default='.',
        help='Directory to process (batch mode, default: current directory)'
    )
    parser.add_argument(
        '--fps-suffix',
        type=str,
        default='-fps.xyz',
        help='Suffix for FPS files (batch mode, default: -fps.xyz)'
    )
    parser.add_argument(
        '--real-suffix',
        type=str,
        default='-REAL.xyz',
        help='Suffix for complete files (batch mode, default: -REAL.xyz)'
    )
    parser.add_argument(
        '--output-suffix',
        type=str,
        default='_train.xyz',
        help='Suffix for output files (batch mode, default: _train.xyz)'
    )

    # General arguments
    parser.add_argument(
        '-t', '--tolerance',
        type=float,
        default=1e-5,
        help='Numerical tolerance for structure comparison (default: 1e-5)'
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

    try:
        if args.batch:
            # Batch mode
            directory = Path(args.directory)
            if not directory.exists():
                logger.error(f"Directory not found: {directory}")
                return 1

            process_batch(
                directory=directory,
                fps_suffix=args.fps_suffix,
                real_suffix=args.real_suffix,
                output_suffix=args.output_suffix,
                tolerance=args.tolerance
            )

        else:
            # Single pair mode
            if not all([args.large, args.small, args.output]):
                logger.error("Single pair mode requires --large, --small, and --output arguments")
                parser.print_help()
                return 1

            large_file = ensure_file_exists(args.large, "Large XYZ file")
            small_file = ensure_file_exists(args.small, "Small XYZ file")

            extract_unique_structures(
                large_file=large_file,
                small_file=small_file,
                output_file=Path(args.output),
                tolerance=args.tolerance
            )

        logger.info("Processing completed successfully")
        return 0

    except FileNotFoundError as e:
        logger.error(str(e))
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=args.debug)
        return 1


if __name__ == "__main__":
    sys.exit(main())
