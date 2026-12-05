import numpy as np
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="RHB-1",
    page_icon="◉",
    layout="wide",
)

# -------------------- Page styling --------------------
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at 50% 20%, #101a38 0, #080d1c 38%, #03050c 100%);
        color: #f4f7ff;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1800px;
        padding-top: 1.5rem;
    }

    .glass-card {
        background: rgba(14, 20, 43, 0.78);
        border: 1px solid rgba(137, 161, 255, 0.18);
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.28);
        backdrop-filter: blur(10px);
    }

    .object-title {
        font-size: 42px;
        font-weight: 760;
        line-height: 1;
        letter-spacing: 0.06em;
        margin-bottom: 10px;
    }

    .object-subtitle {
        color: #98a9d8;
        font-size: 13px;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 18px;
    }

    .fact-label {
        color: #91a1ca;
        font-size: 12px;
        text-transform: uppercase;
        letter-weight: 700;
        letter-spacing: 0.08em;
    }

    .fact-value {
        color: #ffffff;
        font-size: 20px;
        font-weight: 660;
        margin-bottom: 14px;
    }

    .model-badges {
        display: flex;
        flex-direction: column;
        align-items: flex-end;
        gap: 8px;
        margin-top: 8px;
    }

    .scale-badge {
        background: rgba(9, 14, 31, 0.92);
        border: 1px solid rgba(173, 195, 255, 0.28);
        border-radius: 8px;
        padding: 8px 11px;
        color: #bbc9ed;
        font-size: 12px;
    }

    .model-column {
        position: relative;
    }

    .plotly .cursor-crosshair {
        cursor: crosshair;
    }

    .small-note {
        color: #8996b7;
        font-size: 11px;
        margin-top: 8px;
    }

    .info-divider {
        border: 0;
        border-top: 1px solid rgba(137, 161, 255, 0.18);
        margin: 14px 0;
    }

    div[data-testid="stMetric"] {
        background: rgba(13, 19, 40, 0.65);
        border: 1px solid rgba(137, 161, 255, 0.12);
        border-radius: 10px;
        padding: 10px 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------- Model parameters --------------------
G = 6.67430e-11
SOLAR_MASS = 1.98847e30
PARSEC_M = 3.0856775814913673e16
KPC_M = 1000 * PARSEC_M

BLACK_HOLE_MASS_SOLAR = 8.5e7
BLACK_HOLE_MASS_KG = BLACK_HOLE_MASS_SOLAR * SOLAR_MASS

st.markdown(
    '<div class="object-subtitle">Black hole ejection • simplified illustrative model</div>',
    unsafe_allow_html=True,
)

left, right = st.columns([3.2, 1], gap="large")

# -------------------- 3D model --------------------
with left:
    st.markdown('<div class="model-column">', unsafe_allow_html=True)

    # Synthetic but structured star-trail data.
    t = np.linspace(0, 1, 31)

    trail_x = 1.15 * (t - 0.5)
    trail_y = 0.42 * np.sin(t * np.pi * 2.1)
    trail_z = 0.58 * np.cos(t * np.pi * 1.35) - 0.15

    distance_kpc = 22.0 - 14.0 * t
    # Schematic color values for visualization, not measured HST photometry.
    f606w_minus_f814w = 0.35 + 0.8 * t

    star_hover_text = [
        (
            f"<b>Trail star {i + 1}</b><br>"
            f"Distance from original galaxy: {distance_kpc[i]:.1f} kpc<br>"
            f"Schematic F606W − F814W color: {f606w_minus_f814w[i]:.2f} mag<br>"
            "Illustration only; not an observed HST measurement or age estimate"
        )
        for i in range(len(t))
    ]

    fig = go.Figure()

    # Star trail line.
    fig.add_trace(
        go.Scatter3d(
            x=trail_x,
            y=trail_y,
            z=trail_z,
            mode="lines",
            line=dict(color="#809cff", width=7),
            hoverinfo="skip",
            showlegend=False,
        )
    )

    # Individual stars create readable hover targets.
    fig.add_trace(
        go.Scatter3d(
            x=trail_x,
            y=trail_y,
            z=trail_z,
            mode="markers",
            marker=dict(
                size=6,
                color=f606w_minus_f814w,
                colorscale=[
                    [0, "#6f91ff"],
                    [0.5, "#e5dcff"],
                    [1, "#ffad72"],
                ],
                cmin=0.35,
                cmax=1.15,
                opacity=0.95,
                line=dict(width=0),
            ),
            text=star_hover_text,
            hovertemplate="%{text}<extra></extra>",
            showlegend=False,
        )
    )

    # Simplified black hole sphere.
    u = np.linspace(0, 2 * np.pi, 28)
    v = np.linspace(0, np.pi, 18)
    sphere_radius = 0.09
    sx = sphere_radius * np.outer(np.cos(u), np.sin(v))
    sy = sphere_radius * np.outer(np.sin(u), np.sin(v))
    sz = sphere_radius * np.outer(np.ones_like(u), np.cos(v))

    fig.add_trace(
        go.Mesh3d(
            x=sx.ravel(),
            y=sy.ravel(),
            z=sz.ravel(),
            color="#02030a",
            opacity=1,
            lighting=dict(
                ambient=0.15,
                diffuse=0.15,
                specular=0.15,
                roughness=0.9,
            ),
            showlegend=False,
            hovertemplate="<b>RHB-1</b><br>Receding black hole candidate<extra></extra>",
        )
    )

    # Accretion disk.
    disk_angles = np.linspace(0, 2 * np.pi, 180)
    disk_radii = np.linspace(0.11, 0.28, 11)
    disk_x = []
    disk_y = []
    disk_z = []
    disk_hover = []

    for radius in disk_radii:
        disk_x.extend(radius * np.cos(disk_angles))
        disk_y.extend(radius * np.sin(disk_angles))
        disk_z.extend(np.zeros_like(disk_angles) + 0.015)
        disk_hover.extend(["Accretion disk"] * len(disk_angles))

    fig.add_trace(
        go.Scatter3d(
            x=disk_x,
            y=disk_y,
            z=disk_z,
            mode="markers",
            marker=dict(
                size=2.2,
                color="#7ea2ff",
                opacity=0.55,
            ),
            hovertemplate="<b>Accretion disk</b><extra></extra>",
            showlegend=False,
        )
    )

    fig.update_layout(
        height=650,
        margin=dict(l=0, r=0, t=15, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        scene=dict(
            bgcolor="rgba(0,0,0,0)",
            xaxis=dict(
                title="kpc",
                showbackground=False,
                gridcolor="rgba(130,145,190,0.12)",
                zerolinecolor="rgba(130,145,190,0.18)",
                color="#8998bd",
            ),
            yaxis=dict(
                title="",
                showbackground=False,
                gridcolor="rgba(130,145,190,0.10)",
                zerolinecolor="rgba(130,145,190,0.18)",
                color="#8998bd",
            ),
            zaxis=dict(
                title="",
                showbackground=False,
                gridcolor="rgba(130,145,190,0.10)",
                zerolinecolor="rgba(130,145,190,0.18)",
                color="#8998bd",
            ),
            camera=dict(
                eye=dict(x=1.45, y=1.25, z=0.9),
                projection=dict(type="perspective"),
            ),
            aspectmode="data",
        ),
        hoverlabel=dict(
            bgcolor="#10182f",
            bordercolor="#738bdd",
            font=dict(
                color="#ffffff",
                family="Arial",
                size=12,
            ),
        ),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "scrollZoom": True,
            "displayModeBar": True,
            "displaylogo": False,
        },
    )

    st.markdown(
        """
        <div class="model-badges">
            <div class="scale-badge">
                Model scale<br>
                <strong>1 unit : 5 kpc</strong>
            </div>
            <div class="scale-badge">
                Simplified units<br>
                <strong>1 kpc ≈ 3,262 light-years</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

# -------------------- Black hole ejection theory --------------------
with right:
    with st.container(height=650, border=False):
        st.markdown('<div class="object-title">RBH-1</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="object-subtitle">A possible runaway black hole and a star-forming wake</div>',
            unsafe_allow_html=True,
        )

        st.markdown('<hr class="info-divider">', unsafe_allow_html=True)
        st.markdown("### How could a black hole be ejected?")
        st.write(
            "Physicists believe there are black holes in the centre of galaxies, however "
            "they can be displaced from their host galaxies through powerful "
            "interactions. Two proposed mechanisms are gravitational-wave recoil "
            "after a black-hole merger, and a three-body interaction involving "
            "multiple black holes."
        )

        st.markdown('<hr class="info-divider">', unsafe_allow_html=True)
        st.markdown("### One possible route: gravitational-wave recoil")
        st.markdown(
            """
            When two black holes merge, they can emit gravitational waves
            unevenly. The merged black hole may get a recoil kick and move away
            from its galaxy.
            """
        )

        st.markdown('<hr class="info-divider">', unsafe_allow_html=True)
        st.markdown("### Another route: a three-body interaction")
        st.markdown(
            """
            Two black holes orbit each other as a pair. A third massive object
            passes close by and trades energy with them. One black hole can gain
            speed and be flung out of the galaxy.
            """
        )

# -------------------- Accessible explanation --------------------
st.markdown(
    """
    <section class="glass-card" aria-labelledby="three-body-title">
        <h2 id="three-body-title">How a three-body ejection can make a star trail</h2>
        <p>
            In this cenario two black holes are orbiting one another. A third massive object
            swings past and changes their motion, like a gravitational slingshot.
            One black hole can be flung away; this is called a
            <strong>three-body ejection</strong>.
        </p>
        <p>
            As the black hole travels through gas, its gravity bends and
            compresses gas behind it. If that gas becomes dense enough, it can
            collapse and form new stars. The stars are made from the gas in the
            wake; they are not simply a trail of stars pulled along by the black
            hole.
        </p>
        <p>
            This is a proposed explanation for the RHB-1 candidate, not a
            confirmed account of how its trail formed. The 3D trail shown here
            is a simplified illustration.
        </p>
        <h3>How HST colors can help estimate stellar ages</h3>
        <p>
            HST's F606W and F814W filters measure a star's brightness in two
            different wavelength ranges. Astronomers subtract the measured
            magnitudes to get a color index:
            <strong>F606W − F814W</strong>. They compare that color and the
            star's brightness with stellar-evolution models (called
            <em>isochrones</em>) to estimate an age. The estimate also depends
            on factors such as dust and the stars' chemical composition.
        </p>
        <p>
            The colors in this illustration are schematic, not HST measurements.
            No ages are calculated here: real filter measurements and a
            calibrated isochrone model are needed to make a defensible estimate.
            F606W is optical and F814W reaches into the near-infrared; neither
            filter alone gives an age.
        </p>
    </section>
    """,
    unsafe_allow_html=True,
)