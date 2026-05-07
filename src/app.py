import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import dash
from dash import dcc, html, Input, Output
import plotly.express as px
from generate_data import generate_database
from queries import monthly_revenue, revenue_by_category, revenue_by_region, customer_segments, top_products, kpi_summary

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'ecommerce.db')
if not os.path.exists(DB_PATH):
    generate_database(DB_PATH)

COLOURS = ['#2563EB','#16A34A','#DC2626','#D97706','#7C3AED','#0891B2','#BE185D','#65A30D']
BG, CARD_BG, TEXT, MUTED, ACCENT = '#0F172A', '#1E293B', '#F1F5F9', '#94A3B8', '#2563EB'
CARD = {'backgroundColor': CARD_BG, 'borderRadius': '12px', 'padding': '20px', 'margin': '8px', 'flex': '1', 'boxShadow': '0 4px 6px rgba(0,0,0,0.3)'}

app = dash.Dash(__name__, title='E-commerce Analytics Dashboard')
app.layout = html.Div(style={'backgroundColor': BG, 'minHeight': '100vh', 'fontFamily': 'Inter,sans-serif', 'color': TEXT, 'padding': '24px'}, children=[
    html.Div([html.H1('E-commerce Analytics Dashboard', style={'margin': '0', 'fontSize': '28px', 'fontWeight': '700'}), html.P('Interactive sales, product and customer insights | 2023-2025', style={'color': MUTED, 'fontSize': '14px'})], style={'marginBottom': '24px'}),
    html.Div(id='kpi-cards', style={'display': 'flex', 'flexWrap': 'wrap', 'marginBottom': '24px'}),
    html.Div([html.Label('Metric', style={'color': MUTED, 'fontSize': '12px'}), dcc.Dropdown(id='metric', options=[{'label': 'Revenue', 'value': 'revenue'}, {'label': 'Profit', 'value': 'profit'}, {'label': 'Orders', 'value': 'orders'}], value='revenue', clearable=False)], style={'width': '200px', 'marginBottom': '16px'}),
    html.Div([html.Div([dcc.Graph(id='monthly-trend')], style={**CARD, 'flex': '2'}), html.Div([dcc.Graph(id='category-chart')], style={**CARD, 'flex': '1'})], style={'display': 'flex', 'marginBottom': '16px'}),
    html.Div([html.Div([dcc.Graph(id='region-chart')], style=CARD), html.Div([dcc.Graph(id='segment-chart')], style=CARD)], style={'display': 'flex', 'marginBottom': '16px'}),
    html.Div([html.Div([dcc.Graph(id='top-products')], style=CARD)], style={'marginBottom': '16px'}),
    html.P('Data: synthetic e-commerce dataset | Built with Plotly Dash', style={'textAlign': 'center', 'color': MUTED, 'fontSize': '12px'}),
])

def _L(fig, title=''):
    fig.update_layout(title=dict(text=title, font=dict(color=TEXT, size=14)), paper_bgcolor=CARD_BG, plot_bgcolor=CARD_BG, font=dict(color=TEXT, size=12), margin=dict(l=40,r=20,t=40,b=40), legend=dict(bgcolor=CARD_BG))
    fig.update_xaxes(gridcolor='#334155', zerolinecolor='#334155')
    fig.update_yaxes(gridcolor='#334155', zerolinecolor='#334155')
    return fig

COL = {'revenue': 'total_revenue', 'profit': 'total_profit', 'orders': 'order_count'}

@app.callback(Output('kpi-cards','children'), Input('metric','value'))
def kpis(_):
    k = kpi_summary(DB_PATH)
    data = [
        ('Total Revenue',      f"${k['total_revenue']:,.2f}",   '#16A34A'),
        ('Total Profit',       f"${k['total_profit']:,.2f}",    '#2563EB'),
        ('Total Orders',       f"{k['total_orders']:,}",        '#D97706'),
        ('Unique Customers',   f"{k['unique_customers']:,}",    '#7C3AED'),
        ('Avg Order Value',    f"${k['avg_order_value']:,.2f}", '#0891B2'),
        ('Profit Margin',      f"{k['profit_margin']}%",        '#BE185D'),
    ]
    return [html.Div([html.P(l, style={'margin':'0 0 4px','color':MUTED,'fontSize':'12px'}), html.H2(v, style={'margin':'0','fontSize':'26px','fontWeight':'700','color':c})], style=CARD) for l,v,c in data]

@app.callback(Output('monthly-trend','figure'), Input('metric','value'))
def monthly(m):
    df = monthly_revenue(DB_PATH)
    col = COL[m]
    fig = px.area(df, x='month', y=col, color_discrete_sequence=[ACCENT])
    fig.update_traces(fill='tozeroy', fillcolor='rgba(37,99,235,0.2)')
    return _L(fig, f'Monthly {m.capitalize()} Trend')

@app.callback(Output('category-chart','figure'), Input('metric','value'))
def category(m):
    df = revenue_by_category(DB_PATH)
    col = COL[m]
    fig = px.bar(df, x=col, y='category', orientation='h', color='category', color_discrete_sequence=COLOURS)
    fig.update_layout(showlegend=False)
    return _L(fig, f'{m.capitalize()} by Category')

@app.callback(Output('region-chart','figure'), Input('metric','value'))
def region(m):
    df = revenue_by_region(DB_PATH)
    col = COL[m]
    fig = px.pie(df, names='region', values=col, color_discrete_sequence=COLOURS, hole=0.45)
    fig.update_traces(textposition='outside', textinfo='label+percent')
    return _L(fig, f'{m.capitalize()} by Region')

@app.callback(Output('segment-chart','figure'), Input('metric','value'))
def segments(_):
    df = customer_segments(DB_PATH)
    fig = px.bar(df, x='segment', y='customer_count', color='segment', color_discrete_sequence=COLOURS, text='customer_count')
    fig.update_traces(textposition='outside')
    fig.update_layout(showlegend=False)
    return _L(fig, 'Customer Segments')

@app.callback(Output('top-products','figure'), Input('metric','value'))
def top_prods(m):
    df = top_products(DB_PATH, limit=10)
    col = {'revenue': 'total_revenue', 'profit': 'total_profit', 'orders': 'units_sold'}[m]
    fig = px.bar(df, x='name', y=col, color='category', color_discrete_sequence=COLOURS)
    fig.update_xaxes(tickangle=-30)
    return _L(fig, f'Top 10 Products by {m.capitalize()}')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)
