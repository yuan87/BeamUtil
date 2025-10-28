"""
BeamUtil - Structural Beam Analysis Application
Main Streamlit UI module
"""

import streamlit as st
import logging
import io
from beam_solver import StructuralBeam
from plotting import create_plots
from utils import generate_excel_download

st.set_page_config(page_title="BeamUtil - SFD & BMD Generator", layout="wide")

st.title("🔧 BeamUtil - Beam Analysis Tool")
st.markdown("Advanced Shear Force and Bending Moment Analysis")

# Initialize session state
if 'supports' not in st.session_state:
    st.session_state.supports = []
if 'point_loads' not in st.session_state:
    st.session_state.point_loads = []
if 'udl_loads' not in st.session_state:
    st.session_state.udl_loads = []
if 'point_moments' not in st.session_state:
    st.session_state.point_moments = []
if 'debug_mode' not in st.session_state:
    st.session_state.debug_mode = False
if 'debug_logs' not in st.session_state:
    st.session_state.debug_logs = []

# Debug mode toggle in sidebar
with st.sidebar.expander("⚙️ Advanced Settings"):
    debug_mode = st.checkbox("🐛 Enable Debug Mode", value=st.session_state.debug_mode)
    st.session_state.debug_mode = debug_mode
    if debug_mode:
        st.info("Debug logs will be captured and displayed")

# Sidebar - Beam Definition
st.sidebar.header("1. Beam Definition")
beam_length = st.sidebar.number_input("Beam Length (m)", min_value=0.1, value=10.0, step=0.5)

# Supports
st.sidebar.header("2. Add Supports")
support_type = st.sidebar.selectbox("Support Type", ["Pin", "Roller", "Fixed"])
support_location = st.sidebar.number_input("Support Location (m)", min_value=0.0, max_value=float(beam_length), value=0.0, step=0.5)

if st.sidebar.button("Add Support"):
    st.session_state.supports.append({
        'type': support_type,
        'location': support_location
    })
    st.sidebar.success(f"Added {support_type} at {support_location}m")

# Point Loads
st.sidebar.header("3. Add Point Load")
point_load_magnitude = st.sidebar.number_input("Magnitude (kN, -ve for downward)", value=-10.0, step=1.0)
point_load_location = st.sidebar.number_input("Location (m)", min_value=0.0, max_value=float(beam_length), value=5.0, step=0.5, key="pl_loc")

if st.sidebar.button("Add Point Load"):
    st.session_state.point_loads.append({
        'magnitude': point_load_magnitude,
        'location': point_load_location
    })
    st.sidebar.success(f"Added Point Load {point_load_magnitude}kN at {point_load_location}m")

# UDL Loads
st.sidebar.header("4. Add Uniformly Distributed Load")
udl_magnitude = st.sidebar.number_input("Magnitude (kN/m, -ve for downward)", value=-5.0, step=0.5)
udl_start = st.sidebar.number_input("Start Location (m)", min_value=0.0, max_value=float(beam_length), value=0.0, step=0.5, key="udl_start")
udl_end = st.sidebar.number_input("End Location (m)", min_value=0.0, max_value=float(beam_length), value=float(beam_length), step=0.5, key="udl_end")

if st.sidebar.button("Add UDL"):
    if udl_end > udl_start:
        st.session_state.udl_loads.append({
            'magnitude': udl_magnitude,
            'start': udl_start,
            'end': udl_end
        })
        st.sidebar.success(f"Added UDL {udl_magnitude}kN/m from {udl_start}m to {udl_end}m")
    else:
        st.sidebar.error("End location must be greater than start location")

# Point Moments
st.sidebar.header("5. Add Point Moment")
point_moment_magnitude = st.sidebar.number_input("Magnitude (kN·m)", value=15.0, step=1.0)
point_moment_location = st.sidebar.number_input("Location (m)", min_value=0.0, max_value=float(beam_length), value=5.0, step=0.5, key="pm_loc")

if st.sidebar.button("Add Point Moment"):
    st.session_state.point_moments.append({
        'magnitude': point_moment_magnitude,
        'location': point_moment_location
    })
    st.sidebar.success(f"Added Point Moment {point_moment_magnitude}kN·m at {point_moment_location}m")

# Display current configuration
st.header("Current Configuration")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.subheader("Supports")
    if st.session_state.supports:
        for i, sup in enumerate(st.session_state.supports):
            st.write(f"{i+1}. {sup['type']} @ {sup['location']}m")
            if st.button(f"Remove Support {i+1}", key=f"rem_sup_{i}"):
                st.session_state.supports.pop(i)
                st.rerun()
    else:
        st.write("No supports added")

with col2:
    st.subheader("Point Loads")
    if st.session_state.point_loads:
        for i, load in enumerate(st.session_state.point_loads):
            st.write(f"{i+1}. {load['magnitude']}kN @ {load['location']}m")
            if st.button(f"Remove Load {i+1}", key=f"rem_pl_{i}"):
                st.session_state.point_loads.pop(i)
                st.rerun()
    else:
        st.write("No point loads added")

with col3:
    st.subheader("UDL Loads")
    if st.session_state.udl_loads:
        for i, udl in enumerate(st.session_state.udl_loads):
            st.write(f"{i+1}. {udl['magnitude']}kN/m from {udl['start']}m to {udl['end']}m")
            if st.button(f"Remove UDL {i+1}", key=f"rem_udl_{i}"):
                st.session_state.udl_loads.pop(i)
                st.rerun()
    else:
        st.write("No UDL loads added")

with col4:
    st.subheader("Point Moments")
    if st.session_state.point_moments:
        for i, moment in enumerate(st.session_state.point_moments):
            st.write(f"{i+1}. {moment['magnitude']}kN·m @ {moment['location']}m")
            if st.button(f"Remove Moment {i+1}", key=f"rem_pm_{i}"):
                st.session_state.point_moments.pop(i)
                st.rerun()
    else:
        st.write("No point moments added")

# Calculate Button
st.markdown("---")
if st.button("🧮 Calculate SFD & BMD", type="primary", use_container_width=True):
    if len(st.session_state.supports) < 1:
        st.error("⚠️ Please add at least one support!")
    elif not st.session_state.point_loads and not st.session_state.udl_loads and not st.session_state.point_moments:
        st.error("⚠️ Please add at least one load or moment!")
    else:
        # Set up debug logging if enabled
        if st.session_state.debug_mode:
            # Create string buffer to capture logs
            log_stream = io.StringIO()
            handler = logging.StreamHandler(log_stream)
            handler.setLevel(logging.DEBUG)
            formatter = logging.Formatter('[%(levelname)s] %(name)s: %(message)s')
            handler.setFormatter(formatter)

            # Get the beam_solver logger and add handler
            beam_logger = logging.getLogger('beam_solver')
            beam_logger.addHandler(handler)
            beam_logger.setLevel(logging.DEBUG)

        try:
            with st.spinner("Calculating..."):
                # Instantiate beam solver
                beam = StructuralBeam(beam_length)

                # Add supports
                for sup in st.session_state.supports:
                    beam.add_support(sup['location'], sup['type'])

                # Add point loads
                for load in st.session_state.point_loads:
                    beam.add_load('point', load['magnitude'], load['location'])

                # Add UDL loads
                for udl in st.session_state.udl_loads:
                    beam.add_load('udl', udl['magnitude'], udl['start'], end=udl['end'])

                # Add point moments
                for moment in st.session_state.point_moments:
                    beam.add_load('moment', moment['magnitude'], moment['location'])

                # Solve the beam
                beam.solve()

                # Get plot data
                df = beam.get_plot_data()

                # Create plots
                fig = create_plots(df)

                # Generate Excel download buffer
                excel_buffer = generate_excel_download(df)

                # Capture debug logs if enabled
                if st.session_state.debug_mode:
                    debug_output = log_stream.getvalue()
                    st.session_state.debug_logs = debug_output
                    beam_logger.removeHandler(handler)

                # Display results in organized layout
                st.success("✅ Analysis Complete!")

                # Display indeterminate beam warning if present
                if hasattr(beam, 'indeterminate_warning'):
                    st.warning(beam.indeterminate_warning)

                result_col1, result_col2 = st.columns([2, 1])

                with result_col1:
                    st.subheader("📈 Diagrams")
                    st.pyplot(fig)

                with result_col2:
                    st.subheader("📊 Reaction Forces")
                    reactions = beam.reactions
                    for reaction, value in reactions.items():
                        st.write(f"**{reaction}:** {float(value):.3f} kN or kN·m")

                    st.markdown("---")
                    st.subheader("📥 Export Data")
                    st.download_button(
                        label="📊 Download Results to Excel",
                        data=excel_buffer,
                        file_name="beam_analysis_results.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )

                # Show debug logs if enabled
                if st.session_state.debug_mode and st.session_state.debug_logs:
                    st.markdown("---")
                    with st.expander("🐛 Debug Logs", expanded=True):
                        st.code(st.session_state.debug_logs, language="log")

        except Exception as e:
            # Capture debug logs if enabled and error occurred
            if st.session_state.debug_mode:
                debug_output = log_stream.getvalue()
                st.session_state.debug_logs = debug_output
                beam_logger.removeHandler(handler)

            st.error(f"❌ Error during calculation: {str(e)}")

            # Show debug logs first if available
            if st.session_state.debug_mode and st.session_state.debug_logs:
                with st.expander("🐛 Debug Logs (Error Context)", expanded=True):
                    st.code(st.session_state.debug_logs, language="log")

            # Provide helpful debugging information
            with st.expander("🔍 Troubleshooting Tips"):
                st.markdown("""
                **Common issues and solutions:**

                1. **Insufficient or invalid supports:**
                   - Ensure you have enough supports for a stable structure
                   - Pin/Roller: Need at least 2 supports for a simply-supported beam
                   - Fixed: Can be used alone for cantilever beams

                2. **Missing loads:**
                   - Add at least one load (point load, UDL, or moment)

                3. **Invalid load positions:**
                   - Ensure all loads are within the beam length (0 to {:.1f}m)
                   - For UDL: end location must be greater than start location

                4. **Statically indeterminate system:**
                   - Too many supports may create an unsolvable system
                   - Try simplifying your support configuration

                5. **Numerical issues:**
                   - Very large or very small load values may cause problems
                   - Try using reasonable engineering values (kN, m scale)

                **Your current configuration:**
                - Beam length: {:.1f}m
                - Supports: {}
                - Point loads: {}
                - UDL loads: {}
                - Point moments: {}
                """.format(
                    beam_length,
                    beam_length,
                    len(st.session_state.supports),
                    len(st.session_state.point_loads),
                    len(st.session_state.udl_loads),
                    len(st.session_state.point_moments)
                ))

                st.markdown("**Full error details:**")
                st.code(f"{type(e).__name__}: {str(e)}")

# Reset button
if st.sidebar.button("🔄 Reset All", type="secondary"):
    st.session_state.supports = []
    st.session_state.point_loads = []
    st.session_state.udl_loads = []
    st.session_state.point_moments = []
    st.rerun()
