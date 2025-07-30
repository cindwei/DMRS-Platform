from dash import Dash, html, dcc, Input, Output
import plotly.graph_objects as go
import pandas as pd
import requests
from io import BytesIO
import import_ipynb
import DMRS 

# === Load Data ===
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
unique_char1,unique_char2,loadings=files["Port_Annual"]["char1"].unique(),files["Port_Annual"]["char2"].unique(),list(files["Port_Annual"]["loading"].unique())
char_combos=[]
for c in unique_char1:
    for c2 in unique_char2:
        char_combos.append((c,c2))
available_hedge_chars = ["h_" + char for char in files["Hedge_Returns"]["char"].unique()]
###non slider stuff
# dates = pd.date_range(
#     start=files["CP_Returns"]["date"].min(),
#     end=files["CP_Returns"]["date"].max(),
#     freq="MS"  # Monthly Start frequency
# )
# date_to_pos = {date: int(date.timestamp()) for date in dates}
# pos_to_date = {v: k for k, v in date_to_pos.items()}
# date_positions = list(date_to_pos.values())
# marks = {
#     pos: {'label': date.strftime("%Y-%m"), 'style': {'transform': 'rotate(45deg)', 'fontSize': '10px'}}
#     for date, pos in date_to_pos.items()
# }
# Generate timestamps and marks
dates = pd.date_range(
    start=files["CP_Returns"]["date"].min(),
    end=files["CP_Returns"]["date"].max(),
    freq="MS"
)
date_to_pos = {date: int(date.timestamp()) for date in dates}
pos_to_date = {v: k for k, v in date_to_pos.items()}
date_positions = list(date_to_pos.values())
marks = {
    pos: {
        "label": date.strftime("%Y-%m"),
        "style": {"transform": "rotate(45deg)", "fontSize": "10px"}
    }
    for i, (date, pos) in enumerate(date_to_pos.items())
    if i % 12 == 0  # only every 10th label
}
# === Build Static Figures ===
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

# print(files["Hedge Returns"].head())
add_fig("Cumulative Characteristic Portfolio Returns", DMRS.plot_cumulative_cp_returns, files["CP_Returns"], files["RF_Monthly"])
# add_fig("Time Series Regression of Hedge Portfolios", DMRS.generate_table4, files["Hedge_Returns"], files["CP_Returns"])
add_fig("Hedge Ratio Time Series", DMRS.build_figure_2, files["Hedge_Ratios"])
add_fig("Cumulative Characteristic Efficient Portfolio Returns", DMRS.plot_cumulative_cep_returns, files["CEP_Returns"], files["RF_Monthly"])
add_fig("Characteristic Efficient Portfolio Sharpe Ratio Comparison", DMRS.analyze_and_plot_cps_stacked, files["Hedge_Returns"], files["CP_Returns"])
add_fig("Cumulative Characteristic Portfolios Versus Characteristic Efficient Portfolios", DMRS.plot_avg_cumulative_cp_cep, files["CP_Returns"], files["CEP_Returns"], files["RF_Monthly"])
add_fig("Cumulative Hedge Portfolio Returns",DMRS.plot_cumulative_hedge_returns,files["Hedge_Returns"],files["RF_Monthly"])
add_fig("Optimal Cumulative Characteristic Portfolios Versus Optimal Characteristic Efficient Portfolios", DMRS.plot_optimal_cumulative_cp_cep, files["CP_Returns"], files["CEP_Returns"], files["RF_Monthly"])

figure_2 = DMRS.triple_sorted_returns(files["Port_Annual"])
figure_3 = DMRS.triple_sorted_regression(files["Port_Annual"], files["CP_Returns"])

# === Helper Functions ===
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
    ###round
    df_display.iloc[:, 1:] = df_display.iloc[:, 1:].applymap(lambda x: f"{x:.2f}" if isinstance(x, (float, int)) else x)
    body_rows = []
    for i in range(df_display.shape[0]):
        row_style = {"backgroundColor": "#F9F9F9" if i % 2 else "white", "fontSize": "13px", "padding": "6px", "textAlign": "left"}
        if str(df_display.iloc[i, 0]).strip() == "Avg.":
            row_style.update({"backgroundColor": "#EFEFEF", "fontWeight": "bold"})
        row = html.Tr([html.Td(df_display.iloc[i][col], style=row_style) for col in columns])
        body_rows.append(row)

    return html.Table([header_row1, header_row2] + body_rows, style={"width": "100%", "borderCollapse": "collapse", "marginBottom": "30px", "boxShadow": "0 2px 6px rgba(0,0,0,0.05)"})

def custom_figure_3_table(df, title):
    columns = df.columns

    header_row1 = html.Tr([
        html.Th("Char-Portfolio", colSpan=2, style={"textAlign": "center", "backgroundColor": "#DDEEFF", "fontWeight": "bold", "fontSize": "15px", "padding": "8px"}),
        html.Th(title, colSpan=len(columns) - 2, style={"textAlign": "center", "backgroundColor": "#DDEEFF", "fontWeight": "bold", "fontSize": "15px", "padding": "8px"})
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
        row = html.Tr([
            html.Td(html.Div(children=[html.Span(str(df_display.iloc[i][col]).replace("<br>", "\n"))]), style=row_style) for col in columns
        ])
        body_rows.append(row)

    return html.Table([header_row1, header_row2] + body_rows, style={"width": "100%", "borderCollapse": "collapse", "marginBottom": "30px", "boxShadow": "0 2px 6px rgba(0,0,0,0.05)"})

# === Layout ===
app = Dash(__name__)
app.title = "The Cross Section of Risk and Returns Dashboard"

app.layout = html.Div([
    html.H1("The Cross Section of Risk and Returns Dashboard", style={"textAlign": "center", "padding": "20px"}),
    html.Label("Select Date Range for All Figures:"),
    html.Div([
        html.Label("Start Date (YYYY-MM-DD):"),
        html.Div([
            html.Label("Select Date Range:"),
            dcc.RangeSlider(
                id="date-range-slider",
                min=min(date_positions),
                max=max(date_positions),
                value=[min(date_positions), max(date_positions)],
                step=None,  # ensures slider only lands on valid positions
                marks=marks,
                tooltip={"placement": "bottom", "always_visible": False},
                allowCross=False
            ),
            html.Div(id="date-range-display", style={"marginTop": "10px", "fontWeight": "bold"})
        ], style={"padding": "20px", "maxWidth": "1000px"})
        ]),
    #     dcc.Input(id="start-date-input", type="text", value="1963-07-01", style={"marginRight": "10px"}),

    #     html.Label("End Date (YYYY-MM-DD):"),
    #     dcc.Input(id="end-date-input", type="text", value="2023-12-01"),

    #     html.Div(id="date-range-display", style={"marginTop": "10px", "fontWeight": "bold"})
    # ], style={"padding": "20px"}),
    # html.Div(id="date-range-display", style={"marginTop": "10px", "fontWeight": "bold"}),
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

            # Regression table figure (full width)
            html.Div([
                dcc.Graph(id="regression-table-graph", config={"responsive": True}, style={"width": "100%", "height": "500px"})
            ], className="card", style={"padding": "20px"}),

            # Scrollable strip of hedge time series plots
            html.Div([
                html.Div([
                    dcc.Graph(
                        figure=fig,
                        config={"responsive": True},
                        style={"height": "500px", "width": "100%"}
                    )
                ], className="card", style={
                    "display": "inline-block",
                    "verticalAlign": "top",
                    "minWidth": "600px",
                    "maxWidth": "700px",
                    "marginRight": "20px"
                })
                for title, fig in figures_dict.items()
                if title.startswith("Hedge Ratio Time Series")
            ], style={
                "whiteSpace": "nowrap",
                "overflowX": "auto",
                "padding": "20px",
                "width": "100%"
            }),

            html.Div([
                dcc.Graph(
                    figure=figures_dict["Cumulative Hedge Portfolio Returns"],
                    config={"responsive":True},
                    style={"height":"500px","width":"100%"}
                )
            ], className="card",style={"padding":"20px"})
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

# === Callbacks ===
@app.callback(
    Output("date-range-display", "children"),
    Input("date-range-slider", "value")
)
def display_selected_dates(timestamp_range):
    start, end = pd.to_datetime(timestamp_range[0], unit="s"), pd.to_datetime(timestamp_range[1], unit="s")
    return f"Selected Date Range: {start.strftime('%b %Y')} to {end.strftime('%b %Y')}"

# @app.callback(
#     Output("date-range-display", "children"),
#     Input("start-date-input", "value"),
#     Input("end-date-input", "value")
# )
# def display_selected_dates(start_str, end_str):
#     # Basic YYYY-MM-DD regex pattern
#     date_pattern = r"^\d{4}-\d{2}-\d{2}$"

#     if not (start_str and end_str):
#         return "Please enter start and end dates."

#     if not (re.match(date_pattern, start_str) and re.match(date_pattern, end_str)):
#         return ""  # Don't show error while user is typing

#     try:
#         start = pd.to_datetime(start_str)
#         end = pd.to_datetime(end_str)
#         return f"Selected Date Range: {start.strftime('%b %Y')} to {end.strftime('%b %Y')}"
#     except Exception:
#         return "Please enter valid dates in YYYY-MM-DD format."
    
# @app.callback(
#     Output("cp-vs-cep-graph", "figure"),
#     Input("start-date-input", "value"),
#     Input("end-date-input", "value")
# )
# def update_cp_vs_cep(start_str, end_str):
#     try:
#         start = pd.to_datetime(start_str)
#         end = pd.to_datetime(end_str)

#         df_cp = files["CP_Returns"]
#         df_cep = files["CEP_Returns"]
#         df_rf = files["RF_Monthly"]

#         return DMRS.plot_avg_cumulative_cp_cep(
#             df_cp[(df_cp["date"] >= start) & (df_cp["date"] <= end)],
#             df_cep[(df_cep["date"] >= start) & (df_cep["date"] <= end)],
#             df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
#         )
#     except Exception:
#         return go.Figure().add_annotation(
#             text="Invalid date range input. Please use format YYYY-MM-DD.",
#             x=0.5, y=0.5, showarrow=False, font=dict(size=16)
#         )

# @app.callback(
#     Output("cp-cumulative-graph", "figure"),
#     Input("start-date-input", "value"),
#     Input("end-date-input", "value")
# )
# def update_cp_returns(start_str, end_str):
#     try:
#         start = pd.to_datetime(start_str)
#         end = pd.to_datetime(end_str)
#         df_cp = files["CP_Returns"]
#         df_rf = files["RF_Monthly"]
#         return DMRS.plot_cumulative_cp_returns(
#             df_cp[(df_cp["date"] >= start) & (df_cp["date"] <= end)],
#             df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
#         )
#     except Exception:
#         return go.Figure().add_annotation(
#             text="Invalid date input. Please use format YYYY-MM-DD.",
#             x=0.5, y=0.5, showarrow=False, font=dict(size=16)
#         )

# @app.callback(
#     Output("cep-cumulative-graph", "figure"),
#     Input("start-date-input", "value"),
#     Input("end-date-input", "value")
# )
# def update_cep_returns(start_str, end_str):
#     try:
#         start = pd.to_datetime(start_str)
#         end = pd.to_datetime(end_str)
#         df_cep = files["CEP_Returns"]
#         df_rf = files["RF_Monthly"]
#         return DMRS.plot_cumulative_cep_returns(
#             df_cep[(df_cep["date"] >= start) & (df_cep["date"] <= end)],
#             df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
#         )
#     except Exception:
#         return go.Figure().add_annotation(
#             text="Invalid date input. Please use format YYYY-MM-DD.",
#             x=0.5, y=0.5, showarrow=False, font=dict(size=16)
#         )

# @app.callback(
#     Output("cep-sr-comparison-graph", "figure"),
#     Input("start-date-input", "value"),
#     Input("end-date-input", "value")
# )
# def update_cep_sr(start_str, end_str):
#     try:
#         start = pd.to_datetime(start_str)
#         end = pd.to_datetime(end_str)
#         df_cp = files["CP_Returns"]
#         df_hedge = files["Hedge_Returns"]
#         return DMRS.analyze_and_plot_cps_stacked(
#             df_hedge[(df_hedge["date"] >= start) & (df_hedge["date"] <= end)],
#             df_cp[(df_cp["date"] >= start) & (df_cp["date"] <= end)]
#         )
#     except Exception:
#         return go.Figure().add_annotation(
#             text="Invalid date input. Please use format YYYY-MM-DD.",
#             x=0.5, y=0.5, showarrow=False, font=dict(size=16)
#         )

@app.callback(
    Output("cp-vs-cep-graph", "figure"),
    Input("date-range-slider", "value")
)
def update_cp_vs_cep(timestamp_range):
    start, end = pd.to_datetime(timestamp_range[0], unit="s"), pd.to_datetime(timestamp_range[1], unit="s")

    df_cp = files["CP_Returns"]
    df_cep = files["CEP_Returns"]
    df_rf = files["RF_Monthly"]

    return DMRS.plot_avg_cumulative_cp_cep(
        df_cp[(df_cp["date"] >= start) & (df_cp["date"] <= end)],
        df_cep[(df_cep["date"] >= start) & (df_cep["date"] <= end)],
        df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
    )

@app.callback(
    Output("optimal-cp-vs-cep-graph", "figure"),
    Input("date-range-slider", "value")
)
def update_cp_vs_cep(timestamp_range):
    start, end = pd.to_datetime(timestamp_range[0], unit="s"), pd.to_datetime(timestamp_range[1], unit="s")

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
    Input("date-range-slider", "value")
)
def update_cp_returns(timestamp_range):
    start, end = pd.to_datetime(timestamp_range[0], unit="s"), pd.to_datetime(timestamp_range[1], unit="s")
    df_cp = files["CP_Returns"]
    df_rf = files["RF_Monthly"]
    return DMRS.plot_cumulative_cp_returns(
        df_cp[(df_cp["date"] >= start) & (df_cp["date"] <= end)],
        df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
    )


@app.callback(
    Output("cep-cumulative-graph", "figure"),
    Input("date-range-slider", "value")
)
def update_cep_returns(timestamp_range):
    start, end = pd.to_datetime(timestamp_range[0], unit="s"), pd.to_datetime(timestamp_range[1], unit="s")
    df_cep = files["CEP_Returns"]
    df_rf = files["RF_Monthly"]
    return DMRS.plot_cumulative_cep_returns(
        df_cep[(df_cep["date"] >= start) & (df_cep["date"] <= end)],
        df_rf[(df_rf["date"] >= start) & (df_rf["date"] <= end)]
    )




@app.callback(
    Output("cep-sr-comparison-graph", "figure"),
    Input("date-range-slider", "value")
)
def update_cep_sr(timestamp_range):
    start, end = pd.to_datetime(timestamp_range[0], unit="s"), pd.to_datetime(timestamp_range[1], unit="s")
    df_cp = files["CP_Returns"]
    df_hedge = files["Hedge_Returns"]
    return DMRS.analyze_and_plot_cps_stacked(
        df_hedge[(df_hedge["date"] >= start) & (df_hedge["date"] <= end)],
        df_cp[(df_cp["date"] >= start) & (df_cp["date"] <= end)]
    )



# @app.callback(Output("figure-2-container", "children"), Input("figure-2-dropdown", "value"))
# def update_cp_table(selected_key):
#     table_df = figure_2[selected_key]
#     factor = selected_key.split("x")[0]
#     return custom_figure_2_table(table_df, factor_label=factor)

# @app.callback(Output("figure-3-container", "children"), Input("figure-3-dropdown", "value"))
# # def update_cp_table_3(selected_key):
# #     table_df = figure_3[selected_key]
# #     return custom_figure_3_table(table_df, f"α and β with t-stats: {selected_key}")
# def update_cp_table_3(selected_key):
#     alpha_df, beta_df = figure_3[0][selected_key], figure_3[1][selected_key]
#     return html.Div([
#         html.H4("Alpha Table (α and t-stats)", style={"marginTop": "20px"}),
#         custom_figure_3_table(alpha_df, f"α: {selected_key}"),
#         html.H4("Beta Table (β and t-stats)", style={"marginTop": "40px"}),
#         custom_figure_3_table(beta_df, f"β: {selected_key}")
#     ])

@app.callback(
    Output("regression-table-graph", "figure"),
    Input("char-dropdown", "value")
)
def update_table(selected_chars):
    if not selected_chars:
        return DMRS.generate_table4(
        hedge_df=files["Hedge_Returns"],
        cp_df=files["CP_Returns"],
        EW_portfolio=None
    )
    
    return DMRS.generate_table4(
        hedge_df=files["Hedge_Returns"],
        cp_df=files["CP_Returns"],
        EW_portfolio=selected_chars
    )

if __name__ == "__main__":
    app.run(debug=True)
