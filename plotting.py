"""
Plotting Module
Contains functions for creating SFD and BMD plots using Matplotlib.
"""

import matplotlib.pyplot as plt


def create_plots(df):
    """
    Create Shear Force and Bending Moment Diagrams.

    Args:
        df (pd.DataFrame): DataFrame with columns 'x (m)', 'Shear Force (kN)', 'Bending Moment (kN·m)'

    Returns:
        matplotlib.figure.Figure: Figure object containing the plots
    """
    # Extract data from DataFrame
    x_vals = df['x (m)'].values
    shear_vals = df['Shear Force (kN)'].values
    moment_vals = df['Bending Moment (kN·m)'].values

    # Create figure with two subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9))

    # Shear Force Diagram
    ax1.plot(x_vals, shear_vals, 'b-', linewidth=2.5)
    ax1.axhline(y=0, color='k', linestyle='-', linewidth=0.8)
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.set_xlabel('Position along beam (m)', fontsize=13, fontweight='bold')
    ax1.set_ylabel('Shear Force (kN)', fontsize=13, fontweight='bold')
    ax1.set_title('Shear Force Diagram (SFD)', fontsize=15, fontweight='bold', pad=15)
    ax1.fill_between(x_vals, shear_vals, alpha=0.25, color='blue')

    # Bending Moment Diagram
    ax2.plot(x_vals, moment_vals, 'r-', linewidth=2.5)
    ax2.axhline(y=0, color='k', linestyle='-', linewidth=0.8)
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.set_xlabel('Position along beam (m)', fontsize=13, fontweight='bold')
    ax2.set_ylabel('Bending Moment (kN·m)', fontsize=13, fontweight='bold')
    ax2.set_title('Bending Moment Diagram (BMD)', fontsize=15, fontweight='bold', pad=15)
    ax2.fill_between(x_vals, moment_vals, alpha=0.25, color='red')

    plt.tight_layout()

    return fig
