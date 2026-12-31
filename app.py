"""Start with python -m streamlit run app.py from this directory."""
from io import BytesIO
from threading import RLock
import matplotlib.pyplot as plt
import streamlit as st
from charts import plot
from filters import read_raw, clean, select, WEEK, SEASONS, SOURCE

st.set_page_config(page_title="Seoul Bike Share", page_icon="🚲", layout="wide")
st.markdown("""<style>
.block-container {padding-top:3.7rem; padding-bottom:2rem}
[data-testid="stMetric"] {background:white; padding:10px 16px; border-radius:12px;
border-bottom:3px solid #98d8cb}
[data-testid="stMetricValue"] {font-size:clamp(1.2rem,2vw,2rem); font-weight:650}
[data-testid="stImage"] img {border-radius:12px}
[data-testid="stSidebarUserContent"] {padding-top:2.8rem}
</style>""", unsafe_allow_html=True)


@st.cache_data
def load(modified):
    return clean(read_raw())


@st.cache_resource
def chart_lock():
    return RLock()


@st.cache_data(max_entries=80, show_spinner=False)
def render(i, frame):
    with chart_lock():
        fig = plot(i, frame)
        out = BytesIO()
        fig.savefig(out, format="png", dpi=145, pad_inches=.12, bbox_inches="tight")
        plt.close(fig)
        return out.getvalue()


def reset():
    st.session_state.generation = st.session_state.get("generation", 0) + 1


# Fresh widget identities also reset the values displayed in the browser.
prefix = str(st.session_state.get("generation", 0)) + "_"
data = load(SOURCE.stat().st_mtime_ns)
start, end = data.Date.min().date(), data.Date.max().date()
low, high = float(data.Temp.min()), float(data.Temp.max())
with st.sidebar:
    st.subheader("Explore the data")
    dates = st.date_input("Date range", (start, end), start, end, key=prefix + "dates")
    season = st.selectbox("Season", ["All seasons"] + SEASONS, key=prefix + "season")
    status = st.selectbox("Service", ["All hours", "Open", "Closed"], key=prefix + "status")
    temps = st.slider("Temperature (°C)", low, high, (low, high), .1, key=prefix + "temps")
    days = st.multiselect("Days of the week", WEEK, placeholder="All days", key=prefix + "days")
    query = st.text_input("Search categories", placeholder="Try Rain, Evening or Holiday", key=prefix + "query")
    st.button("Reset filters", on_click=reset, type="primary", width="stretch")
    st.caption("UCI Machine Learning Repository  ·  CC BY 4.0")
st.title("Seoul Bike Share")
st.write("Explore how weather, season and time of day shape hourly bike rentals across Seoul.")
if len(dates) != 2:
    st.info("Choose a start and end date.")
    st.stop()
d = select(data, dates, season, temps, days, query, status)
if d.empty:
    st.info("No hours match these filters. Widen the selection or reset filters.")
    st.stop()

r = d.Rentals
for col, (label, value) in zip(st.columns(5), [
        ("Hourly records", f"{len(d):,}"), ("Total rentals", f"{r.sum():,}"),
        ("Mean per hour", f"{r.mean():,.1f}"), ("Lowest hour", f"{r.min():,}"),
        ("Highest hour", f"{r.max():,}")]):
    col.metric(label, value)

notes = [
    "Each point sums the selected hours of one day. Gaps indicate excluded dates.",
    "Gold marks the highest hourly mean. All times are local.",
    "The running total includes only rentals within the selection.",
    "Shares depend on both rental intensity and the number of hours selected.",
    "Each bar counts hours in a rental range. Closures contribute zero rentals.",
    "The middle line is the median. Dots beyond the whiskers flag unusual hours.",
    "Each dot represents one hour. Overlapping observations appear darker.",
    "Pearson r ranges from −1 to +1. Blank cells indicate undefined correlations.",
    "Rain takes precedence when both rain and snow are recorded.",
    "Six-hour periods start at midnight. Wider sections show higher density."
]
tabs = st.tabs(["Daily patterns", "Rental totals", "Distribution", "Weather links", "Hour profiles"])
for j, tab in enumerate(tabs):
    with tab:
        for i, col in enumerate(st.columns(2), start=2*j):
            with col:
                st.image(render(i, d), width="stretch")
                st.caption(notes[i])
with st.expander("Inspect hourly records and download CSV"):
    st.dataframe(d, hide_index=True)
    st.download_button("Download selection", d.to_csv(index=False), "selected_hours.csv", "text/csv")
st.caption(f"{d.Time.min():%d %b %Y} – {d.Time.max():%d %b %Y}   ·   "
           f"{d.Status.eq('Closed').sum():,} closed hours included   ·   "
           "[Seoul Bike Sharing Demand](https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand)")
