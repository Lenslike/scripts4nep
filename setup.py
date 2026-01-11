"""Setup configuration for scripts4nep package."""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
if requirements_file.exists():
    with open(requirements_file, 'r') as f:
        requirements = [
            line.strip() for line in f
            if line.strip() and not line.startswith('#')
        ]
else:
    requirements = [
        'numpy>=1.20.0',
        'matplotlib>=3.3.0',
        'ase>=3.22.0',
        'ovito>=3.7.0',
        'dpdata>=0.2.0',
        'pandas>=1.3.0',
        'openpyxl>=3.0.0',
    ]

setup(
    name="scripts4nep",
    version="0.1.0",
    author="Scripts4nep Contributors",
    description="A Python package for NEP (Neuroevolution Potential) workflow automation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/Scripts4nep",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Chemistry",
        "Topic :: Scientific/Engineering :: Physics",
        "License :: OSI Approved :: Apache Software License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        'dev': [
            'pytest>=7.0.0',
            'pytest-cov>=3.0.0',
            'black>=22.0.0',
            'flake8>=4.0.0',
            'mypy>=0.950',
        ],
    },
    entry_points={
        'console_scripts': [
            # Analysis tools
            'nep-rmse-plot=scripts4nep.analysis.rmse_plot:main',

            # Preprocessing tools
            'nep-convert-xdatcar=scripts4nep.preprocessing.convert_xdatcar:main',

            # Augmentation tools
            'nep-perturb=scripts4nep.augmentation.perturb_structure:main',

            # Sampling tools
            'nep-fps-separator=scripts4nep.sampling.fps_separator:main',
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
