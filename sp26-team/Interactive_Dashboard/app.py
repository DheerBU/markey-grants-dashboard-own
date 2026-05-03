import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import sqlite3
import warnings
import requests
import datetime
import os

warnings.filterwarnings("ignore")

# ==============================================================================
# CONFIG + THEME
# ==============================================================================

st.set_page_config(layout="wide", page_title="MA Grant Fairness Audit", page_icon=None)

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_USASPENDING = os.path.join(APP_DIR, "usaspending_lite.db")
DB_CENSUS = os.path.join(APP_DIR, "census_data_ma.db")

URL_MASSGIS_TOWNS = (
    "https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/"
    "Towns_survey_polym/FeatureServer/0/query"
)

st.markdown(
    """
    <style>
      html, body, [class*="css"] {
        font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial;
        letter-spacing: 0.1px;
      }

      .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.2rem;
      }

      h1 {
        font-size: 2.0rem;
        font-weight: 750;
      }

      h2 {
        font-size: 1.35rem;
        font-weight: 700;
        margin-top: 0.4rem;
      }

      h3 {
        font-size: 1.1rem;
        font-weight: 650;
      }

      [data-testid="stMetric"] {
        border: 1px solid rgba(49, 51, 63, 0.10);
        border-radius: 14px;
        padding: 10px 12px;
        background: rgba(255,255,255,0.60);
      }

      [data-testid="stMetricValue"] {
        font-size: 1.15rem !important;
        line-height: 1.2 !important;
      }

      [data-testid="stMetricLabel"] {
        font-size: 0.9rem !important;
      }

      button[data-baseweb="tab"] {
        font-weight: 650;
      }

      .stDataFrame td {
        font-variant-numeric: tabular-nums;
      }

      /* Mobile responsiveness */
      @media (max-width: 768px) {
        .block-container {
          padding-left: 0.75rem;
          padding-right: 0.75rem;
          padding-top: 1rem;
        }

        h1 {
          font-size: 1.45rem !important;
        }

        h2 {
          font-size: 1.15rem !important;
        }

        h3 {
          font-size: 1rem !important;
        }

        [data-testid="stMetric"] {
          padding: 8px 10px;
          margin-bottom: 0.5rem;
        }

        [data-testid="stMetricValue"] {
          font-size: 1rem !important;
        }

        [data-testid="stMetricLabel"] {
          font-size: 0.78rem !important;
        }

        button[data-baseweb="tab"] {
          font-size: 0.78rem !important;
          padding-left: 0.45rem !important;
          padding-right: 0.45rem !important;
        }

        [data-testid="stDataFrame"] {
          overflow-x: auto;
        }

        .stSlider {
          padding-left: 0.25rem;
          padding-right: 0.25rem;
        }
        [data-testid="stHeader"] {
          display: none !important;
        }
        [data-testid="stToolbar"] {
          display: none !important;
        }
        [data-testid="stDecoration"] {
          display: none !important;
          }
        
        #MainMenu {
        # visibility: hidden !important;
        }
        footer {
          visibility: hidden !important;
          }
         header {visibility: hidden !important;
         }
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# LOOKUP MAPS
# ==============================================================================

CITY_NAME_MANUAL_MAP = {
    "ALLSTON": "BOSTON",
    "BRIGHTON": "BOSTON",
    "DORCHESTER": "BOSTON",
    "JAMAICA PLAIN": "BOSTON",
    "ROXBURY CROSSING": "BOSTON",
    "DORCHESTER CENTER": "BOSTON",
    "WEST ROXBURY": "BOSTON",
    "ROXBURY": "BOSTON",
    "MATTAPAN": "BOSTON",
    "ROSLINDALE": "BOSTON",
    "SOUTH BOSTON": "BOSTON",
    "EAST BOSTON": "BOSTON",
    "CHARLESTOWN": "BOSTON",
    "NEWTON HIGHLANDS": "NEWTON",
    "NEWTONVILLE": "NEWTON",
    "NEWTON CENTER": "NEWTON",
    "NEWTON LOWER FALLS": "NEWTON",
    "AUBURNDALE": "NEWTON",
    "WABAN": "NEWTON",
    "CHESTNUT HILL": "NEWTON",
    "NEWTON UPPER FALLS": "NEWTON",
    "EAST TAUNTON": "TAUNTON",
    "NEEDHAM HEIGHTS": "NEEDHAM",
    "SOUTH LANCASTER": "LANCASTER",
    "SHELBURNE FALLS": "BUCKLAND",
    "TURNERS FALLS": "MONTAGUE",
    "SOUTH DEERFIELD": "DEERFIELD",
    "MIDDLEBORO": "MIDDLEBOROUGH",
    "POCASSET": "BOURNE",
    "BUZZARDS BAY": "BOURNE",
    "HYANNIS": "BARNSTABLE",
    "CENTERVILLE": "BARNSTABLE",
    "WEST BARNSTABLE": "BARNSTABLE",
    "EAST FALMOUTH": "FALMOUTH",
    "WOODS HOLE": "FALMOUTH",
    "NORTH FALMOUTH": "FALMOUTH",
    "WELLESLEY HILLS": "WELLESLEY",
    "GILBERTVILLE": "HARDWICK",
    "HARWICH PORT": "HARWICH",
    "WEST DENNIS": "YARMOUTH",
    "SOUTH YARMOUTH": "YARMOUTH",
    "YARMOUTH PORT": "YARMOUTH",
    "HANSCOM AFB": "BEDFORD",
    "INDIAN ORCHARD": "SPRINGFIELD",
    "FOXBORO": "FOXBOROUGH",
    "NORTH ATTLEBORO": "NORTH ATTLEBOROUGH",
    "MANCHESTER": "MANCHESTER-BY-THE-SEA",
    "EAST WEYMOUTH": "WEYMOUTH",
    "WHITINSVILLE": "NORTHBRIDGE",
    "NORTH BILLERICA": "BILLERICA",
    "VINEYARD HAVEN": "TISBURY",
    "DEVENS": "AYER",
    "NORTH ANDOVER": "ANDOVER",
    "EASTHAM": "NORTH EASTHAM",
    "WEST TISBURY": "TISBURY",
    "WAREHAM": "WEST WAREHAM",
    "WEST HARWICH": "HARWICH",
    "EAST BRIDGEWATER": "BRIDGEWATER",
    "SOUTH LEE": "LEE",
    "WEST BRIDGEWATER": "BRIDGEWATER",
    "WEST NEWTON": "NEWTON",
    "EAST LONGMEADOW": "LONGMEADOW",
    "NORTH READING": "READING",
    "SOUTH CHATHAM": "CHATHAM",
    "NORTH OXFORD": "OXFORD",
    "EAST WAREHAM": "WEST WAREHAM",
    "NORTH DARTMOUTH": "DARTMOUTH",
    "SOUTH DARTMOUTH": "DARTMOUTH",
    "HYDE PARK": "BOSTON",
    "READVILLE": "BOSTON",
    "FLORENCE": "NORTHAMPTON",
    "NORTH EASTON": "EASTON",
    "SOUTH EASTON": "EASTON",
    "NORTH GRAFTON": "GRAFTON",
    "SOUTH GRAFTON": "GRAFTON",
    "TYNGSBORO": "TYNGSBOROUGH",
    "SOUTH HAMILTON": "HAMILTON",
    "OSTERVILLE": "BARNSTABLE",
    "COTUIT": "MASHPEE",
    "SAGAMORE BEACH": "BOURNE",
    "ONSET": "WAREHAM",
    "THREE RIVERS": "PALMER",
    "BONDSVILLE": "PALMER",
    "FEEDING HILLS": "AGAWAM",
    "MILL RIVER": "WESTFIELD",
    "BYFIELD": "NEWBURY",
    "NORTH CHELMSFORD": "CHELMSFORD",
    "NORTH TRURO": "TRURO",
    "SIASCONSET": "NANTUCKET",
    "CUTTYHUNK": "GOSNOLD",
    "HAYDENVILLE": "WILLIAMSBURG",
    "HATHORNE": "DANVERS",
    "ASHLEY FALLS": "SHEFFIELD",
}

CITY_TO_COUNTY_STRICT = {
    "WATERTOWN": "MIDDLESEX",
    "BRAINTREE": "NORFOLK",
    "EASTHAMPTON": "HAMPSHIRE",
    "BRIDGEWATER": "PLYMOUTH",
    "SOUTHBRIDGE": "WORCESTER",
    "FRANKLIN": "NORFOLK",
    "AMHERST": "HAMPSHIRE",
    "NORTHAMPTON": "HAMPSHIRE",
    "AGAWAM": "HAMPDEN",
    "METHUEN": "ESSEX",
    "WEYMOUTH": "NORFOLK",
    "PEABODY": "ESSEX",
    "ATTLEBORO": "BRISTOL",
    "WESTFIELD": "HAMPDEN",
    "WOBURN": "MIDDLESEX",
    "HOLYOKE": "HAMPDEN",
    "CHELSEA": "SUFFOLK",
    "REVERE": "SUFFOLK",
    "WINTHROP": "SUFFOLK",
    "MELROSE": "MIDDLESEX",
    "WOODS HOLE": "BARNSTABLE",
    "CHESTNUT HILL": "MIDDLESEX",
    "NORTH DARTMOUTH": "BRISTOL",
    "NEWTON CENTER": "MIDDLESEX",
    "ROXBURY CROSSING": "SUFFOLK",
    "WELLESLEY HILLS": "NORFOLK",
    "AUBURNDALE": "MIDDLESEX",
    "NEEDHAM HEIGHTS": "NORFOLK",
    "BUZZARDS BAY": "BARNSTABLE",
    "NEWTON HIGHLANDS": "MIDDLESEX",
    "MIDDLEBORO": "PLYMOUTH",
    "SOUTH DEERFIELD": "FRANKLIN",
    "NEWTONVILLE": "MIDDLESEX",
    "EAST FALMOUTH": "BARNSTABLE",
    "TURNERS FALLS": "FRANKLIN",
    "VINEYARD HAVEN": "DUKES",
    "DORCHESTER CENTER": "SUFFOLK",
    "SOUTH YARMOUTH": "BARNSTABLE",
    "EAST WEYMOUTH": "NORFOLK",
    "POCASSET": "BARNSTABLE",
    "HANSCOM AFB": "MIDDLESEX",
    "DEVENS": "WORCESTER",
    "HYANNIS": "BARNSTABLE",
    "DORCHESTER": "SUFFOLK",
    "ROXBURY": "SUFFOLK",
    "MATTAPAN": "SUFFOLK",
    "JAMAICA PLAIN": "SUFFOLK",
    "CHARLESTOWN": "SUFFOLK",
    "BRIGHTON": "SUFFOLK",
    "ALLSTON": "SUFFOLK",
    "SOUTH BOSTON": "SUFFOLK",
    "EAST BOSTON": "SUFFOLK",
    "WEST ROXBURY": "SUFFOLK",
    "ROSLINDALE": "SUFFOLK",
    "HYDE PARK": "SUFFOLK",
    "CAMBRIDGE": "MIDDLESEX",
    "SOMERVILLE": "MIDDLESEX",
    "BROOKLINE": "NORFOLK",
    "QUINCY": "NORFOLK",
    "LYNN": "ESSEX",
    "LOWELL": "MIDDLESEX",
    "LAWRENCE": "ESSEX",
    "FALL RIVER": "BRISTOL",
    "NEW BEDFORD": "BRISTOL",
    "BROCKTON": "PLYMOUTH",
    "SPRINGFIELD": "HAMPDEN",
    "BOSTON": "SUFFOLK",
    "WORCESTER": "WORCESTER",
    "BARNSTABLE": "BARNSTABLE",
    "PITTSFIELD": "BERKSHIRE",
    "SALEM": "ESSEX",
    "HAVERHILL": "ESSEX",
    "TAUNTON": "BRISTOL",
    "PLYMOUTH": "PLYMOUTH",
    "FALMOUTH": "BARNSTABLE",
    "MEDFORD": "MIDDLESEX",
    "MALDEN": "MIDDLESEX",
    "WALTHAM": "MIDDLESEX",
    "FRAMINGHAM": "MIDDLESEX",
    "CHICOPEE": "HAMPDEN",
    "LEOMINSTER": "WORCESTER",
    "FITCHBURG": "WORCESTER",
    "BEVERLY": "ESSEX",
    "MARLBOROUGH": "MIDDLESEX",
    "EVERETT": "MIDDLESEX",
    "ARLINGTON": "MIDDLESEX",
    "BILLERICA": "MIDDLESEX",
    "ANDOVER": "ESSEX",
    "NORTH ANDOVER": "ESSEX",
    "GLOUCESTER": "ESSEX",
    "DANVERS": "ESSEX",
    "SAUGUS": "ESSEX",
    "TEWKSBURY": "MIDDLESEX",
    "DARTMOUTH": "BRISTOL",
    "YARMOUTH": "BARNSTABLE",
    "NANTUCKET": "NANTUCKET",
    "EDGARTOWN": "DUKES",
    "OAK BLUFFS": "DUKES",
    "TISBURY": "DUKES",
    "GREENFIELD": "FRANKLIN",
}

MA_COUNTIES_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature", "properties": {"name": "SUFFOLK"}, "geometry": {"type": "Polygon", "coordinates": [[[-71.191, 42.34], [-71.02, 42.45], [-70.92, 42.38], [-71.05, 42.22], [-71.191, 42.34]]]}},
        {"type": "Feature", "properties": {"name": "MIDDLESEX"}, "geometry": {"type": "Polygon", "coordinates": [[[-71.8, 42.7], [-71.3, 42.75], [-71.05, 42.45], [-71.35, 42.2], [-71.8, 42.7]]]}},
        {"type": "Feature", "properties": {"name": "WORCESTER"}, "geometry": {"type": "Polygon", "coordinates": [[[-72.2, 42.7], [-71.8, 42.7], [-71.5, 42.1], [-72.1, 42.05], [-72.2, 42.7]]]}},
        {"type": "Feature", "properties": {"name": "ESSEX"}, "geometry": {"type": "Polygon", "coordinates": [[[-71.2, 42.8], [-70.8, 42.88], [-70.6, 42.6], [-71.0, 42.45], [-71.2, 42.8]]]}},
        {"type": "Feature", "properties": {"name": "NORFOLK"}, "geometry": {"type": "Polygon", "coordinates": [[[-71.4, 42.3], [-71.0, 42.3], [-70.9, 42.15], [-71.4, 42.05], [-71.4, 42.3]]]}},
        {"type": "Feature", "properties": {"name": "BRISTOL"}, "geometry": {"type": "Polygon", "coordinates": [[[-71.4, 42.05], [-71.0, 42.05], [-70.9, 41.5], [-71.15, 41.45], [-71.4, 42.05]]]}},
        {"type": "Feature", "properties": {"name": "PLYMOUTH"}, "geometry": {"type": "Polygon", "coordinates": [[[-71.0, 42.2], [-70.6, 42.25], [-70.5, 41.75], [-70.9, 41.7], [-71.0, 42.2]]]}},
        {"type": "Feature", "properties": {"name": "BARNSTABLE"}, "geometry": {"type": "Polygon", "coordinates": [[[-70.7, 41.8], [-70.0, 42.1], [-69.9, 41.6], [-70.6, 41.5], [-70.7, 41.8]]]}},
        {"type": "Feature", "properties": {"name": "HAMPDEN"}, "geometry": {"type": "Polygon", "coordinates": [[[-73.0, 42.25], [-72.2, 42.25], [-72.2, 42.02], [-73.0, 42.02], [-73.0, 42.25]]]}},
        {"type": "Feature", "properties": {"name": "HAMPSHIRE"}, "geometry": {"type": "Polygon", "coordinates": [[[-73.0, 42.45], [-72.2, 42.45], [-72.2, 42.25], [-73.0, 42.25], [-73.0, 42.45]]]}},
        {"type": "Feature", "properties": {"name": "BERKSHIRE"}, "geometry": {"type": "Polygon", "coordinates": [[[-73.5, 42.75], [-73.0, 42.75], [-73.0, 42.02], [-73.5, 42.02], [-73.5, 42.75]]]}},
        {"type": "Feature", "properties": {"name": "FRANKLIN"}, "geometry": {"type": "Polygon", "coordinates": [[[-73.0, 42.75], [-72.2, 42.75], [-72.2, 42.45], [-73.0, 42.45], [-73.0, 42.75]]]}},
        {"type": "Feature", "properties": {"name": "DUKES"}, "geometry": {"type": "Polygon", "coordinates": [[[-70.8, 41.5], [-70.4, 41.5], [-70.4, 41.3], [-70.8, 41.3], [-70.8, 41.5]]]}},
        {"type": "Feature", "properties": {"name": "NANTUCKET"}, "geometry": {"type": "Polygon", "coordinates": [[[-70.3, 41.4], [-69.9, 41.4], [-69.9, 41.2], [-70.3, 41.2], [-70.3, 41.4]]]}}
    ],
}

# ==============================================================================
# HELPERS
# ==============================================================================

def _money(x: float) -> str:
    try:
        x = float(x)
    except Exception:
        return "$0"
    if abs(x) >= 1e9:
        return f"${x/1e9:.2f}B"
    if abs(x) >= 1e6:
        return f"${x/1e6:.1f}M"
    return f"${x:,.0f}"


def _pct(x: float) -> str:
    try:
        return f"{float(x) * 100:.1f}%"
    except Exception:
        return "0.0%"


def _safe_num(s, default=0.0):
    try:
        return float(s)
    except Exception:
        return float(default)


def _safe_div(a, b):
    a = _safe_num(a, 0.0)
    b = _safe_num(b, 0.0)
    return (a / b) if b not in (0, 0.0) else 0.0


def _centroid(geometry):
    try:
        if geometry["type"] == "Polygon":
            coords = geometry["coordinates"][0]
        elif geometry["type"] == "MultiPolygon":
            coords = geometry["coordinates"][0][0]
        else:
            return [-71.0, 42.0]
        return [sum(x[0] for x in coords) / len(coords), sum(x[1] for x in coords) / len(coords)]
    except Exception:
        return [-71.0, 42.0]


def _altair_available():
    try:
        import altair as _  # noqa: F401
        return True
    except Exception:
        return False


def _right_align_styler(df: pd.DataFrame):
    styler = df.style
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    if numeric_cols:
        styler = styler.set_properties(subset=numeric_cols, **{"text-align": "right"})
    styler = styler.set_properties(**{"font-variant-numeric": "tabular-nums"})
    styler = styler.set_table_styles([{"selector": "th", "props": [("text-align", "left")]}])
    return styler

# ==============================================================================
# DATA SOURCES
# ==============================================================================

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_massgis_towns():
    params = {
        "where": "1=1",
        "outFields": "TOWN,TOWN_ID",
        "outSR": "4326",
        "f": "geojson",
        "geometryPrecision": "5",
    }
    try:
        r = requests.get(URL_MASSGIS_TOWNS, params=params, timeout=20)
        if r.status_code == 200:
            return r.json()
        return {"type": "FeatureCollection", "features": []}
    except Exception:
        return {"type": "FeatureCollection", "features": []}


@st.cache_data(show_spinner=False)
def load_award_scope_mapping():
    try:
        repo_root = os.path.abspath(os.path.join(APP_DIR, "..", ".."))
        candidates = [
            os.path.join(repo_root, "sp26-team", "data", "grants_geocoded_checkpoint.csv"),
            os.path.join(repo_root, "fa25-team-b", "data", "grants_geocoded_checkpoint.csv"),
            os.path.join(repo_root, "fa25-team-a", "data", "grants_geocoded_checkpoint.csv"),
        ]

        geocoded_path = next((p for p in candidates if os.path.exists(p)), None)
        if not geocoded_path:
            return {}

        df_scope = pd.read_csv(
            geocoded_path,
            usecols=["award_id_fain", "primary_place_of_performance_scope"],
        )
        return dict(
            zip(
                df_scope["award_id_fain"].astype(str).str.strip(),
                df_scope["primary_place_of_performance_scope"].astype(str).str.strip(),
            )
        )
    except Exception:
        return {}

# ==============================================================================
# DATA PIPELINE
# ==============================================================================

@st.cache_data(show_spinner=False)
def load_and_process_data(start_date, end_date):
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")

    conn = sqlite3.connect(DB_USASPENDING)
    try:
        query_trans = (
            "SELECT * FROM temp_aggregated_transactions "
            f"WHERE \"Action Date\" BETWEEN '{start_str}' AND '{end_str}'"
        )
        df_trans = pd.read_sql_query(query_trans, conn)
        df_lean = pd.read_sql_query("SELECT * FROM project_lean_data", conn)
    except Exception as e:
        st.error(f"Database error: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

    if df_trans.empty:
        return pd.DataFrame()

    df_trans["Transaction Amount"] = pd.to_numeric(df_trans["Transaction Amount"], errors="coerce").fillna(0)
    df_trans = df_trans.sort_values("Action Date")

    pos = (
        df_trans[df_trans["Transaction Amount"] > 0]
        .groupby("Award ID")["Transaction Amount"]
        .sum()
        .reset_index(name="Total_Positive_Amount")
    )

    neg = (
        df_trans[df_trans["Transaction Amount"] < 0]
        .groupby("Award ID")["Transaction Amount"]
        .sum()
        .reset_index(name="Total_Negative_Amount")
    )

    last = df_trans.groupby("Award ID").last().reset_index()
    last = last.rename(
        columns={
            "Action Date": "Last_Action_Date",
            "Action Type": "Last_Action_Type",
            "Transaction Amount": "Last_Transaction_Amount",
        }
    )

    df_agg = last.merge(pos, on="Award ID", how="left").merge(neg, on="Award ID", how="left")
    df_agg["Total_Positive_Amount"] = df_agg["Total_Positive_Amount"].fillna(0)
    df_agg["Total_Negative_Amount"] = df_agg["Total_Negative_Amount"].fillna(0)

    combined = df_agg.merge(df_lean, left_on="Award ID", right_on="award_id_fain", how="inner")

    combined["total_obligated_amount"] = pd.to_numeric(
        combined["total_obligated_amount"], errors="coerce"
    ).fillna(0)
    combined["total_outlayed_amount"] = pd.to_numeric(
        combined["total_outlayed_amount"], errors="coerce"
    ).fillna(0)

    cond_rescinded = combined["Total_Negative_Amount"] < 0
    cond_cancelled_1 = (combined["total_outlayed_amount"] == 0) & (
        combined["total_obligated_amount"] == 0
    )
    cond_cancelled_2 = (
        (combined["total_outlayed_amount"] > 0)
        & (combined["Last_Transaction_Amount"] == 0)
        & (combined["Last_Action_Type"].isin(["C", "D", "E"]))
    )
    cond_cancelled = (cond_cancelled_1 | cond_cancelled_2) & (~cond_rescinded)

    combined["Category"] = np.select(
        [cond_rescinded, cond_cancelled],
        ["Rescinded", "Cancelled"],
        default="Healthy",
    )

    def calc_impact(row):
        if row["Category"] == "Rescinded":
            return abs(row["Total_Negative_Amount"])
        if row["Category"] == "Cancelled":
            return max(0, row["total_obligated_amount"] - row["total_outlayed_amount"])
        return 0

    combined["impact_amount"] = combined.apply(calc_impact, axis=1)
    combined["city_clean_raw"] = combined["recipient_city_name"].astype(str).str.upper().str.strip()
    combined["city_clean"] = combined["city_clean_raw"].replace(CITY_NAME_MANUAL_MAP)

    scope_dict = load_award_scope_mapping()
    if scope_dict:
        combined["award_id_clean"] = combined["Award ID"].astype(str).str.strip()
        combined["is_state_wide"] = combined["award_id_clean"].apply(
            lambda x: scope_dict.get(x, "").upper() == "STATE-WIDE"
        )
        combined_for_map = combined[~combined["is_state_wide"]].copy()
    else:
        combined_for_map = combined.copy()

    impacted_awards = (
        combined_for_map[combined_for_map["impact_amount"] > 0]
        .groupby("city_clean")["Award ID"]
        .nunique()
        .reset_index(name="impacted_grants")
    )

    impact_rows = combined_for_map[combined_for_map["impact_amount"] > 0].copy()
    impact_rows["detail_str"] = (
        "• ["
        + impact_rows["Category"]
        + "] "
        + impact_rows["Award ID"].astype(str)
        + ": $"
        + impact_rows["impact_amount"].apply(lambda x: f"{x:,.0f}")
    )

    impact_rows = impact_rows.sort_values(["city_clean", "impact_amount"], ascending=[True, False])

    def aggregate_details(series):
        items = series.tolist()
        if len(items) > 8:
            return "<br>".join(items[:8]) + f"<br>... and {len(items) - 8} more"
        return "<br>".join(items)

    details_agg = (
        impact_rows.groupby("city_clean")["detail_str"]
        .apply(aggregate_details)
        .reset_index(name="grant_details")
    )

    city_agg = (
        combined_for_map.groupby("city_clean")
        .agg(
            financial_impact=("impact_amount", "sum"),
            total_obligated=("total_obligated_amount", "sum"),
            total_grants=("Award ID", "count"),
        )
        .reset_index()
    )

    city_agg = city_agg.merge(impacted_awards, on="city_clean", how="left")
    city_agg["impacted_grants"] = city_agg["impacted_grants"].fillna(0).astype(int)

    city_agg = city_agg.merge(details_agg, on="city_clean", how="left")
    city_agg["grant_details"] = city_agg["grant_details"].fillna("No impacted grants in this period")

    cancelled_only = (
        combined_for_map[combined_for_map["Category"] == "Cancelled"]
        .groupby("city_clean")["total_obligated_amount"]
        .sum()
        .reset_index(name="cancelled_funding")
    )

    city_agg = city_agg.merge(cancelled_only, on="city_clean", how="left")
    city_agg["cancelled_funding"] = city_agg["cancelled_funding"].fillna(0)

    city_agg["pct_funding_cancelled"] = np.where(
        city_agg["total_obligated"] > 0,
        city_agg["cancelled_funding"] / city_agg["total_obligated"],
        0.0,
    ).clip(0, 1)

    city_agg["funding_share_impacted"] = np.where(
        city_agg["total_obligated"] > 0,
        city_agg["financial_impact"] / city_agg["total_obligated"],
        0.0,
    ).clip(0, 1)

    city_agg["awards_share_impacted"] = np.where(
        city_agg["total_grants"] > 0,
        city_agg["impacted_grants"] / city_agg["total_grants"],
        0.0,
    ).clip(0, 1)

    city_agg["termination_rate"] = city_agg["funding_share_impacted"]

    conn_census = sqlite3.connect(DB_CENSUS)
    try:
        df_census = pd.read_sql("SELECT * FROM census_combined_ma_places", conn_census)
    finally:
        conn_census.close()

    df_census["city_clean"] = df_census["city_clean"].astype(str).str.upper().str.strip()

    pop_col = "population_2020" if "population_2020" in df_census.columns else "total_population"
    if pop_col not in df_census.columns:
        df_census[pop_col] = 1

    df_census["population_2020"] = pd.to_numeric(df_census[pop_col], errors="coerce").fillna(0)

    if "people_of_color_pct" not in df_census.columns:
        df_census["people_of_color_pct"] = 0.0

    df_census["poc_rate"] = pd.to_numeric(
        df_census["people_of_color_pct"], errors="coerce"
    ).fillna(0) / 100.0

    if "poverty_rate" in df_census.columns:
        df_census["poverty_rate"] = pd.to_numeric(
            df_census["poverty_rate"], errors="coerce"
        ).fillna(0) / 100.0
    else:
        df_census["poverty_rate"] = 0.0

    df_census = (
        df_census.sort_values("population_2020", ascending=False)
        .drop_duplicates(subset=["city_clean"])
    )

    df_final = pd.merge(city_agg, df_census, on="city_clean", how="left")
    df_final = df_final.rename(columns={"city_clean": "municipality"})
    df_final["county"] = df_final["municipality"].map(CITY_TO_COUNTY_STRICT).fillna("UNKNOWN")

    for col in [
        "poc_rate",
        "poverty_rate",
        "termination_rate",
        "financial_impact",
        "population_2020",
        "total_obligated",
        "funding_share_impacted",
        "awards_share_impacted",
        "pct_funding_cancelled",
        "cancelled_funding",
    ]:
        if col in df_final.columns:
            df_final[col] = pd.to_numeric(df_final[col], errors="coerce").fillna(0)

    return df_final


def aggregate_data(df, granularity):
    if df.empty:
        return pd.DataFrame()

    if granularity == "Municipality Level":
        return df

    if granularity == "County Level":
        df_county = df[df["county"] != "UNKNOWN"].copy()

        def get_top_cities_summary(sub_df):
            top_cities = sub_df.sort_values("financial_impact", ascending=False).head(5)
            summary = []
            for _, row in top_cities.iterrows():
                if row["financial_impact"] > 0:
                    summary.append(f"• {row['municipality']}: {_money(row['financial_impact'])}")
            return "<br>".join(summary) if summary else "No significant impact"

        tooltip_series = df_county.groupby("county").apply(get_top_cities_summary)

        grouped = (
            df_county.groupby("county")
            .apply(
                lambda x: pd.Series(
                    {
                        "financial_impact": x["financial_impact"].sum(),
                        "cancelled_funding": x["cancelled_funding"].sum(),
                        "total_grants": x["total_grants"].sum(),
                        "impacted_grants": x["impacted_grants"].sum(),
                        "total_obligated": x["total_obligated"].sum(),
                        "population_2020": x["population_2020"].sum(),
                        "poc_rate": np.average(x["poc_rate"], weights=x["population_2020"])
                        if x["population_2020"].sum() > 0
                        else 0.0,
                        "poverty_rate": np.average(x["poverty_rate"], weights=x["population_2020"])
                        if x["population_2020"].sum() > 0
                        else 0.0,
                    }
                )
            )
            .reset_index()
        )

        grouped["municipality"] = grouped["county"]
        grouped["grant_details"] = tooltip_series.reset_index(name="grant_details")["grant_details"]

        grouped["funding_share_impacted"] = np.where(
            grouped["total_obligated"] > 0,
            grouped["financial_impact"] / grouped["total_obligated"],
            0.0,
        ).clip(0, 1)

        grouped["pct_funding_cancelled"] = np.where(
            grouped["total_obligated"] > 0,
            grouped["cancelled_funding"] / grouped["total_obligated"],
            0.0,
        ).clip(0, 1)

        grouped["awards_share_impacted"] = np.where(
            grouped["total_grants"] > 0,
            grouped["impacted_grants"] / grouped["total_grants"],
            0.0,
        ).clip(0, 1)

        grouped["termination_rate"] = grouped["funding_share_impacted"]
        return grouped

    return df


@st.cache_data(show_spinner=False)
def load_time_series_monthly(start_date, end_date):
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")

    conn = sqlite3.connect(DB_USASPENDING)
    try:
        q = (
            "SELECT \"Action Date\" as action_date, \"Award ID\" as award_id, "
            "\"Transaction Amount\" as amt, \"Action Type\" as action_type "
            "FROM temp_aggregated_transactions "
            f"WHERE \"Action Date\" BETWEEN '{start_str}' AND '{end_str}'"
        )
        df = pd.read_sql_query(q, conn)
    except Exception:
        return pd.DataFrame()
    finally:
        conn.close()

    if df.empty:
        return pd.DataFrame()

    df["action_date"] = pd.to_datetime(df["action_date"], errors="coerce")
    df = df.dropna(subset=["action_date"])
    df["amt"] = pd.to_numeric(df["amt"], errors="coerce").fillna(0)
    df["month"] = df["action_date"].dt.to_period("M").dt.to_timestamp()

    df["neg_abs"] = np.where(df["amt"] < 0, np.abs(df["amt"]), 0.0)
    df["neg_flag"] = df["amt"] < 0

    monthly = (
        df.groupby("month")
        .agg(
            neg_abs_dollars=("neg_abs", "sum"),
            neg_transaction_count=("neg_flag", "sum"),
            awards_with_negative_transactions=("award_id", lambda s: s[df.loc[s.index, "neg_flag"]].nunique()),
            total_transactions=("amt", "size"),
            unique_awards=("award_id", "nunique"),
        )
        .reset_index()
        .sort_values("month")
    )

    monthly["awards_with_negative_transactions"] = monthly["awards_with_negative_transactions"].fillna(0).astype(int)
    monthly["neg_abs_dollars"] = monthly["neg_abs_dollars"].fillna(0.0)

    return monthly

# ==============================================================================
# UI
# ==============================================================================

def main():
    header_left, header_right = st.columns([1.25, 0.95], gap="large")

    with header_left:
        st.title("MA Grant Fairness Audit")

    with header_right:
        with st.expander("What this dashboard adds", expanded=False):
            st.markdown(
                "- Impact share (dollars and awards)\n"
                "- Per-capita toggles\n"
                "- Received vs disrupted view"
            )

    st.sidebar.header("Settings")
    st.sidebar.subheader("Time window")

    min_date = datetime.date(2020, 1, 1)
    max_date = datetime.date(2025, 12, 31)

    start_date = st.sidebar.date_input(
        "Start date",
        min_date,
        min_value=min_date,
        max_value=max_date,
        key="date_start",
    )

    end_date = st.sidebar.date_input(
        "End date",
        max_date,
        min_value=min_date,
        max_value=max_date,
        key="date_end",
    )

    if start_date > end_date:
        st.sidebar.error("End date must be after start date.")
        st.stop()

    st.sidebar.subheader("General")
    exclude_boston_global = st.sidebar.checkbox(
        "Exclude Boston (outlier)",
        value=False,
        key="exclude_boston",
    )

    tabs = st.tabs(["Geography", "Equity", "Time series", "Scope summary"])

    with st.spinner("Loading data..."):
        df_raw = load_and_process_data(start_date, end_date)

    if df_raw.empty:
        st.warning("No impact data found for this date range.")
        st.stop()

    # --------------------------------------------------------------------------
    # Geography
    # --------------------------------------------------------------------------
    with tabs[0]:
        st.subheader("Geographic analysis")

        c1, c2, c3, c4 = st.columns([1.1, 1.1, 1.2, 1.4], gap="large")

        with c1:
            granularity = st.radio(
                "Level",
                ["Municipality Level", "County Level"],
                index=0,
                horizontal=True,
                key="geo_level",
            )

        with c2:
            map_style = st.selectbox(
                "Map style",
                ["Real Boundaries (Choropleth)", "Bubble Map (Dual Layer)", "3D Impact x Demographics"],
                index=0,
                key="geo_map_style",
            )

        with c3:
            sort_choice = st.selectbox(
                "Rank table by",
                [
                    "Financial impact ($)",
                    "Funding share impacted (%)",
                    "Funding cancelled (%)",
                    "Impacted awards (#)",
                    "Awards share impacted (%)",
                    "People of color rate",
                    "Poverty rate",
                ],
                index=0,
                key="geo_rank",
            )

        with c4:
            st.caption("Rank by dollars, funding share, impacted awards, or award share.")

        df_agg = aggregate_data(df_raw, granularity).copy()

        if exclude_boston_global:
            df_agg = df_agg[df_agg["municipality"] != "BOSTON"]
            if granularity == "County Level":
                df_agg = df_agg[df_agg["municipality"] != "SUFFOLK"]

        if df_agg.empty:
            st.warning("No data after filters.")
            st.stop()

        total_impact = df_agg["financial_impact"].sum()
        total_obl = df_agg["total_obligated"].sum()
        total_grants = df_agg["total_grants"].sum()
        impacted_grants = df_agg["impacted_grants"].sum()

        funding_share = _safe_div(total_impact, total_obl)
        awards_share = _safe_div(impacted_grants, total_grants)
        top_by_dollars = df_agg.loc[df_agg["financial_impact"].idxmax()]["municipality"]

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total estimated impact", _money(total_impact))
        k2.metric("Funding share impacted", _pct(funding_share))
        k3.metric("Impacted awards / total awards", f"{int(impacted_grants):,} / {int(total_grants):,}")
        k4.metric("Awards share impacted", _pct(awards_share))

        st.caption(f"Most impacted by dollars: {top_by_dollars}")

        sort_map = {
            "Financial impact ($)": "financial_impact",
            "Funding share impacted (%)": "funding_share_impacted",
            "Funding cancelled (%)": "pct_funding_cancelled",
            "Impacted awards (#)": "impacted_grants",
            "Awards share impacted (%)": "awards_share_impacted",
            "People of color rate": "poc_rate",
            "Poverty rate": "poverty_rate",
        }

        metric_key_map = sort_map.copy()
        sort_col = sort_map[sort_choice]

        if "Real Boundaries" in map_style:
            color_metric_label = st.selectbox(
                "Choropleth color metric",
                [
                    "Financial impact ($)",
                    "Funding share impacted (%)",
                    "Funding cancelled (%)",
                    "Awards share impacted (%)",
                    "People of color rate",
                    "Poverty rate",
                ],
                index=0,
                key="geo_choro_metric",
            )
            impact_metric_name = color_metric_label
            demo_metric_name = None
        else:
            left, right = st.columns(2)

            with left:
                demo_metric_name = st.selectbox(
                    "Base color (demographics)",
                    ["People of color rate", "Poverty rate"],
                    index=0,
                    key="geo_demo_metric",
                )

            with right:
                impact_metric_name = st.selectbox(
                    "Impact (size/height)",
                    [
                        "Financial impact ($)",
                        "Funding share impacted (%)",
                        "Funding cancelled (%)",
                        "Impacted awards (#)",
                        "Awards share impacted (%)",
                    ],
                    index=0,
                    key="geo_impact_metric",
                )

        if granularity == "County Level":
            geo_data = dict(MA_COUNTIES_GEOJSON)
            key_prop = "name"
        else:
            with st.spinner("Fetching MassGIS municipal boundaries..."):
                geo_data = fetch_massgis_towns()
            key_prop = "TOWN"

        data_lookup = df_agg.set_index("municipality").to_dict("index")
        target_col = metric_key_map[impact_metric_name if "Real Boundaries" not in map_style else color_metric_label]
        demo_col = metric_key_map.get(demo_metric_name, None) if "Real Boundaries" not in map_style else None

        if target_col == "financial_impact":
            vals = pd.to_numeric(df_agg[target_col], errors="coerce").fillna(0).values
            log_vals = np.log1p(vals)
            max_val = float(log_vals.max()) if float(log_vals.max()) > 0 else 1.0
            is_log = True
        else:
            max_val = float(pd.to_numeric(df_agg[target_col], errors="coerce").fillna(0).max())
            max_val = max_val if max_val > 0 else 1.0
            is_log = False

        features_to_render = []

        for feature in geo_data.get("features", []):
            g_name = str(feature.get("properties", {}).get(key_prop, "")).upper().strip()
            props = data_lookup.get(g_name)

            feature.setdefault("properties", {})
            feature["properties"]["name"] = g_name
            feature["properties"]["centroid"] = _centroid(feature.get("geometry", {}))

            if not props:
                feature["properties"].update(
                    {
                        "fmt_financial": "$0",
                        "fmt_termination": "0.0%",
                        "fmt_awardshare": "0.0%",
                        "fmt_pct_cancelled": "0.0%",
                        "fmt_impactedawards": "0",
                        "fmt_poc": "0.0%",
                        "fmt_poverty": "0.0%",
                        "fmt_details": "No data",
                        "fill_rgb": [240, 240, 240, 100],
                        "dot_rgb": [200, 200, 200, 100],
                        "dual_color": [200, 200, 200, 120],
                        "elevation": 100,
                        "radius": 100,
                    }
                )
                features_to_render.append(feature)
                continue

            feature["properties"].update(props)

            raw_fin = _safe_num(props.get("financial_impact", 0))
            raw_term = _safe_num(props.get("funding_share_impacted", 0))
            raw_pct_cancelled = _safe_num(props.get("pct_funding_cancelled", 0))
            raw_award_share = _safe_num(props.get("awards_share_impacted", 0))
            raw_impacted_awards = int(_safe_num(props.get("impacted_grants", 0)))
            raw_poc = _safe_num(props.get("poc_rate", 0))
            raw_pov = _safe_num(props.get("poverty_rate", 0))
            raw_details = props.get("grant_details", "No details")

            feature["properties"]["fmt_financial"] = f"${raw_fin:,.0f}"
            feature["properties"]["fmt_termination"] = f"{raw_term:.1%}"
            feature["properties"]["fmt_pct_cancelled"] = f"{raw_pct_cancelled:.1%}"
            feature["properties"]["fmt_awardshare"] = f"{raw_award_share:.1%}"
            feature["properties"]["fmt_impactedawards"] = f"{raw_impacted_awards:,}"
            feature["properties"]["fmt_poc"] = f"{raw_poc:.1%}"
            feature["properties"]["fmt_poverty"] = f"{raw_pov:.1%}"
            feature["properties"]["fmt_details"] = raw_details

            val_impact = _safe_num(props.get(target_col, 0))
            norm_impact = (np.log1p(val_impact) / max_val) if is_log else (val_impact / max_val)
            norm_impact = 0.0 if (np.isnan(norm_impact) or norm_impact < 0) else float(norm_impact)
            norm_impact = min(max(norm_impact, 0.0), 1.0)

            if demo_col:
                val_demo = _safe_num(props.get(demo_col, 0))
                t = min(max(val_demo, 0.0), 1.0)
                r = int(255 * t)
                b = int(255 * (1 - t))
                feature["properties"]["dual_color"] = [r, 0, b, 200]
            else:
                feature["properties"]["dual_color"] = [200, 200, 200, 160]

            feature["properties"]["elevation"] = norm_impact * 50000
            feature["properties"]["radius"] = 300 + (norm_impact * 12000)

            if "Real Boundaries" in map_style:
                denom = float(pd.to_numeric(df_agg[target_col], errors="coerce").fillna(0).max())
                denom = denom if denom > 0 else 1.0

                if target_col == "financial_impact":
                    norm_single = np.log1p(val_impact) / (np.log1p(denom) if denom > 0 else 1.0)
                else:
                    norm_single = val_impact / denom

                norm_single = 0.0 if np.isnan(norm_single) else float(norm_single)
                norm_single = min(max(norm_single, 0.0), 1.0)

                if target_col in (
                    "financial_impact",
                    "funding_share_impacted",
                    "pct_funding_cancelled",
                    "awards_share_impacted",
                    "impacted_grants",
                    "termination_rate",
                ):
                    c = int(255 * (1 - norm_single))
                    feature["properties"]["fill_rgb"] = [255, c, c, 200]
                else:
                    c = int(255 * (1 - norm_single))
                    feature["properties"]["fill_rgb"] = [c, c, 255, 200]
            else:
                feature["properties"]["fill_rgb"] = feature["properties"]["dual_color"]
                feature["properties"]["dot_rgb"] = feature["properties"]["dual_color"]

            features_to_render.append(feature)

        geo_data["features"] = features_to_render

        if "3D" in map_style:
            view_state = pdk.ViewState(latitude=42.1, longitude=-71.5, zoom=8, pitch=60, bearing=30)
            layer = pdk.Layer(
                "GeoJsonLayer",
                geo_data,
                opacity=0.9,
                stroked=False,
                filled=True,
                extruded=True,
                wireframe=True,
                get_elevation="properties.elevation",
                get_fill_color="properties.dual_color",
                pickable=True,
            )
        elif "Bubble" in map_style:
            view_state = pdk.ViewState(latitude=42.1, longitude=-71.5, zoom=8, pitch=0)
            layer = pdk.Layer(
                "ScatterplotLayer",
                geo_data["features"],
                get_position="properties.centroid",
                get_radius="properties.radius",
                get_fill_color="properties.dot_rgb",
                pickable=True,
                opacity=0.8,
                stroked=True,
                filled=True,
                radius_scale=1,
                radius_min_pixels=3,
                radius_max_pixels=100,
                get_line_color=[60, 60, 60],
                line_width_min_pixels=1,
            )
        else:
            view_state = pdk.ViewState(latitude=42.1, longitude=-71.5, zoom=8, pitch=0)
            layer = pdk.Layer(
                "GeoJsonLayer",
                geo_data,
                opacity=0.85,
                stroked=True,
                filled=True,
                extruded=False,
                wireframe=True,
                get_fill_color="properties.fill_rgb",
                get_line_color=[110, 110, 110],
                line_width_min_pixels=1,
                pickable=True,
            )

        tooltip_html = (
            "<b>{name}</b><br>"
            "Estimated impact: {fmt_financial}<br>"
            "Funding share impacted: {fmt_termination}<br>"
            "Funding cancelled: {fmt_pct_cancelled}<br>"
            "Impacted awards: {fmt_impactedawards} • Awards share impacted: {fmt_awardshare}<br>"
            "People of color: {fmt_poc} • Poverty: {fmt_poverty}<br><br>"
            "<b>Top impacted grants</b><br>{fmt_details}"
        )

        st.pydeck_chart(
            pdk.Deck(
                map_style=None,
                initial_view_state=view_state,
                layers=[layer],
                tooltip={"html": tooltip_html},
            ),
            use_container_width=True,
        )

        st.markdown("#### Ranked table")

        table_cols = [
            "municipality",
            "financial_impact",
            "funding_share_impacted",
            "pct_funding_cancelled",
            "impacted_grants",
            "awards_share_impacted",
            "poc_rate",
            "poverty_rate",
        ]

        table_df = df_agg[table_cols].copy().sort_values(sort_col, ascending=False)
        table_df["financial_impact"] = table_df["financial_impact"].apply(_money)
        table_df["funding_share_impacted"] = table_df["funding_share_impacted"].apply(_pct)
        table_df["pct_funding_cancelled"] = table_df["pct_funding_cancelled"].apply(_pct)
        table_df["awards_share_impacted"] = table_df["awards_share_impacted"].apply(_pct)
        table_df["poc_rate"] = table_df["poc_rate"].apply(_pct)
        table_df["poverty_rate"] = table_df["poverty_rate"].apply(_pct)

        table_df = table_df.rename(
            columns={
                "municipality": "Place",
                "financial_impact": "Estimated impact",
                "funding_share_impacted": "Funding share impacted",
                "pct_funding_cancelled": "Funding cancelled",
                "impacted_grants": "Impacted awards",
                "awards_share_impacted": "Awards share impacted",
                "poc_rate": "People of color rate",
                "poverty_rate": "Poverty rate",
            }
        )

        st.dataframe(_right_align_styler(table_df), use_container_width=True, hide_index=True)

    # --------------------------------------------------------------------------
    # Equity
    # --------------------------------------------------------------------------
    with tabs[1]:
        st.subheader("Equity view")

        c_level, c_metric = st.columns([1.0, 1.3], gap="large")

        with c_level:
            st.markdown("##### Level")
            level = st.radio(
                "",
                ["Municipality Level", "County Level"],
                index=0,
                horizontal=True,
                key="equity_level",
                label_visibility="collapsed",
            )

        with c_metric:
            st.markdown("##### Equity metric")
            metric_mode = st.radio(
                "",
                ["Dollars per 10k residents", "Awards per 10k residents"],
                index=0,
                horizontal=True,
                key="equity_metric_mode",
                label_visibility="collapsed",
            )

        df_eq = aggregate_data(df_raw, level).copy()

        if exclude_boston_global:
            df_eq = df_eq[df_eq["municipality"] != "BOSTON"]
            if level == "County Level":
                df_eq = df_eq[df_eq["municipality"] != "SUFFOLK"]

        if df_eq.empty:
            st.warning("No data after filters.")
            st.stop()

        df_eq["population_2020"] = pd.to_numeric(df_eq.get("population_2020", 0), errors="coerce").fillna(0)
        df_eq["financial_impact"] = pd.to_numeric(df_eq.get("financial_impact", 0), errors="coerce").fillna(0)
        df_eq["total_obligated"] = pd.to_numeric(df_eq.get("total_obligated", 0), errors="coerce").fillna(0)
        df_eq["total_grants"] = pd.to_numeric(df_eq.get("total_grants", 0), errors="coerce").fillna(0)
        df_eq["impacted_grants"] = pd.to_numeric(df_eq.get("impacted_grants", 0), errors="coerce").fillna(0)

        df_eq["impact_dollars_per_10k"] = np.where(
            df_eq["population_2020"] > 0,
            (df_eq["financial_impact"] / df_eq["population_2020"]) * 10000.0,
            0.0,
        )

        df_eq["impacted_awards_per_10k"] = np.where(
            df_eq["population_2020"] > 0,
            (df_eq["impacted_grants"] / df_eq["population_2020"]) * 10000.0,
            0.0,
        )

        eq_metric_col = (
            "impact_dollars_per_10k"
            if metric_mode == "Dollars per 10k residents"
            else "impacted_awards_per_10k"
        )

        k_top_1, k_top_2 = st.columns(2, gap="large")
        k_top_1.metric("Total estimated impact", _money(df_eq["financial_impact"].sum()))
        k_top_2.metric(
            "Funding share impacted",
            _pct(_safe_div(df_eq["financial_impact"].sum(), df_eq["total_obligated"].sum())),
        )

        k_bot_1, k_bot_2 = st.columns(2, gap="large")
        k_bot_1.metric("Total impacted awards", f"{int(df_eq['impacted_grants'].sum()):,}")
        k_bot_2.metric(
            "Awards share impacted",
            _pct(_safe_div(df_eq["impacted_grants"].sum(), df_eq["total_grants"].sum())),
        )

        left, right = st.columns([1.15, 1.0], gap="large")

        with left:
            st.markdown("#### Number of rows")
            n = st.slider("", 10, 50, 20, 5, key="equity_top_n", label_visibility="collapsed")

            top_cols = [
                "municipality",
                "county",
                "population_2020",
                "financial_impact",
                "impact_dollars_per_10k",
                "impacted_grants",
                "impacted_awards_per_10k",
                "poc_rate",
                "poverty_rate",
            ]

            top = df_eq[top_cols].copy().sort_values(eq_metric_col, ascending=False).head(n)

            top["financial_impact"] = top["financial_impact"].apply(_money)
            top["impact_dollars_per_10k"] = top["impact_dollars_per_10k"].apply(lambda x: f"${x:,.0f}")
            top["impacted_awards_per_10k"] = top["impacted_awards_per_10k"].apply(lambda x: f"{x:,.2f}")
            top["poc_rate"] = top["poc_rate"].apply(_pct)
            top["poverty_rate"] = top["poverty_rate"].apply(_pct)

            top = top.rename(
                columns={
                    "municipality": "Place",
                    "county": "County",
                    "population_2020": "Population",
                    "financial_impact": "Impact ($)",
                    "impact_dollars_per_10k": "Impact per 10k ($)",
                    "impacted_grants": "Impacted awards",
                    "impacted_awards_per_10k": "Impacted awards per 10k",
                    "poc_rate": "People of color rate",
                    "poverty_rate": "Poverty rate",
                }
            )

            st.dataframe(_right_align_styler(top), use_container_width=True, hide_index=True)

        with right:
            st.markdown("#### Received vs disrupted (scatter)")

            c_a, c_b = st.columns([1.1, 1.0], gap="large")

            with c_a:
                st.markdown("##### Scatter y-axis")
                scatter_y_mode = st.radio(
                    "",
                    ["Disrupted", "Received"],
                    index=0,
                    horizontal=True,
                    key="equity_scatter_y_mode",
                    label_visibility="collapsed",
                )

            with c_b:
                st.markdown("##### Y-axis unit")
                y_units = st.radio(
                    "",
                    ["Per 10k residents", "Total (raw)"],
                    index=0,
                    horizontal=True,
                    key="equity_scatter_units",
                    label_visibility="collapsed",
                )

            x_choice = st.selectbox(
                "X-axis (community context)",
                ["poverty_rate", "poc_rate"],
                index=0,
                key="equity_compare_x",
            )

            if scatter_y_mode == "Disrupted":
                y_base = "financial_impact"
                y_title = "Funding disrupted"
            else:
                y_base = "total_obligated"
                y_title = "Funding received (obligated)"

            df_plot = df_eq.copy()

            if y_units == "Per 10k residents":
                y_col = f"{y_base}_per_10k"
                df_plot[y_col] = np.where(
                    df_plot["population_2020"] > 0,
                    (df_plot[y_base] / df_plot["population_2020"]) * 10000.0,
                    0.0,
                )
                y_axis_title = f"{y_title} per 10k"
            else:
                y_col = y_base
                y_axis_title = f"{y_title} (total)"

            if _altair_available():
                import altair as alt

                df_plot["Place"] = df_plot["municipality"]

                chart = (
                    alt.Chart(df_plot)
                    .mark_circle(opacity=0.75)
                    .encode(
                        x=alt.X(
                            f"{x_choice}:Q",
                            title="Poverty rate" if x_choice == "poverty_rate" else "People of color rate",
                        ),
                        y=alt.Y(f"{y_col}:Q", title=y_axis_title),
                        size=alt.Size("population_2020:Q", title="Population"),
                        tooltip=[
                            alt.Tooltip("Place:N"),
                            alt.Tooltip("county:N", title="County"),
                            alt.Tooltip("population_2020:Q", format=",.0f", title="Population"),
                            alt.Tooltip("financial_impact:Q", format=",.0f", title="Impact ($)"),
                            alt.Tooltip("total_obligated:Q", format=",.0f", title="Obligated ($)"),
                            alt.Tooltip("impacted_grants:Q", format=",.0f", title="Impacted awards"),
                            alt.Tooltip("poc_rate:Q", format=".1%", title="People of color"),
                            alt.Tooltip("poverty_rate:Q", format=".1%", title="Poverty"),
                        ],
                    )
                    .properties(height=430)
                )

                st.altair_chart(chart, use_container_width=True)
            else:
                st.info("Install Altair for the scatterplot: `pip install altair`")

    # --------------------------------------------------------------------------
    # Time series
    # --------------------------------------------------------------------------
    with tabs[2]:
        st.subheader("Monthly time series")

        ts = load_time_series_monthly(start_date, end_date)

        if ts.empty:
            st.warning("No transactions found for this period.")
            st.stop()

        k1, k2, k3 = st.columns(3)
        k1.metric("Total negative dollars (absolute)", _money(ts["neg_abs_dollars"].sum()))
        k2.metric("Number of months", int(ts.shape[0]))
        k3.metric("Awards with negative transactions", int(ts["awards_with_negative_transactions"].sum()))

        left, right = st.columns(2, gap="large")

        if _altair_available():
            import altair as alt

            base = alt.Chart(ts).encode(x=alt.X("month:T", title="Month"))

            line_dollars = base.mark_line().encode(
                y=alt.Y(
                    "neg_abs_dollars:Q",
                    title="Negative dollars (absolute)",
                    axis=alt.Axis(format="~s"),
                ),
                tooltip=[
                    alt.Tooltip("month:T", title="Month"),
                    alt.Tooltip("neg_abs_dollars:Q", format=",.0f", title="Negative dollars (absolute)"),
                    alt.Tooltip("awards_with_negative_transactions:Q", title="Awards with negative transactions"),
                ],
            )

            line_awards = base.mark_line(strokeDash=[4, 2]).encode(
                y=alt.Y(
                    "awards_with_negative_transactions:Q",
                    title="Awards with negative transactions",
                ),
                tooltip=[
                    alt.Tooltip("month:T", title="Month"),
                    alt.Tooltip("awards_with_negative_transactions:Q", title="Awards with negative transactions"),
                ],
            )

            with left:
                st.markdown("**Negative dollars (absolute)**")
                st.altair_chart(line_dollars.properties(height=320), use_container_width=True)

            with right:
                st.markdown("**Awards with negative transactions**")
                st.altair_chart(line_awards.properties(height=320), use_container_width=True)

        else:
            with left:
                st.markdown("**Negative dollars (absolute)**")
                st.line_chart(ts.set_index("month")[["neg_abs_dollars"]], use_container_width=True)

            with right:
                st.markdown("**Awards with negative transactions**")
                st.line_chart(ts.set_index("month")[["awards_with_negative_transactions"]], use_container_width=True)

        st.markdown("#### Monthly table")

        t = ts.copy()
        t["month"] = t["month"].dt.strftime("%Y-%m")
        t["neg_abs_dollars"] = t["neg_abs_dollars"].apply(_money)

        t = t.rename(
            columns={
                "month": "Month",
                "neg_abs_dollars": "Negative dollars (absolute)",
                "neg_transaction_count": "Negative transaction count",
                "awards_with_negative_transactions": "Awards with negative transactions",
                "total_transactions": "Total transactions",
                "unique_awards": "Unique awards",
            }
        )

        st.dataframe(_right_align_styler(t), use_container_width=True, hide_index=True)

    # --------------------------------------------------------------------------
    # Scope summary
    # --------------------------------------------------------------------------
    with tabs[3]:
        st.subheader("Grant scope summary")

        scope_data = {
            "Scope Type": ["STATE-WIDE", "COUNTY-WIDE", "ZIP CODE/CITY"],
            "Total Cancellations": [1133, 131, 1287],
            "Total Amount Cancelled ($)": [2842387599, 45734355, 413609736],
        }

        df_scope = pd.DataFrame(scope_data)

        if _altair_available():
            import altair as alt

            c1, c2 = st.columns(2, gap="large")

            with c1:
                st.markdown("**Count of cancelled grants**")
                st.altair_chart(
                    alt.Chart(df_scope)
                    .mark_bar()
                    .encode(x="Scope Type:N", y="Total Cancellations:Q")
                    .properties(height=320),
                    use_container_width=True,
                )

            with c2:
                st.markdown("**Cancelled dollars**")
                df_amt = df_scope.copy()
                df_amt["Amount ($M)"] = df_amt["Total Amount Cancelled ($)"] / 1_000_000
                st.altair_chart(
                    alt.Chart(df_amt)
                    .mark_bar()
                    .encode(x="Scope Type:N", y="Amount ($M):Q")
                    .properties(height=320),
                    use_container_width=True,
                )

        df_display = df_scope.copy()
        df_display["Total Amount Cancelled ($)"] = df_display["Total Amount Cancelled ($)"].apply(_money)
        df_display = df_display.rename(
            columns={
                "Total Cancellations": "Count",
                "Total Amount Cancelled ($)": "Amount",
            }
        )

        st.dataframe(_right_align_styler(df_display), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()