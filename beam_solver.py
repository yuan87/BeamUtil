"""
Beam Solver Module
Contains the StructuralBeam class for structural analysis using SymPy.
"""

from sympy import symbols
from sympy.physics.continuum_mechanics.beam import Beam
import numpy as np
import pandas as pd
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


class StructuralBeam:
    """
    A class to represent and analyze a structural beam using SymPy.

    Attributes:
        length (float): Length of the beam in meters
        beam (Beam): SymPy Beam object
        reactions (dict): Calculated reaction forces and moments
    """

    def __init__(self, length):
        """
        Initialize a structural beam.

        Args:
            length (float): Length of the beam in meters
        """
        logger.debug(f"[INIT] Creating beam with length: {length}m")
        self.length = length
        E, I = symbols('E I', positive=True, real=True)
        self.beam = Beam(length, E, I)
        self.reactions = {}
        self._supports = []
        self._loads = []
        self.indeterminate_warning = None
        logger.debug(f"[INIT] Beam initialized successfully")

    def add_support(self, location, support_type):
        """
        Add a support to the beam.

        Args:
            location (float): Location of support along the beam (m)
            support_type (str): Type of support ('pin', 'roller', or 'fixed')
        """
        logger.debug(f"[SUPPORT] Adding {support_type} support at location {location}m")
        support_type_lower = support_type.lower()

        try:
            self.beam.apply_support(location, support_type_lower)
            self._supports.append({'location': location, 'type': support_type})
            logger.debug(f"[SUPPORT] Successfully added {support_type} at {location}m")
        except Exception as e:
            logger.error(f"[SUPPORT] Failed to add support: {e}")
            raise

    def add_load(self, load_type, magnitude, start, end=None):
        """
        Add a load to the beam.

        Args:
            load_type (str): Type of load ('point', 'udl', or 'moment')
            magnitude (float): Magnitude of the load (kN or kN/m or kN·m)
            start (float): Starting location of the load (m)
            end (float, optional): Ending location for UDL. Defaults to None.
        """
        logger.debug(f"[LOAD] Adding {load_type} load: magnitude={magnitude}, start={start}, end={end}")
        load_type_lower = load_type.lower()

        try:
            if load_type_lower == 'point':
                # Point load: order = -1
                logger.debug(f"[LOAD] Applying point load {magnitude}kN at {start}m")
                self.beam.apply_load(magnitude, start, -1)
            elif load_type_lower == 'udl':
                # Uniformly distributed load: order = 0
                if end is None:
                    raise ValueError("UDL requires both start and end locations")
                logger.debug(f"[LOAD] Applying UDL {magnitude}kN/m from {start}m to {end}m")
                self.beam.apply_load(magnitude, start, 0, end=end)
            elif load_type_lower == 'moment':
                # Point moment: order = -2
                logger.debug(f"[LOAD] Applying point moment {magnitude}kN·m at {start}m")
                self.beam.apply_load(magnitude, start, -2)
            else:
                raise ValueError(f"Unknown load type: {load_type}")

            self._loads.append({
                'type': load_type,
                'magnitude': magnitude,
                'start': start,
                'end': end
            })
            logger.debug(f"[LOAD] Successfully added {load_type} load")
        except Exception as e:
            logger.error(f"[LOAD] Failed to add load: {e}")
            raise

    def solve(self):
        """
        Solve the beam for reaction loads.

        Returns:
            dict: Dictionary of reaction forces and moments
        """
        logger.debug("[SOLVE] Starting beam analysis")
        logger.debug(f"[SOLVE] Total supports: {len(self._supports)}")
        logger.debug(f"[SOLVE] Total loads: {len(self._loads)}")

        # Check for valid beam configuration
        if len(self._supports) == 0:
            raise ValueError("No supports added. Beam needs at least one support.")

        # Determine number of reactions needed based on support types
        num_reactions = 0
        support_summary = []
        for sup in self._supports:
            if sup['type'].lower() == 'pin':
                num_reactions += 2  # Vertical and horizontal reactions
                support_summary.append(f"Pin at {sup['location']}m (2 reactions)")
            elif sup['type'].lower() == 'roller':
                num_reactions += 1  # Vertical reaction only
                support_summary.append(f"Roller at {sup['location']}m (1 reaction)")
            elif sup['type'].lower() == 'fixed':
                num_reactions += 3  # Vertical, horizontal, and moment
                support_summary.append(f"Fixed at {sup['location']}m (3 reactions)")

        logger.debug(f"[SOLVE] Support summary: {support_summary}")
        logger.debug(f"[SOLVE] Expected number of reactions: {num_reactions}")

        # Check for stability (basic check - needs at least 3 reactions for 2D stability)
        if num_reactions < 3 and not any(sup['type'].lower() == 'fixed' for sup in self._supports):
            logger.warning(f"[SOLVE] Potentially unstable structure: only {num_reactions} reactions")
            raise ValueError(
                f"Statically unstable beam configuration. "
                f"You have {num_reactions} reaction(s) but need at least 3 for a stable 2D beam. "
                f"Add another support (pin, roller, or use a fixed support)."
            )

        # Check for statically indeterminate structures
        if num_reactions > 3:
            logger.warning(f"[SOLVE] Statically INDETERMINATE structure detected: {num_reactions} reactions > 3")
            logger.warning("[SOLVE] SymPy's solver has known issues with indeterminate beams")
            logger.warning("[SOLVE] Will attempt to solve, but results may be incorrect or incomplete")
            # Store warning for UI to display
            self.indeterminate_warning = (
                f"⚠️ Statically Indeterminate Beam ({num_reactions} reactions)\n\n"
                f"This configuration has more supports than needed for equilibrium. "
                f"SymPy has known bugs with indeterminate beams. Results may be unreliable.\n\n"
                f"Supported configurations:\n"
                f"• Single Fixed support (cantilever)\n"
                f"• Pin + Roller\n"
                f"• Pin + Pin (if properly constrained)\n\n"
                f"For indeterminate beams, consider specialized FEA software."
            )

        # Get boundary conditions to understand what SymPy sees
        bc = self.beam.boundary_conditions
        logger.debug(f"[SOLVE] Boundary conditions: {bc}")

        # Check current applied loads
        logger.debug(f"[SOLVE] Applied loads on beam: {self.beam.applied_loads}")

        # Try solving WITHOUT specifying symbols - let SymPy auto-detect
        try:
            logger.debug("[SOLVE] Attempting to solve without symbol specification (SymPy auto-detect)")
            self.beam.solve_for_reaction_loads()
            logger.debug("[SOLVE] solve_for_reaction_loads() completed")
        except Exception as e:
            logger.warning(f"[SOLVE] solve_for_reaction_loads() raised error: {type(e).__name__}: {e}")

        # Check if reactions were calculated
        logger.debug("[SOLVE] Checking reaction_loads property")
        self.reactions = self.beam.reaction_loads
        logger.debug(f"[SOLVE] reaction_loads value: {self.reactions}")
        logger.debug(f"[SOLVE] reaction_loads type: {type(self.reactions)}")

        # If reactions dict is empty, try alternative methods
        if not self.reactions:
            logger.warning("[SOLVE] No reactions in reaction_loads, trying alternative approaches")

            # Try method 1: Check if beam has load vector
            try:
                logger.debug("[SOLVE] Checking load vector")
                load_vector = self.beam.load
                logger.debug(f"[SOLVE] Load vector: {load_vector}")
            except Exception as e:
                logger.debug(f"[SOLVE] Could not get load vector: {e}")

            # Try method 2: Manually calculate reactions using boundary conditions
            try:
                logger.debug("[SOLVE] Attempting manual reaction calculation")
                # For a fixed support, we need vertical force, horizontal force, and moment
                # Access the beam's internal equations
                from sympy import solve as sympy_solve, Eq

                # Get shear force and bending moment functions
                V = self.beam.shear_force()
                M = self.beam.bending_moment()
                logger.debug(f"[SOLVE] Shear force equation: {V}")
                logger.debug(f"[SOLVE] Bending moment equation: {M}")

                # Try to extract unknown symbols
                unknowns = V.free_symbols.union(M.free_symbols)
                # Remove E, I, x which are not reaction unknowns
                E, I, x = symbols('E I x')
                unknowns = unknowns - {E, I, x}
                logger.debug(f"[SOLVE] Unknown symbols found: {unknowns}")

                if unknowns:
                    logger.debug("[SOLVE] Reactions appear to be embedded in equations but not solved")
                    logger.debug("[SOLVE] Attempting to solve manually using boundary conditions")

                    # Evaluate shear and moment at the end of the beam
                    x_sym = symbols('x')
                    V_end = V.subs(x_sym, self.length)
                    M_end = M.subs(x_sym, self.length)

                    logger.debug(f"[SOLVE] Shear at end (x={self.length}): {V_end}")
                    logger.debug(f"[SOLVE] Moment at end (x={self.length}): {M_end}")

                    # For a cantilever, at the free end: V = 0, M = 0
                    equations = []

                    # Check if this is a cantilever (fixed at one end, free at other)
                    if len(self._supports) == 1 and self._supports[0]['type'].lower() == 'fixed':
                        logger.debug("[SOLVE] Detected cantilever beam configuration")
                        # Free end conditions: shear and moment should be zero at free end
                        equations.append(Eq(V_end, 0))
                        equations.append(Eq(M_end, 0))
                        logger.debug(f"[SOLVE] Equilibrium equations: {equations}")

                        # Solve for unknown reactions
                        solution = sympy_solve(equations, list(unknowns))
                        logger.debug(f"[SOLVE] Manual solution: {solution}")

                        if solution:
                            # Convert solution to reaction_loads format
                            self.reactions = solution
                            logger.debug("[SOLVE] Successfully calculated reactions manually!")

                    # Check if this is a simply-supported beam (pin/roller at two locations)
                    elif len(self._supports) == 2:
                        logger.debug("[SOLVE] Detected simply-supported beam configuration")
                        # For simply-supported beam, use equilibrium conditions:
                        # 1. Moment = 0 at free ends (if applicable)
                        # 2. Sum of vertical forces = 0
                        # 3. Sum of moments about a point = 0

                        # Check if beam has free ends (overhangs)
                        support_locations = [sup['location'] for sup in self._supports]
                        min_support = min(support_locations)
                        max_support = max(support_locations)

                        logger.debug(f"[SOLVE] Support span: {min_support}m to {max_support}m")
                        logger.debug(f"[SOLVE] Beam span: 0m to {self.length}m")

                        # Use moment = 0 at the physical ends of the beam
                        M_at_start = M.subs(x_sym, 0)
                        M_at_end = M.subs(x_sym, self.length)

                        logger.debug(f"[SOLVE] Moment at beam start (x=0): {M_at_start}")
                        logger.debug(f"[SOLVE] Moment at beam end (x={self.length}): {M_at_end}")

                        # Add these as equilibrium equations
                        equations.append(Eq(M_at_start, 0))
                        equations.append(Eq(M_at_end, 0))

                        logger.debug(f"[SOLVE] Equilibrium equations: {equations}")

                        # Solve for unknown reactions
                        logger.debug(f"[SOLVE] Solving {len(equations)} equations for {len(unknowns)} unknowns")
                        solution = sympy_solve(equations, list(unknowns))
                        logger.debug(f"[SOLVE] Manual solution: {solution}")

                        # If solution is empty or not valid, try alternative approach
                        if not solution or (isinstance(solution, list) and len(solution) == 0):
                            logger.warning("[SOLVE] Moment equations didn't yield solution, trying force equilibrium")
                            equations = []

                            # Alternative: Use force and moment equilibrium
                            # 1. Sum of vertical forces = 0
                            total_load = 0
                            for load in self._loads:
                                if load['type'].lower() == 'point':
                                    total_load += load['magnitude']
                                elif load['type'].lower() == 'udl':
                                    length = load['end'] - load['start']
                                    total_load += load['magnitude'] * length

                            logger.debug(f"[SOLVE] Total applied vertical load: {total_load}")

                            # Equation 1: Sum of reactions + applied loads = 0
                            force_eq = sum(unknowns) + total_load
                            equations.append(Eq(force_eq, 0))
                            logger.debug(f"[SOLVE] Force equilibrium: {equations[-1]}")

                            # Equation 2: Sum of moments about a point = 0 (use x=0)
                            # Moment from each reaction = R * distance
                            # Moment from point loads = F * distance
                            # Moment from UDL = w * L * (distance to centroid)
                            moment_eq = 0
                            for unknown in unknowns:
                                # Find which support this reaction belongs to
                                for sup in self._supports:
                                    # Match reaction symbol with support location
                                    if str(sup['location']) in str(unknown):
                                        moment_eq += unknown * sup['location']
                                        logger.debug(f"[SOLVE] Reaction {unknown} at {sup['location']}m")
                                        break

                            # Add moments from applied loads about x=0
                            for load in self._loads:
                                if load['type'].lower() == 'point':
                                    moment_eq += load['magnitude'] * load['start']
                                    logger.debug(f"[SOLVE] Point load {load['magnitude']}kN at {load['start']}m")
                                elif load['type'].lower() == 'udl':
                                    # UDL moment = w * L * distance_to_centroid
                                    udl_length = load['end'] - load['start']
                                    centroid = (load['start'] + load['end']) / 2
                                    moment_contribution = load['magnitude'] * udl_length * centroid
                                    moment_eq += moment_contribution
                                    logger.debug(f"[SOLVE] UDL {load['magnitude']}kN/m from {load['start']}m to {load['end']}m, centroid at {centroid}m")
                                elif load['type'].lower() == 'moment':
                                    # Point moment doesn't depend on location for moment equilibrium
                                    moment_eq += load['magnitude']

                            equations.append(Eq(moment_eq, 0))
                            logger.debug(f"[SOLVE] Moment equilibrium about x=0: {equations[-1]}")

                            # Solve with equilibrium equations
                            solution = sympy_solve(equations, list(unknowns))
                            logger.debug(f"[SOLVE] Solution from equilibrium: {solution}")

                        if solution:
                            # Check if solution is complete (all values are numeric)
                            if isinstance(solution, dict):
                                # Check if any values still contain unknowns
                                remaining_unknowns = set()
                                for val in solution.values():
                                    remaining_unknowns.update(val.free_symbols)

                                remaining_unknowns = remaining_unknowns.intersection(unknowns)

                                if remaining_unknowns:
                                    logger.warning(f"[SOLVE] Solution is parametric, still has unknowns: {remaining_unknowns}")
                                    logger.debug("[SOLVE] Trying to get more equations from sum of forces")

                                    # Add equilibrium: sum of vertical forces = 0
                                    # Get total applied load
                                    total_load = 0
                                    for load in self._loads:
                                        if load['type'].lower() == 'point':
                                            total_load += load['magnitude']
                                        elif load['type'].lower() == 'udl':
                                            length = load['end'] - load['start']
                                            total_load += load['magnitude'] * length

                                    logger.debug(f"[SOLVE] Total applied vertical load: {total_load}")

                                    # Sum of reactions + applied loads = 0
                                    force_eq = sum(solution.values()) + total_load
                                    logger.debug(f"[SOLVE] Force equilibrium equation: {force_eq} = 0")
                                    equations.append(Eq(force_eq, 0))

                                    # Re-solve with additional equation
                                    solution = sympy_solve(equations, list(unknowns))
                                    logger.debug(f"[SOLVE] Solution with force equilibrium: {solution}")

                                # Force numeric evaluation of solution
                                if solution and isinstance(solution, dict):
                                    from sympy import N
                                    numeric_solution = {}
                                    for key, val in solution.items():
                                        try:
                                            numeric_val = N(val)
                                            numeric_solution[key] = numeric_val
                                            logger.debug(f"[SOLVE] {key} = {numeric_val}")
                                        except:
                                            numeric_solution[key] = val
                                            logger.warning(f"[SOLVE] Could not convert {key} to numeric: {val}")
                                    solution = numeric_solution

                            if solution:
                                self.reactions = solution
                                logger.debug("[SOLVE] Successfully calculated reactions manually!")

                    else:
                        logger.debug("[SOLVE] Complex configuration, cannot use simple manual method")
                        logger.debug("[SOLVE] Trying general equilibrium approach")

                        # General approach: Use boundary conditions at support points
                        # For pins/rollers: moment = 0 at those locations
                        for sup in self._supports:
                            if sup['type'].lower() in ['pin', 'roller']:
                                loc = sup['location']
                                M_at_support = M.subs(x_sym, loc)
                                logger.debug(f"[SOLVE] Moment at support {loc}: {M_at_support}")
                                equations.append(Eq(M_at_support, 0))

                        if len(equations) >= len(unknowns):
                            logger.debug(f"[SOLVE] Have {len(equations)} equations for {len(unknowns)} unknowns")
                            logger.debug(f"[SOLVE] Equations: {equations}")

                            solution = sympy_solve(equations[:len(unknowns)], list(unknowns))
                            logger.debug(f"[SOLVE] General solution: {solution}")

                            if solution:
                                self.reactions = solution
                                logger.debug("[SOLVE] Successfully calculated reactions with general method!")

            except Exception as e:
                logger.debug(f"[SOLVE] Manual calculation attempt failed: {type(e).__name__}: {e}")
                import traceback
                logger.debug(f"[SOLVE] Traceback: {traceback.format_exc()}")

            # Final check - maybe reactions is None rather than empty dict
            if self.reactions is None:
                logger.error("[SOLVE] reaction_loads is None")
                self.reactions = {}

        if not self.reactions:
            logger.error("[SOLVE] No reactions calculated after all attempts!")
            raise RuntimeError(
                f"Solver completed but no reactions were calculated.\n\n"
                f"This may be a SymPy version compatibility issue. The beam configuration appears valid:\n"
                f"- Supports: {len(self._supports)} ({', '.join(support_summary)})\n"
                f"- Loads: {len(self._loads)}\n"
                f"- Boundary conditions: {bc}\n\n"
                f"Suggestions:\n"
                f"1. Try updating SymPy: pip install --upgrade sympy\n"
                f"2. Try a simpler configuration (pin at 0, roller at end, single point load)\n"
                f"3. Check SymPy version compatibility\n"
            )

        logger.debug(f"[SOLVE] Reactions calculated: {self.reactions}")
        logger.debug(f"[SOLVE] Number of reactions: {len(self.reactions)}")

        return self.reactions

    def get_plot_data(self, num_points=500):
        """
        Generate numerical data for plotting SFD and BMD.

        Args:
            num_points (int): Number of points to calculate. Defaults to 500.

        Returns:
            pd.DataFrame: DataFrame with columns 'x (m)', 'Shear Force (kN)', 'Bending Moment (kN·m)'
        """
        logger.debug(f"[PLOT_DATA] Generating plot data with {num_points} points")
        x_vals = np.linspace(0, self.length, num_points)
        x_symbol = symbols('x')

        try:
            # Get shear force and bending moment expressions
            shear_expr = self.beam.shear_force()
            moment_expr = self.beam.bending_moment()

            logger.debug(f"[PLOT_DATA] Original shear force expression: {shear_expr}")
            logger.debug(f"[PLOT_DATA] Original bending moment expression: {moment_expr}")

            # Substitute solved reactions into the expressions
            if self.reactions:
                logger.debug(f"[PLOT_DATA] Substituting reactions: {self.reactions}")
                shear_expr = shear_expr.subs(self.reactions)
                moment_expr = moment_expr.subs(self.reactions)

                # Force simplification and numeric evaluation
                from sympy import simplify, N
                shear_expr = simplify(shear_expr)
                moment_expr = simplify(moment_expr)

                logger.debug(f"[PLOT_DATA] Shear force after substitution & simplification: {shear_expr}")
                logger.debug(f"[PLOT_DATA] Bending moment after substitution & simplification: {moment_expr}")

            # Calculate shear force and bending moment at each point
            logger.debug("[PLOT_DATA] Calculating shear force values")
            shear_vals = []
            shear_error_count = 0
            for xi in x_vals:
                try:
                    # Substitute x value and force numeric evaluation
                    val_expr = shear_expr.subs(x_symbol, xi)
                    val = float(N(val_expr))
                    shear_vals.append(val)
                except Exception as e:
                    shear_error_count += 1
                    if shear_error_count <= 3:  # Only log first 3 errors
                        logger.warning(f"[PLOT_DATA] Could not evaluate shear at x={xi}: {e}")
                    shear_vals.append(0)  # Fallback value

            if shear_error_count > 3:
                logger.warning(f"[PLOT_DATA] Total shear evaluation errors: {shear_error_count}/{len(x_vals)}")

            logger.debug(f"[PLOT_DATA] Shear force range: {min(shear_vals):.2f} to {max(shear_vals):.2f}")

            logger.debug("[PLOT_DATA] Calculating bending moment values")
            moment_vals = []
            moment_error_count = 0
            for xi in x_vals:
                try:
                    # Substitute x value and force numeric evaluation
                    val_expr = moment_expr.subs(x_symbol, xi)
                    val = float(N(val_expr))
                    moment_vals.append(val)
                except Exception as e:
                    moment_error_count += 1
                    if moment_error_count <= 3:  # Only log first 3 errors
                        logger.warning(f"[PLOT_DATA] Could not evaluate moment at x={xi}: {e}")
                    moment_vals.append(0)  # Fallback value

            if moment_error_count > 3:
                logger.warning(f"[PLOT_DATA] Total moment evaluation errors: {moment_error_count}/{len(x_vals)}")

            logger.debug(f"[PLOT_DATA] Bending moment range: {min(moment_vals):.2f} to {max(moment_vals):.2f}")

            # Create and return DataFrame
            df = pd.DataFrame({
                'x (m)': x_vals,
                'Shear Force (kN)': shear_vals,
                'Bending Moment (kN·m)': moment_vals
            })

            logger.debug(f"[PLOT_DATA] DataFrame created with {len(df)} rows")
            return df

        except Exception as e:
            logger.error(f"[PLOT_DATA] Failed to generate plot data: {e}")
            import traceback
            logger.error(f"[PLOT_DATA] Traceback: {traceback.format_exc()}")
            raise

    def get_max_shear(self):
        """Get maximum absolute shear force."""
        df = self.get_plot_data()
        return df['Shear Force (kN)'].abs().max()

    def get_max_moment(self):
        """Get maximum absolute bending moment."""
        df = self.get_plot_data()
        return df['Bending Moment (kN·m)'].abs().max()
