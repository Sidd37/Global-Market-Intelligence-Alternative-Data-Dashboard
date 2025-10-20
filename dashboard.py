"""
Simple, Reliable Dashboard - Guaranteed to Work
"""

import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Initialize Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Global Market Intelligence Dashboard"

# Generate simple sample data
def create_sample_data():
    """Create simple sample data with realistic risk-return variation."""
    print("📊 Creating sample data...")
    
    # Create date range
    dates = pd.date_range('2020-01-01', '2024-12-31', freq='D')
    business_days = pd.bdate_range('2020-01-01', '2024-12-31')
    
    # Sample tickers with different risk profiles
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'TSLA', 'NFLX', 'ADBE', 'CRM']
    sectors = ['Technology', 'Healthcare', 'Financial', 'Consumer', 'Energy']
    
    # Define different risk-return profiles for each ticker
    ticker_profiles = {
        'AAPL': {'base_return': 0.0008, 'volatility': 0.015, 'sector': 'Technology'},
        'MSFT': {'base_return': 0.0007, 'volatility': 0.014, 'sector': 'Technology'},
        'GOOGL': {'base_return': 0.0009, 'volatility': 0.018, 'sector': 'Technology'},
        'AMZN': {'base_return': 0.0006, 'volatility': 0.020, 'sector': 'Consumer'},
        'META': {'base_return': 0.0010, 'volatility': 0.022, 'sector': 'Technology'},
        'NVDA': {'base_return': 0.0012, 'volatility': 0.025, 'sector': 'Technology'},
        'TSLA': {'base_return': 0.0015, 'volatility': 0.030, 'sector': 'Consumer'},
        'NFLX': {'base_return': 0.0005, 'volatility': 0.019, 'sector': 'Consumer'},
        'ADBE': {'base_return': 0.0008, 'volatility': 0.016, 'sector': 'Technology'},
        'CRM': {'base_return': 0.0007, 'volatility': 0.017, 'sector': 'Technology'}
    }
    
    # Generate stock data
    stock_data = []
    for ticker in tickers:
        np.random.seed(hash(ticker) % 2**32)
        profile = ticker_profiles[ticker]
        
        # Generate prices with ticker-specific characteristics
        initial_price = np.random.uniform(50, 500)
        returns = np.random.normal(profile['base_return'], profile['volatility'], len(business_days))
        prices = [initial_price]
        
        for ret in returns[1:]:
            prices.append(prices[-1] * np.exp(ret))
        
        for i, (date, close_price) in enumerate(zip(business_days, prices)):
            stock_data.append({
                'Date': date,
                'Ticker': ticker,
                'Sector': profile['sector'],
                'Close': round(close_price, 2),
                'Volume': np.random.randint(100000, 10000000),
                'Daily_Return': returns[i]
            })
    
    df = pd.DataFrame(stock_data)
    
    # Calculate cumulative returns and volatility with proper grouping
    df['Cumulative_Return'] = df.groupby('Ticker')['Daily_Return'].transform(
        lambda x: (1 + x.fillna(0)).cumprod() - 1
    )
    df['Volatility_20d'] = df.groupby('Ticker')['Daily_Return'].transform(
        lambda x: x.rolling(window=20, min_periods=1).std() * np.sqrt(252)
    )
    
    # Ensure we have proper variation in the final values
    df['Volatility_20d'] = df['Volatility_20d'].fillna(df.groupby('Ticker')['Volatility_20d'].transform('mean'))
    
    print(f"✅ Created {len(df):,} stock records")
    return df

# Create data
stock_data = create_sample_data()

# App layout
app.layout = dbc.Container([
    # Header
    dbc.Navbar(
        dbc.Container([
            html.H2("🌍 Global Market Intelligence Dashboard", className="text-white mb-0")
        ], fluid=True),
        color="dark",
        dark=True,
        className="mb-4"
    ),
    
    # Main content
    dbc.Row([
        # Filters
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Filters", className="card-title"),
                    
                    # Ticker Filter
                    dbc.Label("Select Assets", className="fw-bold"),
                    dcc.Dropdown(
                        id='ticker-filter',
                        options=[{'label': ticker, 'value': ticker} for ticker in stock_data['Ticker'].unique()],
                        value=['AAPL', 'MSFT'],
                        multi=True,
                        className="mb-3"
                    ),
                    
                    # Date Range
                    dbc.Label("Date Range", className="fw-bold"),
                    dcc.DatePickerRange(
                        id='date-picker-range',
                        start_date=datetime.now() - timedelta(days=365),
                        end_date=datetime.now(),
                        display_format='YYYY-MM-DD',
                        className="mb-3"
                    ),
                    
                    # Update Button
                    dbc.Button("Update Dashboard", id="update-button", color="primary", className="w-100", n_clicks=0)
                ])
            ])
        ], width=3),
        
        # Charts
        dbc.Col([
            # KPI Cards
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.Div([
                                html.I(className="fas fa-chart-line fa-2x text-primary mb-2"),
                                html.H4(id="total-return", className="text-primary mb-1"),
                                html.P("Total Return", className="text-muted mb-0")
                            ], className="text-center")
                        ])
                    ])
                ], width=3),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.Div([
                                html.I(className="fas fa-shield-alt fa-2x text-success mb-2"),
                                html.H4(id="volatility", className="text-success mb-1"),
                                html.P("Volatility", className="text-muted mb-0")
                            ], className="text-center")
                        ])
                    ])
                ], width=3),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.Div([
                                html.I(className="fas fa-percentage fa-2x text-warning mb-2"),
                                html.H4(id="sharpe-ratio", className="text-warning mb-1"),
                                html.P("Sharpe Ratio", className="text-muted mb-0")
                            ], className="text-center")
                        ])
                    ])
                ], width=3),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.Div([
                                html.I(className="fas fa-exclamation-triangle fa-2x text-danger mb-2"),
                                html.H4(id="max-drawdown", className="text-danger mb-1"),
                                html.P("Max Drawdown", className="text-muted mb-0")
                            ], className="text-center")
                        ])
                    ])
                ], width=3)
            ], className="mb-4"),
            
            # Charts
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.H5("📈 Price Performance", className="mb-0")
                        ]),
                        dbc.CardBody([
                            dcc.Graph(id="price-chart", style={'height': '400px'})
                        ])
                    ])
                ], width=8),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.H5("📊 Sector Performance", className="mb-0")
                        ]),
                        dbc.CardBody([
                            dcc.Graph(id="sector-chart", style={'height': '400px'})
                        ])
                    ])
                ], width=4)
            ], className="mb-4"),
            
            # Risk Chart
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.H5("⚖️ Risk vs Return", className="mb-0")
                        ]),
                        dbc.CardBody([
                            dcc.Graph(id="risk-chart", style={'height': '400px'})
                        ])
                    ])
                ], width=12)
            ])
        ], width=9)
    ])
], fluid=True)

# Callbacks
@app.callback(
    [Output('total-return', 'children'),
     Output('volatility', 'children'),
     Output('sharpe-ratio', 'children'),
     Output('max-drawdown', 'children')],
    [Input('ticker-filter', 'value'),
     Input('update-button', 'n_clicks')]
)
def update_kpi_cards(selected_tickers, n_clicks):
    """Update KPI cards."""
    if not selected_tickers:
        return "N/A", "N/A", "N/A", "N/A"
    
    filtered_data = stock_data[stock_data['Ticker'].isin(selected_tickers)]
    if filtered_data.empty:
        return "N/A", "N/A", "N/A", "N/A"
    
    latest_data = filtered_data.groupby('Ticker').last()
    
    total_return = latest_data['Cumulative_Return'].mean() * 100
    volatility = latest_data['Volatility_20d'].mean() * 100
    sharpe_ratio = (latest_data['Cumulative_Return'].mean() - 0.02) / latest_data['Volatility_20d'].mean()
    max_drawdown = latest_data['Cumulative_Return'].min() * 100
    
    return (f"{total_return:.1f}%", f"{volatility:.1f}%", 
            f"{sharpe_ratio:.2f}", f"{max_drawdown:.1f}%")

@app.callback(
    Output('price-chart', 'figure'),
    [Input('ticker-filter', 'value'),
     Input('update-button', 'n_clicks')]
)
def update_price_chart(selected_tickers, n_clicks):
    """Update price chart."""
    if not selected_tickers:
        return go.Figure().add_annotation(text="No data selected", 
                                        xref="paper", yref="paper", 
                                        x=0.5, y=0.5, showarrow=False)
    
    filtered_data = stock_data[stock_data['Ticker'].isin(selected_tickers)]
    if filtered_data.empty:
        return go.Figure().add_annotation(text="No data available", 
                                        xref="paper", yref="paper", 
                                        x=0.5, y=0.5, showarrow=False)
    
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set3
    for i, ticker in enumerate(selected_tickers):
        ticker_data = filtered_data[filtered_data['Ticker'] == ticker].sort_values('Date')
        
        fig.add_trace(go.Scatter(
            x=ticker_data['Date'],
            y=ticker_data['Close'],
            mode='lines',
            name=ticker,
            line=dict(color=colors[i % len(colors)], width=2)
        ))
    
    fig.update_layout(
        title="Stock Price Performance",
        xaxis_title="Date",
        yaxis_title="Price ($)",
        height=400
    )
    
    return fig

@app.callback(
    Output('sector-chart', 'figure'),
    [Input('ticker-filter', 'value'),
     Input('update-button', 'n_clicks')]
)
def update_sector_chart(selected_tickers, n_clicks):
    """Update sector performance chart."""
    if not selected_tickers:
        return go.Figure().add_annotation(text="No data selected", 
                                        xref="paper", yref="paper", 
                                        x=0.5, y=0.5, showarrow=False)
    
    filtered_data = stock_data[stock_data['Ticker'].isin(selected_tickers)]
    if filtered_data.empty:
        return go.Figure().add_annotation(text="No data available", 
                                        xref="paper", yref="paper", 
                                        x=0.5, y=0.5, showarrow=False)
    
    sector_performance = filtered_data.groupby('Sector')['Cumulative_Return'].last().sort_values(ascending=True)
    
    colors = ['red' if x < 0 else 'green' for x in sector_performance.values]
    
    fig = go.Figure(data=go.Bar(
        y=sector_performance.index,
        x=sector_performance.values * 100,
        orientation='h',
        marker_color=colors,
        text=[f'{x:.1f}%' for x in sector_performance.values * 100],
        textposition='auto'
    ))
    
    fig.update_layout(
        title="Sector Performance",
        xaxis_title="Return (%)",
        yaxis_title="Sector",
        height=400
    )
    
    return fig

@app.callback(
    Output('risk-chart', 'figure'),
    [Input('ticker-filter', 'value')]
)
def update_risk_chart(selected_tickers):
    """Update risk metrics chart."""
    if not selected_tickers:
        return go.Figure().add_annotation(text="No data selected", 
                                        xref="paper", yref="paper", 
                                        x=0.5, y=0.5, showarrow=False)
    
    filtered_data = stock_data[stock_data['Ticker'].isin(selected_tickers)]
    if filtered_data.empty:
        return go.Figure().add_annotation(text="No data available", 
                                        xref="paper", yref="paper", 
                                        x=0.5, y=0.5, showarrow=False)
    
    # Get the latest data for each ticker and reset index
    latest_data = filtered_data.groupby('Ticker').last().reset_index()
    
    # Ensure we have valid data
    if latest_data.empty or latest_data['Volatility_20d'].isna().all():
        return go.Figure().add_annotation(text="No valid risk data available", 
                                        xref="paper", yref="paper", 
                                        x=0.5, y=0.5, showarrow=False)
    
    # Remove any rows with NaN values
    latest_data = latest_data.dropna(subset=['Volatility_20d', 'Cumulative_Return'])
    
    if latest_data.empty:
        return go.Figure().add_annotation(text="No valid data after cleaning", 
                                        xref="paper", yref="paper", 
                                        x=0.5, y=0.5, showarrow=False)
    
    fig = go.Figure()
    
    # Create scatter plot with proper data
    fig.add_trace(go.Scatter(
        x=latest_data['Volatility_20d'] * 100,
        y=latest_data['Cumulative_Return'] * 100,
        mode='markers+text',
        text=latest_data['Ticker'],
        textposition="top center",
        marker=dict(
            size=20,
            color=latest_data['Cumulative_Return'] * 100,
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title="Return (%)"),
            line=dict(width=2, color='white'),
            opacity=0.8
        ),
        hovertemplate='<b>%{text}</b><br>' +
                     'Volatility: %{x:.1f}%<br>' +
                     'Return: %{y:.1f}%<br>' +
                     '<extra></extra>'
    ))
    
    # Add trend line if we have enough points
    if len(latest_data) > 2:
        # Calculate trend line
        x_vals = latest_data['Volatility_20d'] * 100
        y_vals = latest_data['Cumulative_Return'] * 100
        z = np.polyfit(x_vals, y_vals, 1)
        p = np.poly1d(z)
        
        fig.add_trace(go.Scatter(
            x=x_vals,
            y=p(x_vals),
            mode='lines',
            name='Trend Line',
            line=dict(dash='dash', color='gray', width=2),
            showlegend=True
        ))
    
    fig.update_layout(
        title="Risk vs Return Analysis",
        xaxis_title="Volatility (%)",
        yaxis_title="Return (%)",
        height=400,
        showlegend=True,
        hovermode='closest'
    )
    
    return fig

def main():
    """Main function."""
    print("🌍 Global Market Intelligence Dashboard")
    print("🚀 Starting Simple Dashboard...")
    print("=" * 50)
    print("✅ Dashboard ready!")
    print("🌐 Access at: http://localhost:8050")
    print("=" * 50)
    
    app.run(debug=False, host='127.0.0.1', port=8050)

if __name__ == "__main__":
    main()
