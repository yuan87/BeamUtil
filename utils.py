"""
Utility Module
Contains helper functions for data export and other utilities.
"""

import io
import pandas as pd


def generate_excel_download(df):
    """
    Generate an Excel file from a DataFrame for download.

    Args:
        df (pd.DataFrame): DataFrame containing the data to export

    Returns:
        io.BytesIO: Buffer containing the Excel file data
    """
    # Create Excel file in memory
    buffer = io.BytesIO()

    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='SFD_BMD_Data')

    # Reset buffer position to the beginning
    buffer.seek(0)

    return buffer
