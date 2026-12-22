"""
Dota 2 hero stats dashboard (Streamlit + Supabase).

Run from the dota_dashboard folder:
    streamlit run dashboard.py

Needs .streamlit/secrets.toml with SUPABASE_URL and SUPABASE_KEY (the public
publishable/anon key, NOT the secret key the collector uses).
"""

import pandas as pd
import plotly.express as px
import streamlit as st
from supabase import create_client

st.set_page_config(page_title="Dota 2 Hero Stats", page_icon="📊", layout="wide")

RANK_NAMES = {
    1: "Herald", 2: "Guardian", 3: "Crusader", 4: "Archon",
    5: "Legend", 6: "Ancient", 7: "Divine", 8: "Immortal",
}
LOW_RANKS = [1, 2, 3]    # Herald to Crusader
HIGH_RANKS = [6, 7, 8]   # Ancient to Immortal
PAGE = 1000              # Supabase returns at most 1000 rows per request
CACHE_SECONDS = 300      # data is re-queried at most every 5 minutes


# ---------- data access ----------
@st.cache_resource
def get_client():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])


def fetch_all(build_query):
    """Page through a query 1000 rows at a time."""
    rows, start = [], 0
    while True:
        batch = build_query().range(start, start + PAGE - 1).execute().data
        rows.extend(batch)
        if len(batch) < PAGE:
            return rows
        start += PAGE


def ts_param(ts):
    return ts.replace("+00:00", "Z")


@st.cache_data(ttl=CACHE_SECONDS)
def latest_snapshot():
    res = (
        get_client().table("hero_rank_stats").select("snapshot_at")
        .order("snapshot_at", desc=True).limit(1).execute().data
    )
    return res[0]["snapshot_at"] if res else None


@st.cache_data(ttl=CACHE_SECONDS)
def load_rank_stats(snapshot_at):
    c = get_client()
    rows = fetch_all(lambda: (
        c.table("hero_rank_winrates")
        .select("hero_id,name,primary_attr,attack_type,rank_bracket,picks,wins")
        .eq("snapshot_at", ts_param(snapshot_at))
        .order("hero_id").order("rank_bracket")
    ))
    return pd.DataFrame(rows)


@st.cache_data(ttl=CACHE_SECONDS)
def load_pro_stats(snapshot_at):
    c = get_client()
    rows = fetch_all(lambda: (
        c.table("hero_pro_stats").select("hero_id,pro_pick,pro_win,pro_ban")
        .eq("snapshot_at", ts_param(snapshot_at)).order("hero_id")
    ))
    return pd.DataFrame(rows)


@st.cache_data(ttl=CACHE_SECONDS)
def load_hero_history(hero_id):
    c = get_client()
    rows = fetch_all(lambda: (
        c.table("hero_rank_stats").select("snapshot_at,rank_bracket,picks,wins")
        .eq("hero_id", int(hero_id)).order("snapshot_at").order("rank_bracket")
    ))
    return pd.DataFrame(rows)


# ---------- calculations ----------
def pool(df, ranks):
    """Add up picks and wins across the chosen rank brackets, per hero."""
    d = df[df["rank_bracket"].isin(ranks)]
    g = d.groupby(["hero_id", "name", "primary_attr", "attack_type"], as_index=False)[["picks", "wins"]].sum()
    g["win_rate"] = g["wins"] / g["picks"].where(g["picks"] > 0)
    g["win_rate_pct"] = g["win_rate"] * 100
    return g


def to_nz_time(ts):
    return pd.to_datetime(ts, utc=True).tz_convert("Pacific/Auckland").strftime("%d %b %Y, %I:%M %p")


# ---------- app ----------
def main():
    st.title("Dota 2 hero stats")
    st.caption("Data from the OpenDota API, collected into Supabase. Win rate = wins / picks.")

    try:
        snapshot = latest_snapshot()
    except Exception as e:
        st.error(
            "Couldn't read from Supabase. Check SUPABASE_URL and SUPABASE_KEY in "
            f".streamlit/secrets.toml, and that the schema SQL has been run.\n\n{e}"
        )
        st.stop()

    if snapshot is None:
        st.warning("No data yet. Run collect_hero_stats.py (data_pull.py) first.")
        st.stop()

    raw = load_rank_stats(snapshot)
    if raw.empty:
        st.warning("The latest snapshot has no rows.")
        st.stop()

    # sidebar filters
    st.sidebar.header("Filters")
    chosen = st.sidebar.multiselect(
        "Rank brackets", list(RANK_NAMES.values()), default=list(RANK_NAMES.values())
    )
    ranks = [k for k, v in RANK_NAMES.items() if v in chosen] or list(RANK_NAMES)
    pooled_all = pool(raw, ranks)
    max_picks = int(pooled_all["picks"].max())
    min_picks = st.sidebar.slider("Minimum picks", 0, max_picks, min(100, max_picks))
    st.sidebar.caption("Hides heroes with too few games to trust their win rate.")
    if st.sidebar.button("Refresh data"):
        st.cache_data.clear()
        st.rerun()

    df = pooled_all[pooled_all["picks"] >= min_picks].copy()
    if df.empty:
        st.info("No heroes meet the minimum picks filter. Lower it in the sidebar.")
        st.stop()

    # KPI cards
    best = df.loc[df["win_rate"].idxmax()]
    popular = df.loc[df["picks"].idxmax()]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Last updated (NZ time)", to_nz_time(snapshot))
    k2.metric("Heroes shown", len(df))
    k3.metric("Highest win rate", f"{best['name']}", f"{best['win_rate_pct']:.1f}%", delta_color="off")
    k4.metric("Most picked", f"{popular['name']}", f"{int(popular['picks']):,} picks", delta_color="off")

    tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Skill curve", "Pro vs pubs", "Hero trend"])

    # --- Overview ---
    with tab1:
        fig = px.scatter(
            df, x="picks", y="win_rate_pct", color="primary_attr", hover_name="name",
            hover_data={"picks": ":,", "win_rate_pct": ":.1f", "primary_attr": False},
            labels={"picks": "Picks", "win_rate_pct": "Win rate (%)", "primary_attr": "Attribute"},
            title="Win rate vs pick rate",
        )
        fig.add_hline(y=50, line_dash="dot", line_color="grey")
        st.plotly_chart(fig, width="stretch")

        show = df[["name", "picks", "win_rate_pct"]].rename(
            columns={"name": "Hero", "picks": "Picks", "win_rate_pct": "Win rate (%)"}
        )
        left, right = st.columns(2)
        left.subheader("Highest win rate")
        left.dataframe(show.nlargest(10, "Win rate (%)").round(1), hide_index=True, width="stretch")
        right.subheader("Lowest win rate")
        right.dataframe(show.nsmallest(10, "Win rate (%)").round(1), hide_index=True, width="stretch")

    # --- Skill curve ---
    with tab2:
        st.write(
            "Heroes who win much more at high ranks than low ranks take more skill to play well. "
            "Compares Herald to Crusader with Ancient to Immortal."
        )
        low = pool(raw, LOW_RANKS)[["hero_id", "name", "picks", "win_rate_pct"]].rename(
            columns={"picks": "low_picks", "win_rate_pct": "low_wr"})
        high = pool(raw, HIGH_RANKS)[["hero_id", "picks", "win_rate_pct"]].rename(
            columns={"picks": "high_picks", "win_rate_pct": "high_wr"})
        sk = low.merge(high, on="hero_id")
        sk = sk[(sk["low_picks"] >= min_picks) & (sk["high_picks"] >= min_picks)].copy()
        sk["difference"] = sk["high_wr"] - sk["low_wr"]
        if sk.empty:
            st.info("No heroes meet the minimum picks filter in both groups.")
        else:
            sk = sk.sort_values("difference")
            fig = px.bar(
                sk, x="difference", y="name", orientation="h",
                labels={"difference": "High-rank win rate minus low-rank win rate (points)", "name": ""},
                hover_data={"low_wr": ":.1f", "high_wr": ":.1f"},
                height=max(400, 14 * len(sk)),
            )
            st.plotly_chart(fig, width="stretch")

    # --- Pro vs pubs ---
    with tab3:
        pro = load_pro_stats(snapshot)
        if pro.empty:
            st.info("No pro match data in this snapshot.")
        else:
            pp = df.merge(pro, on="hero_id")
            pp["pub_share"] = pp["picks"] / pp["picks"].sum() * 100
            pp["pro_share"] = pp["pro_pick"] / max(pp["pro_pick"].sum(), 1) * 100
            pp["pro_ban_share"] = pp["pro_ban"] / max(pp["pro_ban"].sum(), 1) * 100
            st.write("Share of all picks in public games (selected ranks) compared with share of picks in pro games.")
            fig = px.scatter(
                pp, x="pub_share", y="pro_share", hover_name="name", color="primary_attr",
                labels={"pub_share": "Share of public picks (%)", "pro_share": "Share of pro picks (%)",
                        "primary_attr": "Attribute"},
            )
            st.plotly_chart(fig, width="stretch")
            st.subheader("Most banned by pros")
            ban = pp.nlargest(10, "pro_ban")[["name", "pro_ban", "pro_pick", "pro_win"]].rename(
                columns={"name": "Hero", "pro_ban": "Bans", "pro_pick": "Pro picks", "pro_win": "Pro wins"})
            st.dataframe(ban, hide_index=True, width="stretch")

    # --- Hero trend ---
    with tab4:
        heroes = raw[["hero_id", "name"]].drop_duplicates().sort_values("name")
        pick = st.selectbox("Hero", heroes["name"])
        hero_id = int(heroes.loc[heroes["name"] == pick, "hero_id"].iloc[0])
        hist = load_hero_history(hero_id)
        hist = hist[hist["rank_bracket"].isin(ranks)]
        trend = hist.groupby("snapshot_at", as_index=False)[["picks", "wins"]].sum()
        trend["win_rate_pct"] = trend["wins"] / trend["picks"].where(trend["picks"] > 0) * 100
        trend["when"] = pd.to_datetime(trend["snapshot_at"], utc=True).dt.tz_convert("Pacific/Auckland")
        if len(trend) < 2:
            st.info(
                "Only one snapshot so far. The trend appears once the collector has run "
                "on a few different days."
            )
        else:
            fig = px.line(trend, x="when", y="win_rate_pct", markers=True,
                          labels={"when": "Snapshot", "win_rate_pct": "Win rate (%)"},
                          title=f"{pick}: win rate over time")
            fig.add_hline(y=50, line_dash="dot", line_color="grey")
            st.plotly_chart(fig, width="stretch")


if __name__ == "__main__":
    main()