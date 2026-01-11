#!/usr/bin/env python3
"""
XDATCAR to POSCAR converter using OVITO.

This script converts VASP AIMD trajectory files (XDATCAR) to individual
POSCAR files for single-point calculations. Supports both single-folder
and multi-folder batch processing modes.
"""

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional

from ovito.io import import_file, export_file

from scripts4nep.utils.logger import setup_logger
from scripts4nep.utils.file_io import ensure_file_exists, ensure_dir_exists

logger = setup_logger(__name__)


def convert_xdatcar_single(
    input_file: Path,
    output_dir: Path,
    frame_interval: int = 1,
    start_frame: int = 0,
    end_frame: Optional[int] = None
) -> int:
    """
    Convert a single XDATCAR file to multiple POSCAR files.

    Args:
        input_file: Path to XDATCAR file
        output_dir: Directory to save POSCAR files
        frame_interval: Interval between frames to extract
        start_frame: Starting frame number (0-indexed)
        end_frame: Ending frame number (None = all frames)

    Returns:
        Number of frames extracted

    Example:
        >>> convert_xdatcar_single("XDATCAR", "output", frame_interval=10)
    """
    logger.info(f"Processing: {input_file}")

    # Import XDATCAR file
    try:
        pipeline = import_file(str(input_file), multiple_frames=True)
        num_frames = pipeline.source.num_frames
        logger.info(f"Total frames in XDATCAR: {num_frames}")
    except Exception as e:
        logger.error(f"Failed to import XDATCAR: {e}")
        raise

    # Determine frame range
    if end_frame is None:
        end_frame = num_frames
    else:
        end_frame = min(end_frame, num_frames)

    logger.info(f"Extracting frames {start_frame} to {end_frame} with interval {frame_interval}")

    # Create output directory
    output_dir = ensure_dir_exists(output_dir, create=True)

    # Extract frames
    extracted_count = 0
    for frame in range(start_frame, end_frame, frame_interval):
        try:
            # Create frame-specific folder
            frame_folder = output_dir / str(frame)
            frame_folder.mkdir(exist_ok=True)

            # Export POSCAR
            export_file(
                pipeline,
                str(frame_folder / "POSCAR"),
                "vasp",
                frame=frame
            )
            extracted_count += 1

            if extracted_count % 10 == 0:
                logger.debug(f"Extracted {extracted_count} frames")

        except Exception as e:
            logger.warning(f"Failed to export frame {frame}: {e}")
            continue

    logger.info(f"Successfully extracted {extracted_count} frames to {output_dir}")
    return extracted_count


def convert_xdatcar_batch(
    input_folders: List[Path],
    frame_intervals: Dict[str, int],
    output_dir: Path,
    start_frame: int = 0
) -> Dict[str, int]:
    """
    Convert multiple XDATCAR files from different folders.

    Args:
        input_folders: List of folders containing XDATCAR files
        frame_intervals: Dictionary mapping folder names to frame intervals
        output_dir: Parent directory for all output
        start_frame: Starting frame number for all conversions

    Returns:
        Dictionary mapping folder names to number of frames extracted

    Example:
        >>> folders = [Path("nvt-300"), Path("nvt-600")]
        >>> intervals = {"nvt-300": 20, "nvt-600": 10}
        >>> convert_xdatcar_batch(folders, intervals, Path("output"))
    """
    logger.info(f"Batch processing {len(input_folders)} folders")

    results = {}

    for folder in input_folders:
        folder_name = folder.name

        # Check if frame interval is specified
        if folder_name not in frame_intervals:
            logger.warning(f"Frame interval not specified for {folder_name}, skipping")
            continue

        # Locate XDATCAR file
        xdatcar_file = folder / "XDATCAR"
        if not xdatcar_file.exists():
            logger.warning(f"XDATCAR not found in {folder}, skipping")
            continue

        # Process this folder
        try:
            frame_interval = frame_intervals[folder_name]
            logger.info(f"\nProcessing folder: {folder_name} (interval={frame_interval})")

            # Create output directory with folder prefix
            folder_output = output_dir / folder_name

            count = convert_xdatcar_single(
                input_file=xdatcar_file,
                output_dir=folder_output,
                frame_interval=frame_interval,
                start_frame=start_frame
            )

            results[folder_name] = count

        except Exception as e:
            logger.error(f"Error processing {folder_name}: {e}")
            results[folder_name] = 0
            continue

    # Summary
    logger.info("\n" + "=" * 50)
    logger.info("Batch conversion summary:")
    for folder_name, count in results.items():
        logger.info(f"  {folder_name}: {count} frames")
    logger.info(f"Total frames extracted: {sum(results.values())}")

    return results


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Convert VASP XDATCAR files to POSCAR format using OVITO",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single file mode: Extract every 10th frame
  python convert_xdatcar.py -i XDATCAR -o output -n 10

  # Single file mode: Extract frames 100-500 with interval 20
  python convert_xdatcar.py -i XDATCAR -o output -n 20 --start 100 --end 500

  # Batch mode: Process multiple folders with different intervals
  python convert_xdatcar.py --batch -d nvt-300 nvt-600 nvt-900 \\
      -n 20 20 10 -o batch_output

  # Batch mode with config file (JSON format)
  python convert_xdatcar.py --batch --config batch_config.json -o output

Config file format (JSON):
  {
    "folders": ["nvt-300", "nvt-600", "nvt-900"],
    "intervals": {"nvt-300": 20, "nvt-600": 20, "nvt-900": 10},
    "output_dir": "batch_output",
    "start_frame": 0
  }
        """
    )

    # Mode selection
    parser.add_argument(
        '--batch',
        action='store_true',
        help='Enable batch processing mode for multiple folders'
    )

    # Single file mode arguments
    parser.add_argument(
        '-i', '--input',
        type=str,
        default='XDATCAR',
        help='Input XDATCAR file (single mode, default: XDATCAR)'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='POSCAR_output',
        help='Output directory (default: POSCAR_output)'
    )
    parser.add_argument(
        '-n', '--interval',
        type=int,
        nargs='+',
        default=[1],
        help='Frame interval(s). Single value for single mode, multiple for batch mode'
    )
    parser.add_argument(
        '--start',
        type=int,
        default=0,
        help='Starting frame number (default: 0)'
    )
    parser.add_argument(
        '--end',
        type=int,
        help='Ending frame number (default: all frames)'
    )

    # Batch mode arguments
    parser.add_argument(
        '-d', '--directories',
        type=str,
        nargs='+',
        help='Input directories for batch mode (each should contain XDATCAR)'
    )
    parser.add_argument(
        '--config',
        type=str,
        help='JSON config file for batch mode'
    )

    # General arguments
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
            if args.config:
                # Load from config file
                import json
                config_path = Path(args.config)
                ensure_file_exists(config_path, "Config file")

                with open(config_path, 'r') as f:
                    config = json.load(f)

                folders = [Path(d) for d in config['folders']]
                intervals = config['intervals']
                output_dir = Path(config.get('output_dir', args.output))
                start_frame = config.get('start_frame', args.start)

            else:
                # Use command-line arguments
                if not args.directories:
                    logger.error("Batch mode requires --directories or --config")
                    return 1

                folders = [Path(d) for d in args.directories]

                # Map intervals to folders
                if len(args.interval) == 1:
                    # Use same interval for all folders
                    intervals = {f.name: args.interval[0] for f in folders}
                elif len(args.interval) == len(folders):
                    # Use specified interval for each folder
                    intervals = {f.name: interval for f, interval in zip(folders, args.interval)}
                else:
                    logger.error(
                        f"Number of intervals ({len(args.interval)}) must be 1 or "
                        f"match number of directories ({len(folders)})"
                    )
                    return 1

                output_dir = Path(args.output)
                start_frame = args.start

            # Run batch conversion
            convert_xdatcar_batch(folders, intervals, output_dir, start_frame)

        else:
            # Single file mode
            input_file = ensure_file_exists(args.input, "XDATCAR file")

            convert_xdatcar_single(
                input_file=input_file,
                output_dir=Path(args.output),
                frame_interval=args.interval[0],
                start_frame=args.start,
                end_frame=args.end
            )

        logger.info("Conversion completed successfully")
        return 0

    except FileNotFoundError as e:
        logger.error(str(e))
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=args.debug)
        return 1


if __name__ == "__main__":
    sys.exit(main())
