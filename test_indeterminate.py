"""
Test script to check if SymPy handles Fixed + Pin (indeterminate)
"""

from sympy import symbols
from sympy.physics.continuum_mechanics.beam import Beam

# Create a 10m beam
E, I = symbols('E I', positive=True, real=True)
beam = Beam(10, E, I)

# Add Fixed at 0 and Pin at 10
beam.apply_support(0, 'fixed')
beam.apply_support(10, 'pin')

# Add a load
beam.apply_load(-10, 5, -1)

print("Beam created with Fixed + Pin (indeterminate by 2°)")
print(f"Boundary conditions: {beam.boundary_conditions}")
print(f"Applied loads: {beam.applied_loads}")

# Try to solve
try:
    beam.solve_for_reaction_loads()
    print("\nSolving succeeded!")
    print(f"Reactions: {beam.reaction_loads}")
except Exception as e:
    print(f"\nSolving failed: {type(e).__name__}: {e}")

# Check what's in the equations
print(f"\nShear force: {beam.shear_force()}")
print(f"Bending moment: {beam.bending_moment()}")
print(f"Slope: {beam.slope()}")
print(f"Deflection: {beam.deflection()}")
