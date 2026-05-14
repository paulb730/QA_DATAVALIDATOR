import dash
from dash import dcc, html, dash_table
import plotly.express as px
import pandas as pd
import json
import os
import sys
import subprocess


app = dash.Dash(__name__, title="Visual Asserts Dashboard")

def load_logs():
    log_path = "data/assert_logs.json"
    if os.path.exists(log_path):
        with open(log_path, "r") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

app.layout = html.Div(style={'fontFamily': 'system-ui, sans-serif', 'padding': '2rem', 'background': '#f8f9fa', 'minHeight': '100vh'}, children=[
    html.Div(style={'background': '#1a1c23', 'padding': '1.5rem', 'borderRadius': '8px', 'marginBottom': '2rem', 'color': 'white'}, children=[
        html.H1("Dashboard de Asserts Visuales 📊", style={'margin': 0}),
        html.P("Reporte de ejecuciones y validaciones del Blueprint de Playwright.", style={'color': '#94a3b8', 'margin': '5px 0 0 0'}),
    ]),
    
    html.Div(id='dashboard-content'),
    html.Div(id='dashboard-logs',children=[
        html.Button(
            "Ejecutar Blueprint",
            id='execute-button',
            n_clicks=0,
            style={
                'padding': '10px 20px',
                'backgroundColor': '#3b82f6',
                'color': 'white',
                'border': 'none',
                'borderRadius': '6px',
                'cursor': 'pointer',
                'fontSize': '14px',
                'fontWeight': '600',
                'marginBottom': '1rem'
            }
        )
    ])
])


@app.callback(
        
        dash.Output('dashboard-logs', 'children'),
        dash.Input('execute-button', 'n_clicks'),
        prevent_initial_call=True
)

def execute_blueprint(n_clicks):
    try:
        script_path = os.path.join(os.path.dirname(__file__), 'automation', 'run_blueprint.py')
        subprocess.run([sys.executable, script_path], check=True, cwd=os.path.dirname(__file__)) 
        return render_dashboard(None)
    except subprocess.CalledProcessError:
        return html.Div(
            "Error al ejecutar el blueprint. Verifica que el archivo existe.",
            style={'padding': '20px', 'background': '#fee2e2', 'borderRadius': '8px', 'border': '1px solid #fecaca', 'color': '#991b1b'}
        )

@app.callback(
    dash.Output('dashboard-content', 'children'),
    dash.Input('dashboard-content', 'id')
)
def render_dashboard(_):
    data = load_logs()
    
    if not data:
        return html.Div(
            "No hay ejecuciones registradas. Ejecuta 'python automation/run_blueprint.py' para recopilar datos.", 
            style={'padding': '20px', 'background': '#ffffff', 'borderRadius': '8px', 'border': '1px solid #e2e8f0'}
        )
        
    df = pd.DataFrame(data)
    total = len(df)
    passed = len(df[df['status'] == 'PASS'])
    failed = len(df[df['status'] == 'FAIL'])
    
    fig_pie = px.pie(
        df, 
        names='status', 
        title='Proporción de Validaciones (PASS vs FAIL)', 
        color='status', 
        color_discrete_map={'PASS':'#22c55e', 'FAIL':'#ef4444'},
        hole=0.4
    )
    
    fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(t=40, b=0, l=0, r=0))

    summary_cards = html.Div(style={'display': 'flex', 'gap': '1rem', 'marginBottom': '2rem'}, children=[
        html.Div(style={'flex': 1, 'background': 'white', 'padding': '1.5rem', 'borderRadius': '8px', 'border': '1px solid #e2e8f0', 'boxShadow': '0 1px 3px rgba(0,0,0,0.05)'}, children=[
            html.H4("Total Asserts", style={'color': '#64748b', 'margin': '0 0 10px 0', 'textTransform': 'uppercase', 'fontSize': '11px'}),
            html.Div(f"{total}", style={'fontSize': '24px', 'fontWeight': 'bold', 'color': '#1e293b'})
        ]),
        html.Div(style={'flex': 1, 'background': 'white', 'padding': '1.5rem', 'borderRadius': '8px', 'border': '1px solid #e2e8f0', 'boxShadow': '0 1px 3px rgba(0,0,0,0.05)'}, children=[
            html.H4("Exitosa (PASS)", style={'color': '#64748b', 'margin': '0 0 10px 0', 'textTransform': 'uppercase', 'fontSize': '11px'}),
            html.Div(f"{passed}", style={'fontSize': '24px', 'fontWeight': 'bold', 'color': '#22c55e'})
        ]),
        html.Div(style={'flex': 1, 'background': 'white', 'padding': '1.5rem', 'borderRadius': '8px', 'border': '1px solid #e2e8f0', 'boxShadow': '0 1px 3px rgba(0,0,0,0.05)'}, children=[
            html.H4("Fallidas (FAIL)", style={'color': '#64748b', 'margin': '0 0 10px 0', 'textTransform': 'uppercase', 'fontSize': '11px'}),
            html.Div(f"{failed}", style={'fontSize': '24px', 'fontWeight': 'bold', 'color': '#ef4444'})
        ])
    ])

    table = dash_table.DataTable(
        data=df.to_dict('records'),
        columns=[{"name": i, "id": i} for i in ['timestamp', 'step', 'expected', 'actual', 'status', 'error'] if i in df.columns],
        style_cell={'textAlign': 'left', 'padding': '12px', 'fontFamily': 'system-ui', 'fontSize': '13px'},
        style_header={'backgroundColor': '#f8fafc', 'color': '#64748b', 'fontWeight': '600'},
        style_data_conditional=[
            {'if': {'filter_query': '{status} = "FAIL"'}, 'backgroundColor': '#fee2e2', 'color': '#991b1b'},
            {'if': {'filter_query': '{status} = "PASS"'}, 'backgroundColor': '#dcfce7', 'color': '#166534'}
        ],
        page_size=10
    )

    return html.Div([
        summary_cards,
        html.Div(style={'display': 'grid', 'gridTemplateColumns': '1fr 2fr', 'gap': '1rem'}, children=[
            html.Div(style={'background': 'white', 'padding': '1rem', 'borderRadius': '8px', 'border': '1px solid #e2e8f0'}, children=[
                dcc.Graph(figure=fig_pie)
            ]),
            html.Div(style={'background': 'white', 'padding': '1rem', 'borderRadius': '8px', 'border': '1px solid #e2e8f0', 'overflow': 'auto'}, children=[
                html.H3("Registro de Blueprint", style={'marginTop': 0, 'fontSize': '14px', 'color': '#1e293b'}),
                table
            ])
        ])
    ])

if __name__ == '__main__':
    print("Iniciando Dashboard en http://127.0.0.1:8050")
    app.run_server(debug=True, port=8050)
