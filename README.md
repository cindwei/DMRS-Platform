# DMRS-Front-End
## To Run Code With Unique Inputs:
In **app.py**, change the **dropbox_links** variable under **# LOAD DATA** to a list of links to your files. Make sure the URLs end in "dl=1" and not "dl=0." These should be five links in the following order:  <br>

e.x.  <br>
dropbox_links=[  <br>
    "https://www.dropbox.com...&dl=1",  **#CP Returns** <br>
    "https://www.dropbox.com...&dl=1", **#Portfolio Annual**  <br>
    "https://www.dropbox.com...&dl=1", **#Hedge Returns**  <br>
    "https://www.dropbox.com...&dl=1", **#Hedge Ratios**  <br>
    "https://www.dropbox.com...&dl=1", **#CEP Returns**  <br>
    https://www.dropbox.com...&dl=1" **#RF Monthly**  <br>
]

## Input File Requirements:
### 1: Characteristic Portfolio Returns
Monthly excess CP returns. **This must include a "MKT" column.** <br>
**3 column CSV file:** <br>
**"date"** in year-month-day format (e.x. 1952-07-31) <br>
**"char"** specifying which characteristic's portfolio return you are describing. (e.x. MKT) <br>
**"exret"** returns in excess of the risk-free rate in decimal format. (e.x. 0.02294)

### 2: Portfolio Annual
Monthly excess returns of portfolios specified by two characteristic levels and their loading. <br>
**8 column CSV file:** <br>
**"date"** in year-month-day format (e.x. 1952-07-31) <br>
**"char1"** specifying the first characteristic of the portfolio's return you are describing.(e.x. INV) <br>
**"char2"** specifying the second characteristic of the portfolio's return you are describing.(e.x. ME) <br>
**"loading** specifying the characteristic of the loading you are sorting on. (e.x. MKT) <br>
**"char1_port"** numerical level of the first characteristic (e.x. 1, 2, or 3) <br>
**"char2_port"** numerical level of the first characteristic (e.x. 1, 2, or 3) <br>
**"load_port"** numerical level of the loading (e.x. 1, 2, or 3) <br>
**"exret"** returns in excess of the risk-free rate in decimal format. (e.x. 0.02294) 

### 3: Hedge Returns 
Same as **Characteristic Portfolio Returns**, with the hedge portfolios. <br>

### 4: Hedge Ratios
Annual Hedge Ratios.  <br>
**4 column CSV file:** <br>
**"ranktime"** specifying the year (e.x. 1952) <br>
**"cep_char"** specifying the Characteristic Efficient Portfolio characteristic. (e.x. INV) <br>
**"hedge_char"** specifying the Hedge characteristic. (e.x. BEME) <br>
**"hedge_ratio"** the numerical hedge ratio. (e.x. 0.0762294) <br>

### 5: Characteristic Efficient Portfolio Returns
Same as **Characteristic Portfolio Returns**, with the Characteristic Efficient portfolios. <br>

### 6: Risk Free Rate
Monthly risk free rate.  <br>
**2 column CSV file:**  <br>
**"date"** in year-month-day format (e.x. 1952-07-31) <br>
**"RF"** risk free rate in decimal format. (e.x. 0.02294) <br>

## Outputs:
### Characteristic Efficient Portfolio 
Cumulative returns of the CPs  <br>
Cumulative returns of the CEPs <br>
Cumulative returns of the EW Portfolios <br>
Cumulative returns of the optimal portfolios <br>
CEP sharpe ratios comparison 

### Hedge Portfolio
Time series regressions of hedge portfolios  <br>
Hedge ratios time series  <br>
Cumulative returns of the Hedge Portfolios

### Portfolio Sorts
Average monthly excess returns for the triple-sorted portfolio <br>
Alphas and loadings for the tripple-sorted portfolios 
