# 📊 MA Grant Fairness Audit Dashboard

An interactive visualization tool designed to analyze the impact of federal grant terminations across Massachusetts communities. This dashboard correlates financial data (grant cancellations/rescissions) with demographic vulnerability (POC rate, Poverty rate) to identify potential systemic inequities.

🔗 **Live Demo:** https://grantterminationvisualization-z3ahsdbtyxtxy9fuotpf8r.streamlit.app/

---

## 🚀 Key Features

*   **Dual-Layer Geospatial Analysis**:
    *   **Base Layer (Color)**: Visualizes community vulnerability (e.g., POC Rate, Poverty Rate).
    *   **Action Layer (Size/Height)**: Visualizes financial impact magnitude (e.g., $ Cancelled, Termination Rate).
    *   **3D Mode**: Extrudes maps based on impact severity for intuitive "high-impact" identification.
*   **Dynamic Granularity**: Instantly toggle between **Municipality Level** (351 towns) and **County Level** (14 counties).
*   **Real-Time Filtering**:
    *   Date Range (2020-2025).
    *   Outlier Handling ("Exclude Boston" toggle to unskew data distribution).
*   **Drill-Down Data**: Detailed tooltips showing specific cancelled award IDs and amounts on hover, coupled with a sortable raw data table.

---

## 🛠️ Technology Stack

*   **Frontend**: [Streamlit](https://streamlit.io/)
*   **Visualization**: [PyDeck](https://deck.gl/) (High-performance 3D/2D mapping)
*   **Data Processing**: Pandas, NumPy
*   **Database**: SQLite (`usaspending_lite.db`) - A lightweight, optimized subset of the USAspending database.
*   **Geography**: MassGIS ArcGIS REST API (Real-time GeoJSON fetching) & Custom Polygon Mapping.

---

## 📂 Project Structure

```text
├── app.py                  # Main Streamlit application entry point
├── usaspending_lite.db     # Optimized database (31MB) for deployment
├── census_data_ma.db       # Demographic data (POC, Poverty, Income)
├── requirements.txt        # Python dependencies
└── create_lite_db.py       # Script used to generate the lite database
```

---

## 💻 Local Installation & Usage

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/your-username/your-repo-name.git
    cd your-repo-name
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the App**:
    ```bash
    streamlit run app.py
    ```
    The app will open in your default browser at `http://localhost:8501`.

---

## 📊 How to Read the Dashboard

### 1. The Map (Visual Analysis)
*   **Color Scale (Blue/Purple)**: Darker colors indicate higher vulnerability (e.g., higher % of People of Color).
*   **Bubbles / 3D Bars (Red/Orange)**: Larger or taller elements indicate higher financial loss.
*   **Interpretation**: Look for **Large Red Bubbles** on top of **Dark Blue Areas**. This intersection suggests a vulnerable community suffering disproportionate financial impact.

### 2. The Filters (Sidebar)
*   **Exclude Boston**: Since Boston's grant volume is massive, checking this box removes it from the visualization, allowing you to see patterns in smaller Gateway Cities (e.g., Brockton, Lawrence, Springfield) without scale distortion.
*   **Sort Table By**: Use this to quickly find the "Top 10" towns by specific metrics in the data table below the map.

---

## 📝 Data Sources
*   **Financial Data**: [USAspending.gov](https://www.usaspending.gov/) (Federal grant obligations, de-obligations, and dates).
*   **Demographic Data**: U.S. Census Bureau (ACS 5-Year Estimates & Decennial Census) via `census_data_ma.db`.
*   **Geographic Boundaries**: MassGIS (Bureau of Geographic Information).

