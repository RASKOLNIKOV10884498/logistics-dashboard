"""Read-only analysis of the same sample used by GitHub Pages."""
import pandas as pd
import streamlit as st

from build import load


def render_portfolio():
    data = pd.DataFrame(load())
    data["month"] = data.sent.str[:7]
    data["delayed"] = data.status.eq("Delayed")
    st.title("Freight operations")
    st.caption("2023 sample · USD assumed · Grouped by shipment date")
    for field, label in [("carrier", "Carrier"), ("hub", "Origin"), ("city", "Destination"),
                         ("month", "Month"), ("status", "Status")]:
        values = st.sidebar.multiselect(label, sorted(data[field].unique()))
        if values:
            data = data[data[field].isin(values)]
    if data.empty:
        st.info("Clear a filter to see shipments.")
        return

    priced = data.dropna(subset=["cents"])
    spend = priced.cents.sum() / 100
    volume, cost, rate, delay = st.columns(4)
    volume.metric("Shipments", f"{len(data):,}")
    cost.metric("Recorded spend", f"${spend:,.2f}" if len(priced) else "—")
    rate.metric("Cost per mile", f"${spend / priced.miles.sum():.2f}" if len(priced) else "—")
    delay.metric("Delayed share", f"{data.delayed.mean():.2%}")
    st.caption(f"{len(data) - len(priced)} missing costs excluded from spend and cost per mile. "
               "Delayed is a recorded status. The sample has no promised delivery dates.")
    left, right = st.columns(2)
    left.subheader("Monthly shipments")
    left.bar_chart(data.groupby("month").size().rename("Shipments"), color="#2858dd")
    right.subheader("Delayed shipments by carrier")
    right.bar_chart(data.groupby("carrier").delayed.sum().rename("Delayed"), color="#db7721")
    st.subheader("Carrier comparison")
    summary = data.groupby("carrier").agg(Shipments=("id", "size"), Delayed=("delayed", "sum"),
                                         Priced=("cents", "count"))
    summary["Delayed share"] = (summary.Delayed / summary.Shipments).map("{:.2%}".format)
    st.dataframe(summary.sort_values("Delayed", ascending=False), width="stretch")
    st.subheader("Shipment register")
    data["flags"] = data["flags"].str.join(" | ")
    flagged = data["flags"].ne("")
    if st.checkbox(f"Only records to review ({flagged.sum()})"):
        data = data[flagged]
    register = data.drop(columns=["month", "delayed"]).copy()
    register["cost_usd"] = register.pop("cents") / 100
    st.dataframe(register, hide_index=True, width="stretch")
    st.download_button("Export register", register.to_csv(index=False), "shipments.csv", "text/csv")
