"""
Freight Operations & Logistics Command Center
================================================
A real-time decision-support dashboard for freight/logistics operations.

Stack used from your installed dependencies:
    - streamlit                  -> UI framework
    - pandas                     -> data wrangling
    - plotly (express)           -> bar charts
    - folium + streamlit-folium  -> interactive geo map
    - geopy                      -> geocoding fallback for custom cities
    - duckdb                     -> lightweight persistent storage (local file, no server needed)
    - openpyxl                   -> Excel export
    - python-dotenv              -> optional env config
    - sqlalchemy + psycopg2      -> OPTIONAL Postgres backend (off by default, see PERSISTENCE_BACKEND)
    - streamlit-authenticator    -> OPTIONAL login gate (off by default, see ENABLE_AUTH)

Drop this file in as app.py (or paste the sections you need into your existing app).
Run with:  streamlit run freight_command_center_app.py
"""

import os
import io
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import folium
from streamlit_folium import st_folium
from dotenv import load_dotenv

# geopy is optional at runtime - only needed if a user types a custom destination
try:
    from geopy.geocoders import Nominatim
    from geopy.distance import geodesic
    GEOPY_AVAILABLE = True
except Exception:
    GEOPY_AVAILABLE = False

import duckdb

load_dotenv()

# =============================================================================
# CONFIG FLAGS - flip these on when you're ready
# =============================================================================
ENABLE_AUTH = False                 # set True once you configure streamlit-authenticator credentials below
PERSISTENCE_BACKEND = "duckdb"      # "duckdb" (local file, zero-config) or "postgres" (needs .env credentials)
DUCKDB_PATH = "freight_ops.duckdb"

st.set_page_config(
    page_title="Freight Operations & Logistics Command Center",
    page_icon="🚛",
    layout="wide",
)

# =============================================================================
# OPTIONAL AUTH GATE (streamlit-authenticator)
# =============================================================================
if ENABLE_AUTH:
    import streamlit_authenticator as stauth

    # Replace with your own users. Generate hashes with:
    #   from streamlit_authenticator.utilities.hasher import Hasher
    #   Hasher(["your_password"]).generate()
    credentials = {
        "usernames": {
            "admin": {
                "name": "Ops Admin",
                "password": "$2b$12$replace_with_your_own_bcrypt_hash",
            }
        }
    }
    authenticator = stauth.Authenticate(
        credentials,
        cookie_name="freight_ops_auth",
        key=os.getenv("AUTH_COOKIE_KEY", "freight_ops_signing_key"),
        cookie_expiry_days=7,
    )
    authenticator.login()
    if st.session_state.get("authentication_status") is False:
        st.error("Username/password is incorrect")
        st.stop()
    elif st.session_state.get("authentication_status") is None:
        st.warning("Please enter your username and password")
        st.stop()
    else:
        st.sidebar.success(f"Logged in as {st.session_state.get('name')}")
        authenticator.logout(location="sidebar")

# =============================================================================
# STATUS COLOR MAP (matches spec exactly)
# =============================================================================
STATUS_COLORS = {
    "Delivered": "#2ECC71",   # green
    "In Transit": "#3498DB",  # blue
    "Pending": "#E74C3C",     # red
    "Delayed": "#E67E22",     # amber
}

CARRIERS = ["UPS", "DHL", "FedEx", "OnTrac"]

HUBS = {
    "Chicago Hub":  (41.8781, -87.6298),
    "Memphis Hub":  (35.1495, -90.0490),
    "LA Hub":       (34.0522, -118.2437),
    "Newark Hub":   (40.7357, -74.1724),
    "Atlanta Hub":  (33.7490, -84.3880),
}

DESTINATIONS = {
    "New York, USA":      (40.7128, -74.0060),
    "Dallas, USA":        (32.7767, -96.7970),
    "Miami, USA":         (25.7617, -80.1918),
    "Seattle, USA":       (47.6062, -122.3321),
    "Denver, USA":        (39.7392, -104.9903),
    "London, UK":         (51.5074, -0.1278),
    "Accra, Ghana":       (5.6037, -0.1870),
}

# =============================================================================
# PERSISTENCE LAYER
# =============================================================================
@st.cache_resource
def get_duckdb_connection():
    con = duckdb.connect(DUCKDB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS shipments (
            shipment_id VARCHAR,
            booking_date TIMESTAMP,
            origin VARCHAR,
            destination VARCHAR,
            dest_country VARCHAR,
            carrier VARCHAR,
            status VARCHAR,
            payload_weight_tons DOUBLE,
            cost DOUBLE,
            distance_miles DOUBLE,
            transit_days DOUBLE,
            origin_lat DOUBLE,
            origin_lon DOUBLE,
            dest_lat DOUBLE,
            dest_lon DOUBLE
        )
    """)
    return con


def get_postgres_engine():
    """Optional alternative backend. Requires DATABASE_URL in your .env, e.g.
    DATABASE_URL=postgresql+psycopg2://user:password@host:5432/dbname
    """
    from sqlalchemy import create_engine
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise RuntimeError("Set DATABASE_URL in your .env to use the postgres backend.")
    return create_engine(db_url)


def seed_sample_data(con, n=60, seed=42):
    """Populate the table with synthetic historical shipments on first run."""
    existing = con.execute("SELECT COUNT(*) FROM shipments").fetchone()[0]
    if existing > 0:
        return

    rng = np.random.default_rng(seed)
    hub_names = list(HUBS.keys())
    dest_names = list(DESTINATIONS.keys())
    statuses = list(STATUS_COLORS.keys())
    rows = []
    for i in range(n):
        origin = rng.choice(hub_names)
        dest = rng.choice(dest_names)
        o_lat, o_lon = HUBS[origin]
        d_lat, d_lon = DESTINATIONS[dest]
        distance = float(np.round(rng.uniform(300, 6500), 1))
        cost = float(np.round(distance * rng.uniform(0.8, 2.4) + rng.uniform(50, 400), 2))
        rows.append({
            "shipment_id": f"SHP-{1000+i}",
            "booking_date": datetime.now() - timedelta(days=int(rng.integers(0, 90))),
            "origin": origin,
            "destination": dest,
            "dest_country": dest.split(",")[-1].strip(),
            "carrier": rng.choice(CARRIERS),
            "status": rng.choice(statuses, p=[0.45, 0.25, 0.15, 0.15]),
            "payload_weight_tons": float(np.round(rng.uniform(1, 25), 2)),
            "cost": cost,
            "distance_miles": distance,
            "transit_days": float(np.round(rng.uniform(1, 12), 1)),
            "origin_lat": o_lat, "origin_lon": o_lon,
            "dest_lat": d_lat, "dest_lon": d_lon,
        })
    df = pd.DataFrame(rows)
    con.execute("INSERT INTO shipments SELECT * FROM df")


def load_shipments(con) -> pd.DataFrame:
    return con.execute("SELECT * FROM shipments ORDER BY booking_date DESC").df()


def insert_shipment(con, record: dict):
    df = pd.DataFrame([record])
    con.execute("INSERT INTO shipments SELECT * FROM df")


con = get_duckdb_connection()
seed_sample_data(con)

# =============================================================================
# SIDEBAR - GLOBAL FILTERS
# =============================================================================
st.sidebar.title("🚛 Command Center")
page = st.sidebar.radio(
    "Navigate",
    ["📊 Executive Dashboard", "🌍 Geographic View", "🛫 Book New Shipment", "🎯 Problem Statement & Strategy"],
)

st.sidebar.markdown("---")
st.sidebar.subheader("Global Filters")

full_df = load_shipments(con)

carrier_filter = st.sidebar.multiselect("Carrier", CARRIERS, default=CARRIERS)
status_filter = st.sidebar.multiselect("Shipment Status", list(STATUS_COLORS.keys()), default=list(STATUS_COLORS.keys()))

df = full_df[
    full_df["carrier"].isin(carrier_filter) & full_df["status"].isin(status_filter)
].copy()

st.sidebar.markdown("---")
if not df.empty:
    buf = io.BytesIO()
    df.to_excel(buf, index=False, engine="openpyxl", sheet_name="Shipments")
    st.sidebar.download_button(
        "⬇️ Export filtered data (.xlsx)",
        data=buf.getvalue(),
        file_name=f"freight_shipments_{datetime.now().date()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

# =============================================================================
# PAGE: PROBLEM STATEMENT & STRATEGY
# =============================================================================
if page == "🎯 Problem Statement & Strategy":
    st.title("🎯 Problem Statement & Strategy")

    st.markdown("### Operational Challenges Addressed")
    c1, c2 = st.columns(2)
    with c1:
        st.error("**Data Latency in Booking** — new shipments weren't visible to leadership until the next reporting cycle.")
        st.error("**Carrier SLA Inefficiencies** — no consistent way to benchmark transit-time performance by carrier.")
    with c2:
        st.error("**Hidden Delivery Bottlenecks** — pending/delayed shipments buried in spreadsheets, not surfaced proactively.")
        st.error("**Geographic Blind Spots** — no spatial view of where freight actually moves or where cost concentrates.")

    st.markdown("### Defined Strategic KPIs")
    k1, k2, k3 = st.columns(3)
    k1.info("**Total Freight Spend ($)**\n\nTracks overall logistics cost exposure across all carriers and lanes.")
    k2.info("**Average Transit Speed (Days)**\n\nMeasures fulfillment velocity against SLA targets.")
    k3.info("**Cost Per Mile ($/mi)**\n\nNormalizes spend to catch overpriced lanes or carrier gouging.")

    st.markdown("### Business Value Delivered")
    st.success(
        "- **Eliminated Reporting Latency** — simulate new routes and see budget/network impact instantly.\n"
        "- **Carrier Spend Optimization** — unit-cost metrics expose price gouging and support contract renegotiation.\n"
        "- **Enhanced SLA Compliance** — clear tracking of transit days and backlogs reduces delays."
    )

# =============================================================================
# PAGE: EXECUTIVE DASHBOARD
# =============================================================================
elif page == "📊 Executive Dashboard":
    st.title("📊 Executive Operational KPIs")

    if df.empty:
        st.warning("No shipments match the current filters.")
    else:
        total_spend = df["cost"].sum()
        volume = len(df)
        avg_transit = df["transit_days"].mean()
        avg_cost_mile = (df["cost"] / df["distance_miles"]).mean()
        total_weight = df["payload_weight_tons"].sum()
        fulfillment_rate = (df["status"] == "Delivered").mean() * 100

        m1, m2, m3, m4, m5, m6 = st.columns(6)
        m1.metric("Total Spend", f"${total_spend:,.0f}")
        m2.metric("Shipment Volume", f"{volume:,}")
        m3.metric("Avg Transit Speed", f"{avg_transit:.1f} days")
        m4.metric("Avg Cost / Mile", f"${avg_cost_mile:.2f}")
        m5.metric("Total Freight Weight", f"{total_weight:,.1f} tons")
        m6.metric("Fulfillment Rate", f"{fulfillment_rate:.1f}%")

        st.markdown("---")

        col1, col2 = st.columns(2)

        with col1:
            spend_by_carrier = df.groupby("carrier", as_index=False)["cost"].sum().sort_values("cost", ascending=False)
            fig = px.bar(
                spend_by_carrier, x="carrier", y="cost", color="carrier",
                title="Total Spend by Carrier", labels={"cost": "Total Spend ($)", "carrier": "Carrier"},
            )
            st.plotly_chart(fig, use_container_width=True)
            with st.expander("📖 How to Read & Business Insight"):
                st.write(
                    "Taller bars mean more of your budget is concentrated with that carrier. "
                    "Heavy concentration can signal vendor lock-in risk — worth weighing against "
                    "whether that carrier is also delivering on speed and reliability."
                )

        with col2:
            vol_by_status = df.groupby("status", as_index=False).size().rename(columns={"size": "count"})
            fig = px.bar(
                vol_by_status, x="status", y="count", color="status",
                color_discrete_map=STATUS_COLORS, title="Shipment Volume by Status",
                labels={"count": "Shipments", "status": "Status"},
            )
            st.plotly_chart(fig, use_container_width=True)
            with st.expander("📖 How to Read & Business Insight"):
                st.write(
                    "A tall Pending or Delayed bar relative to Delivered/In Transit points to "
                    "dispatch backlogs. Track this over time to catch bottlenecks before they hit SLAs."
                )

        col3, col4 = st.columns(2)

        with col3:
            transit_by_carrier = df.groupby("carrier", as_index=False)["transit_days"].mean().sort_values("transit_days")
            fig = px.bar(
                transit_by_carrier, x="carrier", y="transit_days", color="carrier",
                title="Average Transit Days per Carrier", labels={"transit_days": "Avg Transit (Days)"},
            )
            st.plotly_chart(fig, use_container_width=True)
            with st.expander("📖 How to Read & Business Insight"):
                st.write(
                    "Shorter bars = faster carriers. Compare against your contracted SLA target — "
                    "any carrier consistently above it is a candidate for a performance conversation."
                )

        with col4:
            load_by_hub = df.groupby("origin", as_index=False)["payload_weight_tons"].sum().sort_values(
                "payload_weight_tons", ascending=False
            )
            fig = px.bar(
                load_by_hub, x="origin", y="payload_weight_tons", color="origin",
                title="Outbound Freight Load per Warehouse Hub", labels={"payload_weight_tons": "Weight (Tons)"},
            )
            st.plotly_chart(fig, use_container_width=True)
            with st.expander("📖 How to Read & Business Insight"):
                st.write(
                    "Tall bars flag hubs pushing the most volume. If one hub dominates, it's a "
                    "single point of failure worth balancing across other origins."
                )

        st.markdown("---")
        st.subheader("Recent Shipments")
        st.dataframe(
            df[["shipment_id", "origin", "destination", "carrier", "status", "cost", "transit_days"]].head(20),
            use_container_width=True,
        )

# =============================================================================
# PAGE: GEOGRAPHIC VIEW
# =============================================================================
elif page == "🌍 Geographic View":
    st.title("🌍 Geographic Route Mapping & Regional Analytics")

    if df.empty:
        st.warning("No shipments match the current filters.")
    else:
        m = folium.Map(location=[25, -30], zoom_start=2, tiles="cartodbpositron")

        # Origin hubs
        for hub, (lat, lon) in HUBS.items():
            hub_volume = (df["origin"] == hub).sum()
            folium.Marker(
                [lat, lon],
                popup=f"<b>{hub}</b><br>Outbound shipments: {hub_volume}",
                icon=folium.Icon(color="darkblue", icon="warehouse", prefix="fa"),
            ).add_to(m)

        # Destinations - bubble size = volume, color = avg cost
        dest_agg = df.groupby("destination", as_index=False).agg(
            volume=("cost", "size"), avg_cost=("cost", "mean")
        )
        max_cost = dest_agg["avg_cost"].max() if not dest_agg.empty else 1
        for _, row in dest_agg.iterrows():
            lat, lon = DESTINATIONS.get(row["destination"], (None, None))
            if lat is None:
                continue
            intensity = row["avg_cost"] / max_cost if max_cost else 0
            color = f"#{int(231*intensity + 46*(1-intensity)):02x}4c4c"
            folium.CircleMarker(
                [lat, lon],
                radius=6 + row["volume"] * 1.5,
                popup=f"<b>{row['destination']}</b><br>Volume: {int(row['volume'])}<br>Avg cost: ${row['avg_cost']:.0f}",
                color=color, fill=True, fill_color=color, fill_opacity=0.7,
            ).add_to(m)

        st_folium(m, use_container_width=True, height=520)

        st.markdown("---")
        st.subheader("Regional Breakdown")
        regional = df.groupby(["dest_country", "destination"], as_index=False).agg(
            avg_cost=("cost", "mean"),
            avg_transit_days=("transit_days", "mean"),
            avg_weight_tons=("payload_weight_tons", "mean"),
            shipments=("cost", "size"),
        ).round(2)
        st.dataframe(regional, use_container_width=True)

# =============================================================================
# PAGE: BOOK NEW SHIPMENT
# =============================================================================
elif page == "🛫 Book New Shipment":
    st.title("🛫 Real-Time Dynamic Booking Engine")
    st.caption("Log a new shipment — dashboard KPIs, charts, and the map update immediately, no refresh needed.")

    with st.form("booking_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            origin = st.selectbox("Origin Hub", list(HUBS.keys()))
            carrier = st.selectbox("Carrier", CARRIERS)
        with c2:
            dest_choice = st.selectbox("Destination", list(DESTINATIONS.keys()) + ["Other (type below)"])
            custom_dest = st.text_input("Custom destination (city, country)", disabled=(dest_choice != "Other (type below)"))
        with c3:
            status = st.selectbox("Status", list(STATUS_COLORS.keys()))
            transit_days = st.number_input("Estimated Transit (Days)", min_value=0.5, max_value=30.0, value=3.0, step=0.5)

        c4, c5, c6 = st.columns(3)
        with c4:
            payload = st.number_input("Payload Weight (tons)", min_value=0.1, value=5.0, step=0.1)
        with c5:
            cost = st.number_input("Cost ($)", min_value=0.0, value=1000.0, step=50.0)
        with c6:
            distance_override = st.number_input("Distance (miles, 0 = auto-calc)", min_value=0.0, value=0.0, step=10.0)

        submitted = st.form_submit_button("📦 Log Shipment", use_container_width=True)

    if submitted:
        o_lat, o_lon = HUBS[origin]

        if dest_choice == "Other (type below)" and custom_dest:
            dest_name = custom_dest
            d_lat, d_lon = None, None
            if GEOPY_AVAILABLE:
                try:
                    geolocator = Nominatim(user_agent="freight_ops_command_center")
                    loc = geolocator.geocode(custom_dest, timeout=5)
                    if loc:
                        d_lat, d_lon = loc.latitude, loc.longitude
                except Exception:
                    st.warning("Geocoding failed (no network or lookup issue) — plotting skipped for this destination.")
            if d_lat is None:
                d_lat, d_lon = o_lat, o_lon  # fallback so the record still saves
            dest_country = custom_dest.split(",")[-1].strip() if "," in custom_dest else "Unknown"
        else:
            dest_name = dest_choice
            d_lat, d_lon = DESTINATIONS[dest_choice]
            dest_country = dest_choice.split(",")[-1].strip()

        if distance_override and distance_override > 0:
            distance = distance_override
        elif GEOPY_AVAILABLE and d_lat is not None:
            distance = geodesic((o_lat, o_lon), (d_lat, d_lon)).miles
        else:
            distance = 1000.0  # safe fallback

        record = {
            "shipment_id": f"SHP-{int(datetime.now().timestamp())}",
            "booking_date": datetime.now(),
            "origin": origin,
            "destination": dest_name,
            "dest_country": dest_country,
            "carrier": carrier,
            "status": status,
            "payload_weight_tons": payload,
            "cost": cost,
            "distance_miles": round(distance, 1),
            "transit_days": transit_days,
            "origin_lat": o_lat, "origin_lon": o_lon,
            "dest_lat": d_lat, "dest_lon": d_lon,
        }
        insert_shipment(con, record)
        st.success(f"✅ Shipment {record['shipment_id']} logged — dashboard is now up to date.")
        st.rerun()