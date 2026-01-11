"""Test data for scripts4nep package."""

# Example minimal XYZ file content (2 atoms)
EXAMPLE_XYZ = """2
Lattice="5.0 0.0 0.0 0.0 5.0 0.0 0.0 0.0 5.0" Properties=species:S:1:pos:R:3
Si 0.0 0.0 0.0
Si 1.25 1.25 1.25
"""

# Example POSCAR content
EXAMPLE_POSCAR = """Si2
1.0
5.0 0.0 0.0
0.0 5.0 0.0
0.0 0.0 5.0
Si
2
Direct
0.0 0.0 0.0
0.25 0.25 0.25
"""

# Example energy_test.out content (NEP format)
EXAMPLE_ENERGY_TEST = """-5.123 -5.120
-5.234 -5.230
-5.345 -5.342
"""

# Example force_test.out content (NEP format)
EXAMPLE_FORCE_TEST = """0.1 0.2 0.3 0.11 0.21 0.31
-0.1 -0.2 -0.3 -0.11 -0.21 -0.31
0.5 0.6 0.7 0.51 0.61 0.71
"""

# Example virial_test.out content (NEP format)
EXAMPLE_VIRIAL_TEST = """0.1 0.2 0.3 0.4 0.5 0.6 0.11 0.21 0.31 0.41 0.51 0.61
0.2 0.3 0.4 0.5 0.6 0.7 0.22 0.32 0.42 0.52 0.62 0.72
"""

# Example loss.out content (NEP format)
EXAMPLE_LOSS = """0 1.0 0.1 0.1 0.5 0.3 0.1 0.4 0.2 0.1
1 0.9 0.09 0.09 0.45 0.27 0.09 0.36 0.18 0.09
2 0.8 0.08 0.08 0.40 0.24 0.08 0.32 0.16 0.08
"""
