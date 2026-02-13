"""
Dash App with Plotly - Star Map Generator for SE17 1GQ
Uses Plotly for plotting (no Matplotlib recursion issues!)
"""

import dash
from dash import dcc, html, Input, Output, State
import plotly.graph_objects as go
import numpy as np
from datetime import datetime

# Fixed location: SE17 1GQ (Elephant & Castle area, London)
LOCATION_NAME = "SE17 1GQ, London"
LATITUDE = 51.4942
LONGITUDE = -0.0967

# Initialize Dash app
app = dash.Dash(__name__)
server = app.server  # This is the key line for Render deployment!


def local_sidereal_time(dt, longitude):
    """Calculate approximate local sidereal time"""
    J2000 = datetime(2000, 1, 1, 12, 0)
    days = (dt - J2000).total_seconds() / 86400.0
    lst = (100.46 + 0.985647 * days + longitude + 15 * (dt.hour + dt.minute/60.0)) % 360
    return lst


def equatorial_to_horizontal(ra_hours, dec_deg, lst, lat):
    """Convert equatorial to horizontal coordinates"""
    ha = (lst - ra_hours * 15) % 360
    if ha > 180:
        ha -= 360
    
    ha_rad = np.radians(ha)
    dec_rad = np.radians(dec_deg)
    lat_rad = np.radians(lat)
    
    sin_alt = np.sin(dec_rad) * np.sin(lat_rad) + np.cos(dec_rad) * np.cos(lat_rad) * np.cos(ha_rad)
    alt = np.degrees(np.arcsin(sin_alt))
    
    alt_rad = np.radians(alt)
    cos_az = (np.sin(dec_rad) - np.sin(alt_rad) * np.sin(lat_rad)) / (np.cos(alt_rad) * np.cos(lat_rad))
    cos_az = np.clip(cos_az, -1, 1)
    az = np.degrees(np.arccos(cos_az))
    
    if np.sin(ha_rad) > 0:
        az = 360 - az
    
    return alt, az


def create_star_map_plotly(date, custom_message="I love you!"):
    """Generate the star map using Plotly"""
    
    stars = {
        'Dubhe': (11.062, 61.751, 1.8),
        'Merak': (11.031, 56.382, 2.4),
        'Phecda': (11.897, 53.695, 2.4),
        'Megrez': (12.257, 57.033, 3.3),
        'Alioth': (12.900, 55.960, 1.8),
        'Mizar': (13.398, 54.925, 2.2),
        'Alkaid': (13.792, 49.313, 1.9),
        'Betelgeuse': (5.919, 7.407, 0.5),
        'Rigel': (5.242, -8.202, 0.1),
        'Bellatrix': (5.418, 6.350, 1.6),
        'Mintaka': (5.533, -0.299, 2.2),
        'Alnilam': (5.603, -1.202, 1.7),
        'Alnitak': (5.679, -1.943, 1.8),
        'Saiph': (5.796, -9.670, 2.1),
        'Schedar': (0.675, 56.537, 2.2),
        'Caph': (0.153, 59.150, 2.3),
        'Gamma Cas': (0.945, 60.717, 2.5),
        'Ruchbah': (1.430, 60.235, 2.7),
        'Segin': (1.901, 63.670, 3.4),
        'Sirius': (6.752, -16.716, -1.5),
        'Vega': (18.615, 38.783, 0.0),
        'Arcturus': (14.261, 19.182, -0.0),
        'Capella': (5.278, 45.998, 0.1),
        'Procyon': (7.655, 5.225, 0.4),
        'Altair': (19.846, 8.868, 0.8),
        'Deneb': (20.690, 45.280, 1.3),
        'Pollux': (7.755, 28.026, 1.2),
        'Castor': (7.576, 31.888, 1.6),
        'Aldebaran': (4.598, 16.509, 0.9),
        'Spica': (13.420, -11.161, 1.0),
        'Regulus': (10.139, 11.967, 1.4),
        'Antares': (16.490, -26.432, 1.0),
        'Fomalhaut': (22.960, -29.622, 1.2),
        'Polaris': (2.530, 89.264, 2.0),
    }
    
    lst = local_sidereal_time(date, LONGITUDE)
    
    # Calculate positions for all stars
    visible_stars = {}
    for name, (ra, dec, mag) in stars.items():
        alt, az = equatorial_to_horizontal(ra, dec, lst, LATITUDE)
        if alt > 0:  # Only visible stars
            visible_stars[name] = {
                'az': az,
                'alt': alt,
                'mag': mag,
                'ra': ra,
                'dec': dec
            }
    
    # Create Plotly figure
    fig = go.Figure()
    
    # Add stars as scatter points
    star_names = []
    star_theta = []
    star_r = []
    star_sizes = []
    star_colors = []
    
    for name, data in visible_stars.items():
        theta = data['az']
        r = 90 - data['alt']  # Convert altitude to radius (0 at zenith, 90 at horizon)
        
        star_names.append(name)
        star_theta.append(theta)
        star_r.append(r)
        
        # Size based on magnitude (brighter = larger)
        size = max(5, (4 - data['mag']) * 5)
        star_sizes.append(size)
        star_colors.append('white')
    
    # Add stars
    fig.add_trace(go.Scatterpolar(
        r=star_r,
        theta=star_theta,
        mode='markers+text',
        marker=dict(
            size=star_sizes,
            color='white',
            line=dict(color='lightblue', width=0.5)
        ),
        text=[name if visible_stars[name]['mag'] < 1.5 else '' for name in star_names],
        textposition='top center',
        textfont=dict(color='lightcyan', size=10),
        hovertemplate='<b>%{text}</b><br>Altitude: %{customdata[0]:.1f}°<br>Azimuth: %{theta:.1f}°<extra></extra>',
        customdata=[[visible_stars[name]['alt']] for name in star_names],
        name='Stars',
        showlegend=False
    ))
    
    # Add constellation lines
    constellations = {
        'Orion': [
            ['Betelgeuse', 'Bellatrix'], ['Betelgeuse', 'Mintaka'],
            ['Bellatrix', 'Mintaka'], ['Mintaka', 'Alnilam'],
            ['Alnilam', 'Alnitak'], ['Alnitak', 'Saiph'],
            ['Saiph', 'Rigel'], ['Rigel', 'Bellatrix'], ['Rigel', 'Mintaka'],
        ],
        'Ursa Major': [
            ['Dubhe', 'Merak'], ['Merak', 'Phecda'], ['Phecda', 'Megrez'],
            ['Megrez', 'Alioth'], ['Alioth', 'Mizar'], ['Mizar', 'Alkaid'],
            ['Megrez', 'Dubhe'],
        ],
        'Cassiopeia': [
            ['Schedar', 'Caph'], ['Caph', 'Gamma Cas'],
            ['Gamma Cas', 'Ruchbah'], ['Ruchbah', 'Segin'],
        ],
    }
    
    # Draw constellation lines
    for constellation_name, lines in constellations.items():
        for star1_name, star2_name in lines:
            if star1_name in visible_stars and star2_name in visible_stars:
                s1 = visible_stars[star1_name]
                s2 = visible_stars[star2_name]
                
                theta_line = [s1['az'], s2['az']]
                r_line = [90 - s1['alt'], 90 - s2['alt']]
                
                fig.add_trace(go.Scatterpolar(
                    r=r_line,
                    theta=theta_line,
                    mode='lines',
                    line=dict(color='cyan', width=1.5),
                    opacity=0.4,
                    showlegend=False,
                    hoverinfo='skip'
                ))
    
    # Layout
    date_str = date.strftime('%B %d, %Y at %I:%M %p')
    title_text = f"The Night Sky Above {LOCATION_NAME}<br>{date_str}<br>{custom_message}"
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 90],
                tickvals=[0, 30, 60, 90],
                ticktext=['Zenith', '60°', '30°', 'Horizon'],
                tickfont=dict(color='white'),
                gridcolor='rgba(128,128,128,0.3)'
            ),
            angularaxis=dict(
                tickvals=[0, 45, 90, 135, 180, 225, 270, 315],
                ticktext=['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'],
                tickfont=dict(color='white', size=14),
                direction='clockwise',
                rotation=90
            ),
            bgcolor='#0a1128'
        ),
        paper_bgcolor='#020814',
        plot_bgcolor='#020814',
        title=dict(
            text=title_text,
            font=dict(color='white', size=18),
            x=0.5,
            xanchor='center'
        ),
        font=dict(color='white'),
        height=800,
        margin=dict(t=150, b=80)
    )
    
    return fig, len(visible_stars)


# Layout
app.layout = html.Div([
    html.Div([
        html.H1("✨ Star Map Generator ✨", 
                style={'textAlign': 'center', 'color': '#a8d8ff', 'marginBottom': '10px'}),
        html.P(f"{LOCATION_NAME}", 
               style={'textAlign': 'center', 'color': '#a8d8ff', 'fontSize': '1.2em'}),
        html.P(f"Coordinates: {LATITUDE}°N, {abs(LONGITUDE)}°W", 
               style={'textAlign': 'center', 'color': '#888', 'marginBottom': '30px'}),
        
        html.Div([
            html.Div([
                html.Label("📅 Year:", style={'color': '#a8d8ff', 'fontWeight': 'bold'}),
                dcc.Input(id='year', type='number', value=2024, 
                         style={'width': '100%', 'padding': '10px', 'marginBottom': '15px',
                                'backgroundColor': 'rgba(255,255,255,0.1)', 'color': 'white',
                                'border': '2px solid rgba(168,216,255,0.3)', 'borderRadius': '8px'}),
            ], style={'marginBottom': '15px'}),
            
            html.Div([
                html.Label("📅 Month (1-12):", style={'color': '#a8d8ff', 'fontWeight': 'bold'}),
                dcc.Input(id='month', type='number', value=11, min=1, max=12,
                         style={'width': '100%', 'padding': '10px', 'marginBottom': '15px',
                                'backgroundColor': 'rgba(255,255,255,0.1)', 'color': 'white',
                                'border': '2px solid rgba(168,216,255,0.3)', 'borderRadius': '8px'}),
            ], style={'marginBottom': '15px'}),
            
            html.Div([
                html.Label("📅 Day (1-31):", style={'color': '#a8d8ff', 'fontWeight': 'bold'}),
                dcc.Input(id='day', type='number', value=9, min=1, max=31,
                         style={'width': '100%', 'padding': '10px', 'marginBottom': '15px',
                                'backgroundColor': 'rgba(255,255,255,0.1)', 'color': 'white',
                                'border': '2px solid rgba(168,216,255,0.3)', 'borderRadius': '8px'}),
            ], style={'marginBottom': '15px'}),
            
            html.Div([
                html.Label("🕐 Hour (0-23):", style={'color': '#a8d8ff', 'fontWeight': 'bold'}),
                dcc.Input(id='hour', type='number', value=21, min=0, max=23,
                         style={'width': '100%', 'padding': '10px', 'marginBottom': '15px',
                                'backgroundColor': 'rgba(255,255,255,0.1)', 'color': 'white',
                                'border': '2px solid rgba(168,216,255,0.3)', 'borderRadius': '8px'}),
            ], style={'marginBottom': '15px'}),
            
            html.Div([
                html.Label("🕐 Minute (0-59):", style={'color': '#a8d8ff', 'fontWeight': 'bold'}),
                dcc.Input(id='minute', type='number', value=0, min=0, max=59,
                         style={'width': '100%', 'padding': '10px', 'marginBottom': '15px',
                                'backgroundColor': 'rgba(255,255,255,0.1)', 'color': 'white',
                                'border': '2px solid rgba(168,216,255,0.3)', 'borderRadius': '8px'}),
            ], style={'marginBottom': '15px'}),
            
            html.Div([
                html.Label("💬 Custom Message:", style={'color': '#a8d8ff', 'fontWeight': 'bold'}),
                dcc.Input(id='message', type='text', value='I love you!',
                         style={'width': '100%', 'padding': '10px', 'marginBottom': '15px',
                                'backgroundColor': 'rgba(255,255,255,0.1)', 'color': 'white',
                                'border': '2px solid rgba(168,216,255,0.3)', 'borderRadius': '8px'}),
            ], style={'marginBottom': '20px'}),
            
            html.Button('Generate Star Map 🌟', id='generate-button', n_clicks=0,
                       style={'width': '100%', 'padding': '15px', 'fontSize': '1.2em',
                              'backgroundColor': '#4a90e2', 'color': 'white', 'border': 'none',
                              'borderRadius': '10px', 'cursor': 'pointer', 'fontWeight': 'bold'}),
        ], style={'maxWidth': '500px', 'margin': '0 auto', 'padding': '30px',
                  'backgroundColor': 'rgba(255,255,255,0.05)', 'borderRadius': '20px',
                  'border': '1px solid rgba(255,255,255,0.1)'}),
        
        html.Div(id='output-container', style={'marginTop': '30px', 'textAlign': 'center'}),
        
    ], style={'maxWidth': '1200px', 'margin': '0 auto', 'padding': '20px'})
    
], style={'background': 'linear-gradient(135deg, #0a1128 0%, #001f3f 100%)',
          'minHeight': '100vh', 'fontFamily': 'Georgia, serif'})


@app.callback(
    Output('output-container', 'children'),
    Input('generate-button', 'n_clicks'),
    State('year', 'value'),
    State('month', 'value'),
    State('day', 'value'),
    State('hour', 'value'),
    State('minute', 'value'),
    State('message', 'value'),
    prevent_initial_call=True
)
def update_output(n_clicks, year, month, day, hour, minute, message):
    if n_clicks > 0:
        try:
            # Validate inputs
            if not all([year, month, day, hour is not None, minute is not None]):
                return html.Div([
                    html.H3("Please fill in all fields", style={'color': '#ff6b6b'})
                ])
            
            date = datetime(int(year), int(month), int(day), int(hour), int(minute))
            
            fig, num_stars = create_star_map_plotly(date, message or "I love you!")
            
            return html.Div([
                html.H2(f"✨ {num_stars} stars visible on this night!", 
                       style={'color': '#a8d8ff', 'marginBottom': '20px'}),
                dcc.Graph(figure=fig, config={'displayModeBar': True, 'toImageButtonOptions': {
                    'format': 'png',
                    'filename': f'star_map_{date.strftime("%Y%m%d_%H%M")}',
                    'height': 1200,
                    'width': 1200,
                    'scale': 2
                }}),
                html.P("Use the camera icon above to download the image!", 
                      style={'color': '#a8d8ff', 'marginTop': '20px', 'fontSize': '1.1em'})
            ])
        except ValueError as ve:
            return html.Div([
                html.H3("Invalid date/time", style={'color': '#ff6b6b'}),
                html.P(str(ve), style={'color': '#888'})
            ])
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            return html.Div([
                html.H3("Error generating star map", style={'color': '#ff6b6b'}),
                html.P(str(e), style={'color': '#888'}),
                html.Pre(error_trace[-500:], style={'color': '#666', 'fontSize': '0.8em'})
            ])
    
    return ""


if __name__ == '__main__':
    app.run(debug=True)
