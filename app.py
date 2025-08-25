from dash import Dash, html, dcc, Input, Output
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import requests
from io import BytesIO
import import_ipynb
import DMRS 

# LOAD DATA
dropbox_links=[
    "https://www.dropbox.com/scl/fi/n0z022kezlsm8jqdmm2c6/cp_returns_monthly.csv?rlkey=5ut6xy1qmt4sb3jm35xisr8m8&st=0z71riq6&dl=1",
    "https://www.dropbox.com/scl/fi/wifgiwmnbbvs1l9r72r2a/portsort_returns_monthly.csv?rlkey=n0b6ofwkma08jl019hjm1uebt&st=odzpic5f&dl=1",
    "https://www.dropbox.com/scl/fi/5fgnm4qm3n28dqg1edinj/hedge_returns_monthly.csv?rlkey=s6fta69i22r3h3dsmn2gh5jgy&st=4dkoj9zl&dl=1",
    "https://www.dropbox.com/scl/fi/qm7rvq5j0h0vf3dg9rzk4/hedge_ratios.csv?rlkey=q1gaeh2ujbnaol96vld8vb363&st=0bbml2e7&dl=1",
    "https://www.dropbox.com/scl/fi/aska81o084j10y4mgissy/cep_returns_monthly.csv?rlkey=tkjnacgmqyup6d47ufp4wvbo2&st=iipfz7yn&dl=1",
    "https://www.dropbox.com/scl/fi/78is62x9g59mo7woe73mx/rf_monthly.csv?rlkey=2r4byd1txfper86ajdzafqsi3&st=wn7gw3j5&dl=1"
]

files = {
    "CP_Returns": pd.read_csv(BytesIO(requests.get(dropbox_links[0]).content)),
    "Port_Annual": pd.read_csv(BytesIO(requests.get(dropbox_links[1]).content)),
    "Hedge_Returns":pd.read_csv(BytesIO(requests.get(dropbox_links[2]).content)),
    "Hedge_Ratios":pd.read_csv(BytesIO(requests.get(dropbox_links[3]).content)),
    "CEP_Returns":pd.read_csv(BytesIO(requests.get(dropbox_links[4]).content)),
    "RF_Monthly":pd.read_csv(BytesIO(requests.get(dropbox_links[5]).content)),
}

# Input Processing
files["CP_Returns"]["date"]=pd.to_datetime(files["CP_Returns"]["date"])
files["CEP_Returns"]["date"]=pd.to_datetime(files["CEP_Returns"]["date"])
files["RF_Monthly"]["date"]=pd.to_datetime(files["RF_Monthly"]["date"])
files["Port_Annual"]["date"]=pd.to_datetime(files["Port_Annual"]["date"])
files["Hedge_Returns"]["date"]=pd.to_datetime(files["Hedge_Returns"]["date"])
files["Hedge_Ratios"]["ranktime"] = pd.to_datetime(files["Hedge_Ratios"]["ranktime"], format="%Y")
unique_chars=files["CP_Returns"]["char"].unique()
unique_char1,unique_char2,loadings=files["Port_Annual"]["char1"].unique(),files["Port_Annual"]["char2"].unique(),list(files["Port_Annual"]["loading"].unique())
char_combos=[]
for c in unique_char1:
    for c2 in unique_char2:
        char_combos.append((c,c2))
available_hedge_chars = ["h_" + char for char in files["Hedge_Returns"]["char"].unique()]

# Generate timestamps
dates = pd.date_range(
    start=files["CP_Returns"]["date"].min(),
    end=files["CP_Returns"]["date"].max(),
    freq="MS"
)
date_to_pos = {date: int(date.timestamp()) for date in dates}
pos_to_date = {v: k for k, v in date_to_pos.items()}
date_positions = list(date_to_pos.values())

# Build Static Figures
figures_dict = {}

def add_fig(label, func, *args):
    try:
        output = func(*args)
        if isinstance(output, list):
            for i, f in enumerate(output):
                figures_dict[f"{label} {i+1}"] = f
        elif output is not None:
            figures_dict[label] = output
    except Exception as e:
        err = go.Figure().add_annotation(text=f"{label} error: {e}", showarrow=False)
        figures_dict[f"{label} (error)"] = err


add_fig("Cumulative Characteristic Portfolio Returns", DMRS.plot_cumulative_cp_returns, files["CP_Returns"], files["RF_Monthly"])
# add_fig("Hedge Ratio Time Series", DMRS.build_figure_2, files["Hedge_Ratios"])
add_fig("Cumulative Characteristic Efficient Portfolio Returns", DMRS.plot_cumulative_cep_returns, files["CEP_Returns"], files["RF_Monthly"])
add_fig("Characteristic Efficient Portfolio Sharpe Ratio Comparison", DMRS.format_rc_tables_visual, files["CP_Returns"], files["CEP_Returns"], unique_chars)
add_fig("Cumulative Characteristic Portfolios Versus Characteristic Efficient Portfolios", DMRS.plot_avg_cumulative_cp_cep, files["CP_Returns"], files["CEP_Returns"], files["RF_Monthly"])
add_fig("Cumulative Hedge Portfolio Returns",DMRS.plot_cumulative_hedge_returns,files["Hedge_Returns"],files["RF_Monthly"])
add_fig("Optimal Cumulative Characteristic Portfolios Versus Optimal Characteristic Efficient Portfolios", DMRS.plot_optimal_cumulative_cp_cep, files["CP_Returns"], files["CEP_Returns"], files["RF_Monthly"])

figure_2 = DMRS.triple_sorted_returns(files["Port_Annual"])
figure_3 = DMRS.triple_sorted_regression(files["Port_Annual"], files["CP_Returns"])

# custom figure 2 & 3 formatting
def custom_figure_2_table(df, factor_label="HML"):
    df.columns = [' | '.join(map(str, col)) if isinstance(col, tuple) else str(col) for col in df.columns]
    columns = df.columns

    header_row1 = html.Tr([
        html.Th("Char-Portfolio", colSpan=2, style={"textAlign": "center", "backgroundColor": "#DDEEFF", "fontWeight": "bold", "fontSize": "15px", "padding": "8px"}),
        html.Th(f"\u03B2̂_{factor_label}-Portfolio", colSpan=len(columns) - 2, style={"textAlign": "center", "backgroundColor": "#DDEEFF", "fontWeight": "bold", "fontSize": "15px", "padding": "8px"})
    ])

    header_row2 = html.Tr([
        html.Th(col, style={"fontWeight": "bold", "backgroundColor": "lightgray", "padding": "6px", "fontSize": "14px", "textAlign": "left"}) for col in columns
    ])

    first_col_values = df.iloc[:, 0].tolist()
    deduped_col = []
    prev_val = None
    for val in first_col_values:
        if val == prev_val:
            deduped_col.append(" ")
        else:
            deduped_col.append(val)
            prev_val = val

    df_display = df.copy()
    df_display.iloc[:, 0] = deduped_col
    df_display.iloc[:, 1:] = df_display.iloc[:, 1:].applymap(lambda x: f"{x:.2f}" if isinstance(x, (float, int)) else x)
    body_rows = []
    for i in range(df_display.shape[0]):
        row_style = {"backgroundColor": "#F9F9F9" if i % 2 else "white", "fontSize": "13px", "padding": "6px", "textAlign": "left"}
        if str(df_display.iloc[i, 0]).strip() == "Avg.":
            row_style.update({"backgroundColor": "#EFEFEF", "fontWeight": "bold"})
        row = html.Tr([html.Td(df_display.iloc[i][col], style=row_style) for col in columns])
        body_rows.append(row)

    return html.Table([header_row1, header_row2] + body_rows, style={"width": "100%", "borderCollapse": "collapse", "marginBottom": "30px", "boxShadow": "0 2px 6px rgba(0,0,0,0.05)"})


def custom_figure_3_table(df, factor_label, coefficient_symbol="β̂"):
    import re

    df = df.copy()
    
    df.columns = [' | '.join(map(str, c)) if isinstance(c, tuple) else str(c) for c in df.columns]
    columns = df.columns

    col0, col1 = columns[0], columns[1]
    value_cols = list(columns[2:])

    # parse coefficients
    def _point_estimate(cell):
        if pd.isna(cell):
            return np.nan
        s = str(cell).replace("\u2212", "-")         # unicode minus
        s = re.sub(r"<[^>]*>", "", s).strip()        # strip HTML tags
        first = s.split("<br>", 1)[0] if "<br>" in s else re.split(r"\s*\(", s, 1)[0]
        first = first.replace(",", "").strip()
        m = re.search(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", first)
        return float(m.group()) if m else np.nan

    # Remove any pre-existing Avg. rows 
    is_pre_avg = df[col0].astype(str).str.strip().isin(["Avg.", "Avg. of Avg."])
    df = df.loc[~is_pre_avg].copy()

    # Save per-block averages
    groups_in_order, seen = [], set()
    for v in df[col0]:
        if v not in seen:
            groups_in_order.append(v)
            seen.add(v)

    # Build table rows WITHOUT inserting the per-block "Avg." rows
    blocks = []
    avg_rows = []  # store the block averages to compute "Avg. of Avg."
    for g in groups_in_order:
        block = df[df[col0] == g].copy()
        # compute block average (coefficients only)
        avg_vals = {}
        for vc in value_cols:
            nums = block[vc].apply(_point_estimate).astype(float)
            avg_vals[vc] = np.nanmean(nums.values) if np.isfinite(nums).any() else np.nan

        blocks.append(block)                     # keep only the block rows 
        avg_row = {col0: "Avg.", col1: ""}; avg_row.update(avg_vals)
        avg_rows.append(avg_row)                

    df_no_block_avgs = pd.concat(blocks, ignore_index=True) if blocks else df.copy()

    # Append a "Avg. of Avg." row
    if avg_rows:
        avg_of_avg = {col0: "Avg.", col1: ""}
        for vc in value_cols:
            vals = [r[vc] for r in avg_rows if isinstance(r[vc], (int, float, np.floating)) and np.isfinite(r[vc])]
            avg_of_avg[vc] = float(np.mean(vals)) if vals else np.nan
        df_with_avg = pd.concat([df_no_block_avgs, pd.DataFrame([avg_of_avg])], ignore_index=True)
    else:
        df_with_avg = df_no_block_avgs

    header_row1 = html.Tr([
        html.Th("Char-Portfolio", colSpan=2, style={
            "textAlign": "center", "backgroundColor": "#DDEEFF",
            "fontWeight": "bold", "fontSize": "15px", "padding": "8px"
        }),
        html.Th(f"{coefficient_symbol}_{factor_label}-Portfolio", colSpan=len(columns) - 2, style={
            "textAlign": "center", "backgroundColor": "#DDEEFF",
            "fontWeight": "bold", "fontSize": "15px", "padding": "8px"
        })
    ])

    header_row2 = html.Tr([
        html.Th(col, style={"fontWeight": "bold", "backgroundColor": "lightgray",
                            "padding": "6px", "fontSize": "14px", "textAlign": "left"})
        for col in columns
    ])

    # De-duplicate first column 
    first_col_values = df_with_avg.iloc[:, 0].tolist()
    deduped_col, prev_val = [], None
    for val in first_col_values:
        deduped_col.append(" " if val == prev_val else val)
        prev_val = val

    df_display = df_with_avg.copy()
    df_display.iloc[:, 0] = deduped_col

    # Format numerics 
    df_display.iloc[:, 1:] = df_display.iloc[:, 1:].applymap(
        lambda x: f"{x:.2f}" if isinstance(x, (int, float, np.number)) and np.isfinite(x) else x
    )

    body_rows = []
    for i in range(df_display.shape[0]):
        label = str(df_display.iloc[i, 0]).strip()
        row_style = {"backgroundColor": "#F9F9F9" if i % 2 else "white",
                     "fontSize": "13px", "padding": "6px", "textAlign": "left"}
        if label == "Avg. of Avg.":
            row_style.update({"backgroundColor": "#EFEFEF", "fontWeight": "bold"})
        row = html.Tr([html.Td(df_display.iloc[i][col], style=row_style) for col in columns])
        body_rows.append(row)

    return html.Table([header_row1, header_row2] + body_rows,
                      style={"width": "100%", "borderCollapse": "collapse",
                             "marginBottom": "30px", "boxShadow": "0 2px 6px rgba(0,0,0,0.05)"})

# Layout
app = Dash(__name__)
app.title = "The Cross Section of Risk and Returns Dashboard"

app.layout = html.Div([
    html.H1("The Cross Section of Risk and Returns Dashboard", style={"textAlign": "center", "padding": "20px"}),
    html.Div([
        html.Label("Quick Select Date Range:"),
        dcc.RadioItems(
            id="quick-range-select",
            options=[
                {"label": "1Y", "value": "1Y"},
                {"label": "5Y", "value": "5Y"},
                {"label": "10Y", "value": "10Y"},
                {"label": "All", "value": "ALL"}
            ],
            value="ALL",
            inline=True,
            style={"marginBottom": "10px"}
        ),
        dcc.DatePickerRange(
            id="date-range-picker",
            min_date_allowed=files["CP_Returns"]["date"].min().date(),
            max_date_allowed=files["CP_Returns"]["date"].max().date(),
            start_date=files["CP_Returns"]["date"].min().date(),
            end_date=files["CP_Returns"]["date"].max().date(),
            display_format="MMM YYYY"
        ),
        html.Div(id="date-range-display", style={"marginTop": "10px", "fontWeight": "bold"})
    ]),
    dcc.Tabs([
        dcc.Tab(label="Characteristic Efficient Portfolio", 
            children=[
                html.Div([
                    dcc.Graph(id="cp-cumulative-graph", config={"responsive": True}, style={"minWidth": "600px", "height": "500px"}),
                    dcc.Graph(id="cep-cumulative-graph", config={"responsive": True}, style={"minWidth": "600px", "height": "500px"}),
                ], style={
                    "display": "flex",
                    "overflowX": "auto",
                    "gap": "20px",
                    "padding": "20px"
                }),
                html.Div([
                    dcc.Graph(id="cp-vs-cep-graph", config={"responsive": True}, style={"minWidth": "600px", "height": "500px"}),
                    dcc.Graph(id="optimal-cp-vs-cep-graph", config={"responsive": True}, style={"minWidth": "600px", "height": "500px"}),
                ], style={
                    "display": "flex",
                    "overflowX": "auto",
                    "gap": "20px",
                    "padding": "20px"
                }),
                html.Div([
                    dcc.Graph(id="cep-sr-comparison-graph", config={"responsive": True})
                ], className="card", style={"padding": "20px"})
            ]
        ),

        dcc.Tab(label="Hedge Portfolio", children=[
            html.Div([
                html.Label("Select Hedge Characteristics for EW Portfolio:"),
                dcc.Dropdown(
                    id="char-dropdown",
                    options=[{"label": char, "value": char} for char in available_hedge_chars],
                    value=["h_BEME", "h_OP"],
                    multi=True
                )
            ], style={"padding": "10px"}),

            html.Div([
                dcc.Graph(id="regression-table-graph", config={"responsive": True}, style={"width": "100%", "height": "500px"})
            ], className="card", style={"padding": "20px"}),

            html.Div(
                id="hedge-graph-container",
                style={
                    "whiteSpace": "nowrap",
                    "overflowX": "auto",
                    "padding": "20px",
                    "width": "100%"
                }
            ),

            html.Div([
                dcc.Graph(
                    id="cumulative-hedge-returns-graph",
                    config={"responsive": True},
                    style={"height": "500px", "width": "100%"}
                )
            ], className="card", style={"padding": "20px"})
        ]),

        dcc.Tab(label="Portfolio Sorts", children=[
            html.Div([
                html.H3("Triple-Sorted Portfolio Excess Returns"),
                dcc.Dropdown(
                    id="figure-2-dropdown",
                    options=[{"label": key, "value": key} for key in figure_2.keys()],
                    value=list(figure_2.keys())[0],
                    className="dash-dropdown"
                ),
                html.Div(id='figure-2-container')
            ], className="card"),

            html.Div([
                html.H3("Alphas and Loadings for the Triple-Sorted Portfolios"),
                dcc.Dropdown(
                    id="figure-3-dropdown",
                    options=[{"label": key, "value": key} for key in figure_3[0].keys()],
                    value=list(figure_3[0].keys()),
                    className="dash-dropdown",
                    multi=False
                ),
                html.Div(id='figure-3-container')
            ], className="card")
        ])
    ])
])

# Callbacks?

def _to_dt_range(start_date, end_date):
    return pd.to_datetime(start_date), pd.to_datetime(end_date)

@app.callback(
    Output("date-range-picker", "start_date"),
    Output("date-range-picker", "end_date"),
    Input("quick-range-select", "value")
)
def update_date_range(selected_range):
    max_date = files["CP_Returns"]["date"].max().date()
    
    if selected_range == "1Y":
        start_date = (max_date - pd.DateOffset(years=1)).date()
    elif selected_range == "5Y":
        start_date = (max_date - pd.DateOffset(years=5)).date()
    elif selected_range == "10Y":
        start_date = (max_date - pd.DateOffset(years=10)).date()
    else:
        start_date = files["CP_Returns"]["date"].min().date()
    
    end_date = max_date
    return start_date, end_date

@app.callback(
    Output("optimal-cp-vs-cep-graph", "figure"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)
def update_cp_vs_cep(start_date, end_date):
    if not start_date or not end_date:
        return go.Figure()  

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    df_cp = files["CP_Returns"]
    df_cep = files["CEP_Returns"]
    df_rf = files["RF_Monthly"]

    return DMRS.plot_optimal_cumulative_cp_cep(
        df_cp[(df_cp["date"] >= start) & (df_cp["date"] <= end)],
        df_cep[(df_cep["date"] >= start) & (df_cep["date"] <= end)],
        df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
    )

@app.callback(
    Output("cp-cumulative-graph", "figure"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)
def update_cp_returns(start_date, end_date):
    if not start_date or not end_date:
        return go.Figure()

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    df_cp = files["CP_Returns"]
    df_rf = files["RF_Monthly"]

    return DMRS.plot_cumulative_cp_returns(
        df_cp[(df_cp["date"] >= start) & (df_cp["date"] <= end)],
        df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
    )

@app.callback(
    Output("cep-cumulative-graph", "figure"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)
def update_cep_returns(start_date, end_date):
    if not start_date or not end_date:
        return go.Figure()

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    df_cep = files["CEP_Returns"]
    df_rf = files["RF_Monthly"]

    return DMRS.plot_cumulative_cep_returns(
        df_cep[(df_cep["date"] >= start) & (df_cep["date"] <= end)],
        df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
    )

@app.callback(
    Output("cp-vs-cep-graph", "figure"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)
def update_cp_vs_cep(start_date, end_date):
    if not start_date or not end_date:
        return go.Figure()

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    df_cp = files["CP_Returns"]
    df_cep = files["CEP_Returns"]
    df_rf = files["RF_Monthly"]

    return DMRS.plot_avg_cumulative_cp_cep(
        df_cp[(df_cp["date"] >= start) & (df_cp["date"] <= end)],
        df_cep[(df_cep["date"] >= start) & (df_cep["date"] <= end)],
        df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
    )

@app.callback(
    Output("cep-sr-comparison-graph", "figure"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)
def update_cep_sr(start_date, end_date):
    s, e = _to_dt_range(start_date, end_date)
    df_cp  = files["CP_Returns"]
    df_cep = files["CEP_Returns"]
    return DMRS.format_rc_tables_visual(
        df_cp[(df_cp["date"] >= s) & (df_cp["date"] <= e)],
        df_cep[(df_cep["date"] >= s) & (df_cep["date"] <= e)],
        characteristics=unique_chars
    )

@app.callback(
    Output("regression-table-graph", "figure"),
    Input("char-dropdown", "value"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)
def update_regression_table(selected_chars, start_date, end_date):
    s, e = _to_dt_range(start_date, end_date)
    df_cp = files["CP_Returns"]
    df_hedge = files["Hedge_Returns"]
    df_cp = df_cp[(df_cp["date"] >= s) & (df_cp["date"] <= e)]
    df_hedge = df_hedge[(df_hedge["date"] >= s) & (df_hedge["date"] <= e)]
    return DMRS.generate_table4(
        hedge_df=df_hedge,
        cp_df=df_cp,
        EW_portfolio=selected_chars if selected_chars else None
    )

def build_figure_2_single(hedge_ratios, cep_char):
    subset = hedge_ratios[hedge_ratios["cep_char"] == cep_char]
    fig = go.Figure()
    for hedge_char in subset["hedge_char"].dropna().unique():
        hedge_data = subset[subset["hedge_char"] == hedge_char]
        fig.add_trace(go.Scatter(
            x=hedge_data["ranktime"],
            y=hedge_data["hedge_ratio"],
            mode="lines",
            name=hedge_char
        ))
    fig.update_layout(
        title=f"Hedge Ratios Time Series: {cep_char}",
        xaxis_title="Date",
        yaxis_title="Hedge Ratio",
        template="plotly_white"
    )
    return fig


@app.callback(
    Output("hedge-graph-container", "children"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)
def update_hedge_graphs(start_date, end_date):
    s, e = _to_dt_range(start_date, end_date)
    df = files["Hedge_Ratios"]
    df_filtered = df[(df["ranktime"] >= s) & (df["ranktime"] <= e)]
    children = []
    for cep_char in df_filtered["cep_char"].dropna().unique():
        fig = build_figure_2_single(df_filtered, cep_char)
        children.append(html.Div([
            dcc.Graph(figure=fig, config={"responsive": True}, style={"height": "500px", "width": "100%"})
        ], className="card", style={
            "display": "inline-block",
            "verticalAlign": "top",
            "minWidth": "600px",
            "maxWidth": "700px",
            "marginRight": "20px"
        }))
    return children


@app.callback(
    Output("cumulative-hedge-returns-graph", "figure"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)
def update_cumulative_hedge_returns(start_date, end_date):
    s, e = _to_dt_range(start_date, end_date)
    hedge = files["Hedge_Returns"]
    rf    = files["RF_Monthly"]
    hedge = hedge[(hedge["date"] >= s) & (hedge["date"] <= e)]
    rf    = rf[(rf["date"] >= s) & (rf["date"] <= e)]
    return DMRS.plot_cumulative_hedge_returns(hedge, rf)


def triple_tables_for_range(port_annual, start_date, end_date):
    df = port_annual.copy()
    if not np.issubdtype(df["date"].dtype, np.datetime64):
        df["date"] = pd.to_datetime(df["date"])
    s = pd.to_datetime(start_date); e = pd.to_datetime(end_date)
    df = df[(df["date"] >= s) & (df["date"] <= e)]
    return DMRS.triple_sorted_returns(df)
@app.callback(
    Output("figure-2-container", "children"),
    Input("figure-2-dropdown", "value"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)
def update_cp_table(selected_key, start_date, end_date):
    tables = triple_tables_for_range(files["Port_Annual"], start_date, end_date)
    df = tables.get(selected_key)
    if df is None or df.empty:
        return html.Div("No data for this selection/date range.", style={"padding":"12px"})
    factor = selected_key.split("x")[0].strip()
    return custom_figure_2_table(df, factor_label=factor)

def triple_regression_for_range(port_annual, cp, start_date, end_date):
    """Filter by date range, then run triple_sorted_regression."""
    if start_date is not None and end_date is not None:
        s = pd.to_datetime(start_date)
        e = pd.to_datetime(end_date)
        port_annual = port_annual[(port_annual["date"] >= s) & (port_annual["date"] <= e)]
        cp = cp[(cp["date"] >= s) & (cp["date"] <= e)]
    return DMRS.triple_sorted_regression(port_annual, cp)
@app.callback(
    Output("figure-3-container", "children"),
    Input("figure-3-dropdown", "value"),
    Input("date-range-picker", "start_date"),
    Input("date-range-picker", "end_date")
)

def update_cp_table_3(selected_key, start_date, end_date):
    alpha_tables, beta_tables = triple_regression_for_range(
        files["Port_Annual"], files["CP_Returns"], start_date, end_date
    )

    alpha_df = alpha_tables.get(selected_key)
    beta_df  = beta_tables.get(selected_key)

    if alpha_df is None and beta_df is None:
        return html.Div("No data for this selection / date range.", style={"padding": "12px"})

    return html.Div([
        html.H4("Alpha Table (α and t-stats)", style={"marginTop": "20px"}),
        custom_figure_3_table(alpha_df, f"α: {selected_key}") if alpha_df is not None
            else html.Div("No alpha rows in range.", style={"color":"#777"}),
        html.H4("Beta Table (β and t-stats)", style={"marginTop": "40px"}),
        custom_figure_3_table(beta_df, f"β: {selected_key}") if beta_df is not None
            else html.Div("No beta rows in range.", style={"color":"#777"}),
    ])


if __name__ == "__main__":
    app.run(debug=True)
