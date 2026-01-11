#!/usr/bin/env python3
"""
RMSE plotting tool for NEP (Neuroevolution Potential) training results.

This script generates diagnostic plots comparing DFT and NEP predictions for:
- Energy
- Forces
- Virial stress

It also plots the training loss curves.
"""

import argparse
import sys
from pathlib import Path
from typing import Tuple

import numpy as np
import matplotlib.pyplot as plt

from scripts4nep.utils.logger import setup_logger
from scripts4nep.utils.file_io import ensure_file_exists

logger = setup_logger(__name__)


def load_nep_data(
    energy_file: Path,
    force_file: Path,
    virial_file: Path,
    loss_file: Path
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Load NEP training output files.

    Args:
        energy_file: Path to energy_test.out
        force_file: Path to force_test.out
        virial_file: Path to virial_test.out
        loss_file: Path to loss.out

    Returns:
        Tuple of (energy, force, virial, loss) numpy arrays

    Raises:
        FileNotFoundError: If any file is missing
        ValueError: If file format is incorrect
    """
    try:
        logger.info(f"Loading energy data from {energy_file}")
        energy = np.loadtxt(energy_file)

        logger.info(f"Loading force data from {force_file}")
        force = np.loadtxt(force_file)

        logger.info(f"Loading virial data from {virial_file}")
        virial = np.loadtxt(virial_file)

        logger.info(f"Loading loss data from {loss_file}")
        loss = np.loadtxt(loss_file)

        return energy, force, virial, loss

    except ValueError as e:
        logger.error(f"Error parsing data file: {e}")
        logger.error("Please check that the file format is correct (space-separated numbers)")
        raise


def calculate_rmse_energy(energy_data: np.ndarray) -> float:
    """
    Calculate RMSE for energy predictions.

    Args:
        energy_data: Array with columns [NEP_energy, DFT_energy]

    Returns:
        RMSE in meV/atom
    """
    rmse = 1000 * np.sqrt(
        np.sum((energy_data[:, 1] - energy_data[:, 0]) ** 2) / energy_data[:, 1].size
    )
    logger.info(f"Energy RMSE: {rmse:.2f} meV/atom")
    return rmse


def calculate_rmse_force(force_data: np.ndarray) -> float:
    """
    Calculate RMSE for force predictions.

    Args:
        force_data: Array with columns [NEP_Fx, NEP_Fy, NEP_Fz, DFT_Fx, DFT_Fy, DFT_Fz]

    Returns:
        RMSE in meV/Å
    """
    rmse = 1000 * np.sqrt(
        np.sum(
            (force_data[:, 3] - force_data[:, 0]) ** 2 +
            (force_data[:, 4] - force_data[:, 1]) ** 2 +
            (force_data[:, 5] - force_data[:, 2]) ** 2
        ) / (3 * force_data[:, 0].size)
    )
    logger.info(f"Force RMSE: {rmse:.2f} meV/Å")
    return rmse


def calculate_rmse_virial(virial_data: np.ndarray) -> float:
    """
    Calculate RMSE for virial stress predictions.

    Args:
        virial_data: Array with columns [NEP_v1...v6, DFT_v1...v6]

    Returns:
        RMSE in meV/atom
    """
    rmse = 1000 * np.sqrt(
        np.sum(
            (virial_data[:, 6] - virial_data[:, 0]) ** 2 +
            (virial_data[:, 7] - virial_data[:, 1]) ** 2 +
            (virial_data[:, 8] - virial_data[:, 2]) ** 2 +
            (virial_data[:, 9] - virial_data[:, 3]) ** 2 +
            (virial_data[:, 10] - virial_data[:, 4]) ** 2 +
            (virial_data[:, 11] - virial_data[:, 5]) ** 2
        ) / (6 * virial_data[:, 1].size)
    )
    logger.info(f"Virial RMSE: {rmse:.2f} meV/atom")
    return rmse


def plot_nep_results(
    energy_data: np.ndarray,
    force_data: np.ndarray,
    virial_data: np.ndarray,
    loss_data: np.ndarray,
    output_file: Path = None,
    show_plot: bool = True
) -> None:
    """
    Generate diagnostic plots for NEP training results.

    Args:
        energy_data: Energy comparison data
        force_data: Force comparison data
        virial_data: Virial comparison data
        loss_data: Training loss data
        output_file: Optional path to save the figure
        show_plot: Whether to display the plot interactively
    """
    logger.info("Generating diagnostic plots")

    fig, axs = plt.subplots(nrows=2, ncols=2, figsize=(12, 10))
    fig.subplots_adjust(hspace=0.4, wspace=0.4)

    # Plot 1: Loss functions
    plt.subplot(2, 2, 1)
    plt.loglog(loss_data[:, 1:6], '-', linewidth=1)
    plt.loglog(loss_data[:, 6:10], '-', linewidth=1)
    plt.title('Loss Functions', fontsize=12, fontweight='bold')
    plt.xlabel('Generation/100', fontsize=11)
    plt.ylabel('Loss', fontsize=11)
    plt.tick_params(axis='both', which='both', labelsize=10)
    plt.legend(
        ['Total', 'L1-Reg', 'L2-Reg', 'E-train', 'F-train',
         'V-train', 'E-test', 'F-test', 'V-test'],
        loc='lower left', ncol=3, frameon=False, fontsize=9
    )
    plt.grid(True, alpha=0.3)

    # Plot 2: Energy parity plot
    plt.subplot(2, 2, 2)
    plt.plot(energy_data[:, 1], energy_data[:, 0], '.', markersize=6, alpha=0.6)

    # Diagonal line
    e_min = np.min(energy_data[:, 1])
    e_max = np.max(energy_data[:, 1])
    margin = (e_max - e_min) * 0.05
    plt.plot([e_min - margin, e_max + margin], [e_min - margin, e_max + margin],
             'g-', linewidth=2, label='Ideal')

    plt.xlim(e_min - margin, e_max + margin)
    plt.ylim(e_min - margin, e_max + margin)
    plt.title('DFT vs NEP Energy', fontsize=12, fontweight='bold')
    plt.xlabel('DFT Energy (eV/atom)', fontsize=11)
    plt.ylabel('NEP Energy (eV/atom)', fontsize=11)
    plt.tick_params(axis='both', which='both', labelsize=10)
    plt.grid(True, alpha=0.3)

    rmse_energy = calculate_rmse_energy(energy_data)
    plt.text(0.95, 0.05, f'RMSE = {rmse_energy:.2f} meV/atom',
             ha='right', va='bottom', transform=plt.gca().transAxes,
             fontsize=11, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    # Plot 3: Force parity plot
    plt.subplot(2, 2, 3)
    plt.plot(force_data[:, 3:6], force_data[:, 0:3], '.', markersize=6, alpha=0.6)

    # Diagonal line
    f_min = np.min(force_data[:, 0:6])
    f_max = np.max(force_data[:, 0:6])
    margin = (f_max - f_min) * 0.05
    plt.plot([f_min - margin, f_max + margin], [f_min - margin, f_max + margin],
             'g-', linewidth=2)

    plt.xlim(f_min - margin, f_max + margin)
    plt.ylim(f_min - margin, f_max + margin)
    plt.title('DFT vs NEP Force', fontsize=12, fontweight='bold')
    plt.xlabel('DFT Force (eV/Å)', fontsize=11)
    plt.ylabel('NEP Force (eV/Å)', fontsize=11)
    plt.legend(['$F_x$', '$F_y$', '$F_z$'], fontsize=10, loc='upper left', frameon=False)
    plt.tick_params(axis='both', which='both', labelsize=10)
    plt.grid(True, alpha=0.3)

    rmse_force = calculate_rmse_force(force_data)
    plt.text(0.95, 0.05, f'RMSE = {rmse_force:.2f} meV/Å',
             ha='right', va='bottom', transform=plt.gca().transAxes,
             fontsize=11, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    # Plot 4: Virial parity plot
    plt.subplot(2, 2, 4)
    plt.plot(virial_data[:, 6:12], virial_data[:, 0:6], '.', markersize=6, alpha=0.6)

    # Diagonal line
    v_min = np.min(virial_data[:, 0:12])
    v_max = np.max(virial_data[:, 0:12])
    margin = (v_max - v_min) * 0.05
    plt.plot([v_min - margin, v_max + margin], [v_min - margin, v_max + margin],
             'g-', linewidth=2)

    plt.xlim(v_min - margin, v_max + margin)
    plt.ylim(v_min - margin, v_max + margin)
    plt.title('DFT vs NEP Virial', fontsize=12, fontweight='bold')
    plt.xlabel('DFT Virial (eV/atom)', fontsize=11)
    plt.ylabel('NEP Virial (eV/atom)', fontsize=11)
    plt.tick_params(axis='both', which='both', labelsize=10)
    plt.grid(True, alpha=0.3)

    rmse_virial = calculate_rmse_virial(virial_data)
    plt.text(0.95, 0.05, f'RMSE = {rmse_virial:.2f} meV/atom',
             ha='right', va='bottom', transform=plt.gca().transAxes,
             fontsize=11, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.tight_layout()

    # Save figure if requested
    if output_file:
        output_file = Path(output_file)
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        logger.info(f"Figure saved to: {output_file}")

    # Show plot if requested
    if show_plot:
        plt.show()
    else:
        plt.close()


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Generate RMSE diagnostic plots for NEP training results",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use default file names in current directory
  python rmse_plot.py

  # Specify custom file paths
  python rmse_plot.py -e energy_test.out -f force_test.out -v virial_test.out -l loss.out

  # Save plot to file without displaying
  python rmse_plot.py -o nep_results.png --no-show

  # Use files from a different directory
  python rmse_plot.py -d ./nep_output/
        """
    )

    parser.add_argument(
        '-e', '--energy',
        type=str,
        default='energy_test.out',
        help='Path to energy test file (default: energy_test.out)'
    )
    parser.add_argument(
        '-f', '--force',
        type=str,
        default='force_test.out',
        help='Path to force test file (default: force_test.out)'
    )
    parser.add_argument(
        '-v', '--virial',
        type=str,
        default='virial_test.out',
        help='Path to virial test file (default: virial_test.out)'
    )
    parser.add_argument(
        '-l', '--loss',
        type=str,
        default='loss.out',
        help='Path to loss file (default: loss.out)'
    )
    parser.add_argument(
        '-d', '--directory',
        type=str,
        default='.',
        help='Directory containing NEP output files (default: current directory)'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Save plot to file (e.g., nep_results.png)'
    )
    parser.add_argument(
        '--no-show',
        action='store_true',
        help='Do not display the plot interactively'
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
        # Construct full file paths
        base_dir = Path(args.directory)
        energy_file = ensure_file_exists(base_dir / args.energy, "Energy test file")
        force_file = ensure_file_exists(base_dir / args.force, "Force test file")
        virial_file = ensure_file_exists(base_dir / args.virial, "Virial test file")
        loss_file = ensure_file_exists(base_dir / args.loss, "Loss file")

        # Load data
        energy, force, virial, loss = load_nep_data(
            energy_file, force_file, virial_file, loss_file
        )

        # Generate plots
        plot_nep_results(
            energy, force, virial, loss,
            output_file=args.output,
            show_plot=not args.no_show
        )

        logger.info("Analysis completed successfully")
        return 0

    except FileNotFoundError as e:
        logger.error(str(e))
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=args.debug)
        return 1


if __name__ == "__main__":
    sys.exit(main())
