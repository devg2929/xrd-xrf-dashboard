from pathlib import Path
import base64
import re
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "processed"

st.set_page_config(
    page_title="Scientific Rock XRF-XRD Dashboard",
    page_icon="🪨",
    layout="wide",
    initial_sidebar_state="expanded",
)

px.defaults.template = "plotly_white"

GROUP_COLORS = {
    "Silicate Framework": "#3B82F6",
    "Alkali Alkaline Earth": "#10B981",
    "Transition Metals": "#F97316",
    "Chalcogens Halides": "#8B5CF6",
    "Precious High Z": "#F43F5E",
    "Rare Earths": "#06B6D4",
    "Metalloids": "#EAB308",
    "Other": "#6B7280",
}

SAMPLE_PALETTE = [
    "#3B82F6", "#10B981", "#F97316", "#8B5CF6", "#F43F5E", "#06B6D4", "#EAB308",
    "#14B8A6", "#EC4899", "#F59E0B", "#6366F1", "#84CC16", "#0EA5E9", "#A855F7",
    "#EF4444", "#22C55E", "#F472B6", "#FACC15", "#38BDF8"
]

st.markdown("""
<style>
    .main {
        background: linear-gradient(180deg, #F8FAFC 0%, #EEF4FB 100%);
    }
    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 2rem;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #1F2937 100%);
    }
    section[data-testid="stSidebar"] * {
        color: #F9FAFB;
    }
    .hero {
        padding: 1.35rem 1.55rem;
        border-radius: 24px;
        background: linear-gradient(135deg, #0F172A 0%, #164E63 48%, #1D4ED8 100%);
        color: white;
        margin-bottom: 1.1rem;
        box-shadow: 0 14px 34px rgba(15, 23, 42, 0.18);
        border: 1px solid rgba(255,255,255,.08);
    }
    .hero h1 {margin:0; font-size: 2.1rem; letter-spacing: .2px;}
    .hero p {font-size: 1rem; color: #DBEAFE; margin-top: .45rem; margin-bottom: 0;}
    .metric-card {
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FBFF 100%);
        border: 1px solid #DCE7F3;
        padding: 1rem 1.05rem;
        border-radius: 18px;
        box-shadow: 0 8px 24px rgba(30, 41, 59, 0.07);
        min-height: 105px;
    }
    .metric-card .label {font-size: .82rem; color: #64748B; text-transform: uppercase; letter-spacing: .08em;}
    .metric-card .value {font-size: 1.8rem; font-weight: 800; color: #0F172A; margin-top: .15rem;}
    .soft-card {
        background: rgba(255,255,255,0.92);
        border: 1px solid #DDE7F3;
        border-radius: 18px;
        padding: 1rem 1.15rem;
        box-shadow: 0 8px 22px rgba(30, 41, 59, 0.05);
        margin-bottom: .9rem;
    }
    .warning-box {
        background: linear-gradient(90deg, #FFF7ED 0%, #FFFBEB 100%);
        border: 1px solid #FCD34D;
        color: #7C2D12;
        padding: .95rem 1rem;
        border-radius: 16px;
        font-size: .94rem;
        margin-bottom: .8rem;
    }
    .tag {
        display: inline-block;
        padding: .30rem .60rem;
        border-radius: 999px;
        background: #DBEAFE;
        color: #1D4ED8;
        font-size: .82rem;
        margin-right: .35rem;
        margin-bottom: .4rem;
        font-weight: 600;
    }
    .small-note {
        color: #475569;
        font-size: .88rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    samples = pd.read_csv(DATA / "samples.csv", dtype={"sample_id": str})
    xrf_long = pd.read_csv(DATA / "xrf_long.csv", dtype={"sample_id": str})
    xrf_wide = pd.read_csv(DATA / "xrf_wide.csv", dtype={"sample_id": str})
    xrd_peaks = pd.read_csv(DATA / "xrd_peaks.csv", dtype={"sample_id": str})
    xrd_summary = pd.read_csv(DATA / "xrd_summary.csv", dtype={"sample_id": str})
    return samples.fillna(""), xrf_long.fillna(0), xrf_wide.fillna(0), xrd_peaks.fillna(0), xrd_summary.fillna("")

samples, xrf_long, xrf_wide, xrd_peaks, xrd_summary = load_data()

ELEMENT_GROUPS = {
    "silicate_framework": ["Si", "Al"],
    "alkali_alkaline_earth": ["K", "Ca", "Rb", "Sr", "Ba"],
    "transition_metals": ["Ti", "V", "Cr", "Mn", "Fe", "Ni", "Cu", "Zn", "Zr", "Nb", "Mo", "W", "Ta"],
    "chalcogens_halides": ["S", "Cl", "Se", "Br"],
    "precious_high_Z": ["Ag", "Pt", "Au", "Pb", "Bi", "Os", "Ir", "Re"],
    "rare_earths": ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Er", "Tm", "Yb", "Lu", "Y", "Th"],
    "metalloids": ["P", "Ge", "As"],
}

def element_group(element):
    for group, elems in ELEMENT_GROUPS.items():
        if element in elems:
            return group.replace("_", " ").title()
    return "Other"

xrf_long["element_group"] = xrf_long["element"].astype(str).apply(element_group)
if "sample_id" in xrf_wide.columns:
    xrf_wide["sample_id"] = xrf_wide["sample_id"].astype(str)

sample_ids = samples["sample_id"].astype(str).tolist()

def sample_label(x):
    row = samples[samples["sample_id"] == str(x)].iloc[0]
    name = str(row.get("rock_name", "")).strip()
    return f"Sample {x}" if not name or name == str(x) else f"Sample {x} - {name}"

st.sidebar.title("🪨 Rock Library")
st.sidebar.markdown("### Sample navigator")
if "selected_sample" not in st.session_state:
    st.session_state.selected_sample = sample_ids[0]

search_text = st.sidebar.text_input("Search sample ID", value=str(st.session_state.selected_sample))
search_text = re.sub(r"[^0-9]", "", str(search_text)).zfill(2) if str(search_text).strip() else st.session_state.selected_sample
if search_text in sample_ids:
    st.session_state.selected_sample = search_text

current_index = sample_ids.index(st.session_state.selected_sample)
prev_col, next_col = st.sidebar.columns(2)
with prev_col:
    if st.button("⬅ Previous", use_container_width=True) and current_index > 0:
        st.session_state.selected_sample = sample_ids[current_index - 1]
with next_col:
    if st.button("Next ➡", use_container_width=True) and current_index < len(sample_ids) - 1:
        st.session_state.selected_sample = sample_ids[current_index + 1]

selected = st.sidebar.radio(
    "Browse all samples",
    options=sample_ids,
    index=sample_ids.index(st.session_state.selected_sample),
    format_func=sample_label,
)
st.session_state.selected_sample = selected
st.sidebar.markdown("---")
st.sidebar.caption("Use the tabs to move from rock-level results to cross-sample scientific comparisons.")

srow = samples[samples["sample_id"] == selected].iloc[0]
sxrf = xrf_long[xrf_long["sample_id"] == selected].copy().sort_values("concentration_pct", ascending=False)
sxrd = xrd_peaks[xrd_peaks["sample_id"] == selected].copy()

st.markdown(f"""
<div class="hero">
<h1>Scientific Rock Dashboard: Sample {selected}</h1>
<p>XRF elemental composition, XRD peak diagnostics, laboratory report viewer, heatmaps, colorful 3D composition graphics, and comparative analytics.</p>
</div>
""", unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f"<div class='metric-card'><div class='label'>Rock samples</div><div class='value'>{len(samples)}</div></div>", unsafe_allow_html=True)
with k2:
    xrf_count = int(samples["xrf_report"].astype(str).str.len().gt(0).sum())
    st.markdown(f"<div class='metric-card'><div class='label'>XRF reports</div><div class='value'>{xrf_count}</div></div>", unsafe_allow_html=True)
with k3:
    xrd_count = int(samples["has_xrd"].astype(str).str.lower().eq("yes").sum())
    st.markdown(f"<div class='metric-card'><div class='label'>XRD reports</div><div class='value'>{xrd_count}</div></div>", unsafe_allow_html=True)
with k4:
    top_element = sxrf.iloc[0]["element"] if len(sxrf) else "NA"
    top_value = float(sxrf.iloc[0]["concentration_pct"]) if len(sxrf) else 0
    st.markdown(f"<div class='metric-card'><div class='label'>Dominant signal</div><div class='value'>{top_element} {top_value:.1f}%</div></div>", unsafe_allow_html=True)

st.markdown(
    "<div class='warning-box'><b>Scientific caution:</b> the dashboard uses values extracted from the supplied XRF reports and shows them as reported elemental percentages. Unusual high-value signals such as Au, Ta, Pt, As, or rare-earth elements should be treated as screening signals until verified by calibrated laboratory geochemistry and mineralogical confirmation.</div>",
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Sample profile", "XRF composition", "XRD analysis", "Reports", "All-sample comparison"])

with tab1:
    c1, c2 = st.columns([0.95, 1.05])
    with c1:
        img_path = ROOT / str(srow["image_path"])
        if img_path.exists():
            st.image(str(img_path), caption=f"Rock image: Sample {selected}", use_container_width=True)
        st.markdown("<div class='soft-card'>", unsafe_allow_html=True)
        st.subheader("Sample metadata")
        st.write(f"**Sample ID:** {selected}")
        st.write(f"**XRF normalisation factor:** {srow.get('normalisation_factor', 'NA')}")
        st.write(f"**XRF measurement time:** {srow.get('xrf_measurement_time', 'NA')}")
        st.write(f"**XRD available:** {srow.get('has_xrd', 'No')}")
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='soft-card'>", unsafe_allow_html=True)
        st.subheader("Automated scientific interpretation")
        signature = str(srow.get("scientific_signature", "")).strip() or "No signature available"
        interpretation = str(srow.get("auto_interpretation", "")).strip() or "No interpretation available."
        dominant_elements = str(srow.get("dominant_elements", "")).strip() or "Not populated"
        st.markdown(f"<span class='tag'>{signature}</span>", unsafe_allow_html=True)
        st.write(interpretation)
        st.markdown("**Dominant reported elements:**")
        st.write(dominant_elements)
        st.markdown("</div>", unsafe_allow_html=True)
        top = sxrf.head(8).sort_values("concentration_pct")
        fig = px.bar(
            top,
            x="concentration_pct",
            y="element",
            orientation="h",
            text="concentration_pct",
            color="element_group",
            color_discrete_map=GROUP_COLORS,
            title="Top reported elemental signals",
        )
        fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig.update_layout(height=430, margin=dict(l=10, r=10, t=55, b=10), xaxis_title="Concentration (%)", yaxis_title="Element", legend_title="Element group")
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    left, right = st.columns([1.1, 1])
    with left:
        st.subheader("Full XRF composition table")
        display = sxrf.copy()
        display["abundance_class"] = pd.cut(display["concentration_pct"], bins=[-0.001, 0.1, 1, 5, 100], labels=["Very low", "Trace", "Minor", "Major"])
        st.dataframe(display[["element", "element_group", "concentration_pct", "abundance_class"]], use_container_width=True, hide_index=True)
    with right:
        st.subheader("Element group contribution")
        grp = sxrf.groupby("element_group", as_index=False)["concentration_pct"].sum().sort_values("concentration_pct", ascending=False)
        fig = px.pie(
            grp,
            values="concentration_pct",
            names="element_group",
            color="element_group",
            color_discrete_map=GROUP_COLORS,
            hole=.48,
            title="Grouped reported composition",
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(height=500, margin=dict(l=5, r=5, t=55, b=5), legend_title="Element group")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("XRF heatmap for selected sample")
    heat = sxrf.pivot_table(index="element_group", columns="element", values="concentration_pct", aggfunc="sum").fillna(0)
    fig = px.imshow(
        heat,
        aspect="auto",
        text_auto=".1f",
        color_continuous_scale="Turbo",
        title="Elemental concentration heatmap (%)",
    )
    fig.update_layout(height=460, margin=dict(l=10, r=10, t=55, b=10), coloraxis_colorbar_title="%")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("3D composition signature")
    tmp = sxrf.head(18).copy().reset_index(drop=True)
    tmp["rank"] = np.arange(1, len(tmp) + 1)
    groups = list(dict.fromkeys(tmp["element_group"].tolist()))
    group_to_code = {g: i + 1 for i, g in enumerate(groups)}
    tmp["group_code"] = tmp["element_group"].map(group_to_code)

    fig = go.Figure()
    for _, row in tmp.iterrows():
        fig.add_trace(
            go.Scatter3d(
                x=[row["rank"], row["rank"]],
                y=[row["group_code"], row["group_code"]],
                z=[0, row["concentration_pct"]],
                mode="lines",
                line=dict(color="rgba(148,163,184,0.55)", width=5),
                showlegend=False,
                hoverinfo="skip",
            )
        )

    for group_name, gdf in tmp.groupby("element_group"):
        fig.add_trace(
            go.Scatter3d(
                x=gdf["rank"],
                y=gdf["group_code"],
                z=gdf["concentration_pct"],
                mode="markers+text",
                name=group_name,
                text=gdf["element"],
                textposition="top center",
                marker=dict(
                    size=np.clip(gdf["concentration_pct"] * 1.35, 8, 34),
                    color=GROUP_COLORS.get(group_name, "#6B7280"),
                    opacity=0.92,
                    line=dict(color="white", width=2),
                    symbol="circle",
                ),
                hovertemplate=(
                    "Element: %{text}<br>Rank: %{x}<br>Group: " + group_name +
                    "<br>Concentration: %{z:.2f}%<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        height=620,
        margin=dict(l=0, r=0, t=25, b=0),
        legend_title="Element group",
        scene=dict(
            xaxis=dict(title="Element rank", backgroundcolor="rgba(239,246,255,0.8)", gridcolor="#CBD5E1"),
            yaxis=dict(
                title="Element group",
                tickmode="array",
                tickvals=list(group_to_code.values()),
                ticktext=list(group_to_code.keys()),
                backgroundcolor="rgba(236,253,245,0.8)",
                gridcolor="#CBD5E1",
            ),
            zaxis=dict(title="Concentration (%)", backgroundcolor="rgba(255,247,237,0.85)", gridcolor="#CBD5E1"),
            camera=dict(eye=dict(x=1.55, y=1.45, z=1.1)),
        ),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("<p class='small-note'>Marker size scales with concentration, colors show element groups, and vertical stems make composition differences easier to interpret.</p>", unsafe_allow_html=True)

with tab3:
    if sxrd.empty:
        st.info("No XRD report is available for this sample. The dashboard still provides XRF-based composition analytics.")
    else:
        meta_xrd = xrd_summary[xrd_summary["sample_id"] == selected].iloc[0]
        st.markdown("<div class='soft-card'>", unsafe_allow_html=True)
        st.subheader("XRD measurement summary")
        st.write(f"**Measurement date:** {meta_xrd.get('xrd_measurement_date', '')}")
        st.write(f"**Scan range:** {meta_xrd.get('scan_range', '')}")
        st.write(f"**Step width:** {meta_xrd.get('step_width_deg', '')}°")
        st.write(f"**Scan speed:** {meta_xrd.get('scan_speed_deg_per_min', '')} deg./min.")
        peaks_count = int(float(meta_xrd.get('peaks_count', 0) or 0))
        st.write(f"**Number of detected peaks:** {peaks_count}")
        st.write(f"**Strongest peaks:** {meta_xrd.get('strongest_peaks_text', '')}")
        st.markdown("</div>", unsafe_allow_html=True)
        st.subheader("XRD peak profile")
        sxrd = sxrd.sort_values("two_theta_deg")
        fig = px.line(sxrd, x="two_theta_deg", y="height_cps", markers=True, title="XRD peak height profile")
        fig.update_traces(line=dict(color="#2563EB", width=3), marker=dict(size=8, color="#F97316"))
        fig.update_layout(height=480, xaxis_title="2θ (degrees)", yaxis_title="Peak height (cps)", margin=dict(l=10, r=10, t=55, b=10))
        st.plotly_chart(fig, use_container_width=True)
        top_peaks = sxrd.sort_values("height_cps", ascending=False).head(10)
        fig = px.bar(top_peaks.sort_values("height_cps"), x="height_cps", y="two_theta_deg", orientation="h", title="Top 10 XRD peaks by height", text="height_cps", color="height_cps", color_continuous_scale="Sunset")
        fig.update_layout(height=430, xaxis_title="Height (cps)", yaxis_title="2θ (degrees)")
        st.plotly_chart(fig, use_container_width=True)
        st.subheader("Full XRD peak list")
        st.dataframe(sxrd[["peak_no", "two_theta_deg", "d_angstrom", "height_cps", "fwhm_deg", "integrated_intensity_cps_deg", "integral_width_deg", "asym_factor"]], use_container_width=True, hide_index=True)
        st.markdown("**Interpretive note:** phase names were not populated in the supplied XRD reports. Therefore, this dashboard visualizes peak positions and intensities but does not claim mineral identification unless a future phase-matched report is added.")

with tab4:
    st.subheader("Original laboratory reports")

    def embed_pdf(path):
        file_path = ROOT / str(path)
        if not file_path.exists():
            st.warning("Report file not found.")
            return
        b64 = base64.b64encode(file_path.read_bytes()).decode("utf-8")
        st.markdown(
            f'<iframe src="data:application/pdf;base64,{b64}" width="100%" height="760" type="application/pdf" style="border:1px solid #CBD5E1;border-radius:14px;background:white;"></iframe>',
            unsafe_allow_html=True,
        )
        st.download_button("Download PDF report", data=file_path.read_bytes(), file_name=file_path.name, mime="application/pdf")

    r1, r2 = st.columns(2)
    with r1:
        st.markdown("### XRF PDF")
        embed_pdf(srow["xrf_report"])
    with r2:
        st.markdown("### XRD report")
        if isinstance(srow["xrd_report"], str) and srow["xrd_report"]:
            fp = ROOT / srow["xrd_report"]
            if fp.exists():
                st.info("The supplied XRD report is a Word .doc file. The peak data are extracted and displayed in the XRD tab; download the original report here.")
                st.download_button("Download XRD Word report", data=fp.read_bytes(), file_name=fp.name, mime="application/msword")
            else:
                st.warning("XRD report path is listed, but the file was not found.")
        else:
            st.info("No XRD report supplied for this sample.")

with tab5:
    st.subheader("Cross-sample scientific comparison")
    default_elements = [e for e in ["Fe", "Si", "K", "Au", "Ta", "Ca", "Mn", "As"] if e in xrf_long["element"].unique()]
    selected_elements = st.multiselect("Choose elements for comparison", sorted(xrf_long["element"].unique()), default=default_elements)
    if selected_elements:
        comp = xrf_long[xrf_long["element"].isin(selected_elements)].copy()
        heat = comp.pivot_table(index="sample_id", columns="element", values="concentration_pct", aggfunc="sum").fillna(0)
        fig = px.imshow(heat, aspect="auto", text_auto=".1f", color_continuous_scale="Viridis", title="All-sample elemental heatmap (%)")
        fig.update_layout(height=650, margin=dict(l=10, r=10, t=55, b=10), coloraxis_colorbar_title="%")
        st.plotly_chart(fig, use_container_width=True)
        fig = px.bar(comp, x="sample_id", y="concentration_pct", color="element", barmode="group", title="Selected element comparison across samples", color_discrete_sequence=px.colors.qualitative.Bold)
        fig.update_layout(height=520, xaxis_title="Sample", yaxis_title="Concentration (%)")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("3D all-sample map: Fe-Si-Au space")
    wide = xrf_wide.copy()
    for col in ["Fe", "Si", "Au", "K", "Ta"]:
        if col not in wide.columns:
            wide[col] = 0
    sample_color_map = {sid: SAMPLE_PALETTE[i % len(SAMPLE_PALETTE)] for i, sid in enumerate(sorted(wide["sample_id"].astype(str).unique()))}
    wide = wide.merge(samples[["sample_id", "has_xrd", "scientific_signature"]], on="sample_id", how="left")
    fig = px.scatter_3d(
        wide,
        x="Fe",
        y="Si",
        z="Au",
        color="sample_id",
        symbol="has_xrd",
        size=np.maximum(pd.to_numeric(wide.get("Ta", 0), errors="coerce").fillna(0) + 1, 2),
        hover_name="sample_id",
        hover_data={"scientific_signature": True, "has_xrd": True, "Fe": ':.2f', "Si": ':.2f', "Au": ':.2f', "Ta": ':.2f'},
        title="3D comparison: Fe vs Si vs Au; marker size reflects Ta",
        color_discrete_map=sample_color_map,
    )
    fig.update_traces(marker=dict(opacity=0.92, line=dict(color="white", width=1.5)))
    fig.update_layout(
        height=640,
        scene=dict(
            xaxis_title="Fe (%)",
            yaxis_title="Si (%)",
            zaxis_title="Au (%)",
            xaxis=dict(backgroundcolor="rgba(239,246,255,0.8)", gridcolor="#CBD5E1"),
            yaxis=dict(backgroundcolor="rgba(236,253,245,0.8)", gridcolor="#CBD5E1"),
            zaxis=dict(backgroundcolor="rgba(255,247,237,0.8)", gridcolor="#CBD5E1"),
            camera=dict(eye=dict(x=1.45, y=1.35, z=1.05)),
        ),
        margin=dict(l=0, r=0, t=50, b=0),
        legend_title="Sample ID",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sample summary table")
    st.dataframe(samples[["sample_id", "scientific_signature", "dominant_elements", "has_xrd", "normalisation_factor"]], use_container_width=True, hide_index=True)
