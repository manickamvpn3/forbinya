"""
Dash App - Star Map Generator for SE17 1GQ
For deployment on Render - just needs server = app.server!
"""

import dash
from dash import dcc, html, Input, Output, State
import plotly.graph_objects as go
import numpy as np
from datetime import datetime
import base64
import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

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


def create_star_map(date, custom_message="I love you!"):
    """Generate the star map"""
    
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
    
    fig = plt.figure(figsize=(14, 14))
    ax = fig.add_subplot(111, projection='polar')
    
    ax.set_theta_zero_location('N')
    ax.set_theta_direction(-1)
    
    visible_stars = []
    for name, (ra, dec, mag) in stars.items():
        alt, az = equatorial_to_horizontal(ra, dec, lst, LATITUDE)
        
        if alt > 0:
            theta = np.radians(az)
            r = 90 - alt
            
            size = (4 - mag) * 30
            if size < 10:
                size = 10
            
            ax.scatter(theta, r, s=size, c='white', alpha=0.9, edgecolors='lightblue', linewidth=0.5)
            
            if mag < 1.5:
                ax.text(theta, r-5, name, ha='center', va='top', 
                       fontsize=8, color='lightcyan', weight='bold')
            
            visible_stars.append(name)
    
    # Constellation lines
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
    
    for constellation_name, lines in constellations.items():
        for star1_name, star2_name in lines:
            if star1_name in visible_stars and star2_name in visible_stars:
                ra1, dec1, _ = stars[star1_name]
                alt1, az1 = equatorial_to_horizontal(ra1, dec1, lst, LATITUDE)
                
                ra2, dec2, _ = stars[star2_name]
                alt2, az2 = equatorial_to_horizontal(ra2, dec2, lst, LATITUDE)
                
                if alt1 > 0 and alt2 > 0:
                    theta1, r1 = np.radians(az1), 90 - alt1
                    theta2, r2 = np.radians(az2), 90 - alt2
                    
                    ax.plot([theta1, theta2], [r1, r2], 
                           color='cyan', alpha=0.4, linewidth=1.5, linestyle='-')
    
    ax.set_ylim(0, 90)
    ax.set_yticks(range(0, 91, 30))
    ax.set_yticklabels(['Zenith', '60°', '30°', 'Horizon'], color='white')
    ax.set_facecolor('#0a1128')
    fig.patch.set_facecolor('#020814')
    ax.grid(True, color='gray', alpha=0.2, linestyle='--')
    
    ax.set_xticks(np.radians([0, 45, 90, 135, 180, 225, 270, 315]))
    ax.set_xticklabels(['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'], 
                       color='white', fontsize=12, weight='bold')
    
    date_str = date.strftime('%B %d, %Y at %I:%M %p')
    title_text = f"""The Night Sky Above {LOCATION_NAME}
{date_str}
{custom_message}"""
    
    plt.title(title_text, color='white', pad=30, fontsize=14, 
             weight='bold', style='italic')
    
    fig.text(0.5, 0.02, 
            f'Coordinates: {LATITUDE}°N, {abs(LONGITUDE)}°W | {len(visible_stars)} stars visible',
            ha='center', color='lightgray', fontsize=10, style='italic')
    
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=300, facecolor='#020814', bbox_inches='tight')
    buf.seek(0)
    plt.close(fig)
    
    img_base64 = base64.b64encode(buf.getvalue()).decode()
    
    return img_base64, len(visible_stars)


# Layout
app.layout = html.Div([
    html.Div([
        html.H1("✨ Star Map Generator for the only dummie that matters✨", 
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
            date = datetime(year, month, day, hour, minute)
            img_base64, num_stars = create_star_map(date, message)
            
            return html.Div([
                html.H2(f"✨ {num_stars} stars visible on this night!", 
                       style={'color': '#a8d8ff', 'marginBottom': '20px'}),
                html.Img(src=f'data:image/png;base64,{img_base64}',
                        style={'maxWidth': '100%', 'borderRadius': '20px',
                               'boxShadow': '0 8px 32px rgba(0,0,0,0.5)'}),
                html.P(f"Right-click the image to save it!", 
                      style={'color': '#a8d8ff', 'marginTop': '20px', 'fontSize': '1.1em'})
            ])
        except Exception as e:
            return html.Div([
                html.H3("Error generating star map", style={'color': '#ff6b6b'}),
                html.P(str(e), style={'color': '#888'})
            ])
    
    return ""


if __name__ == '__main__':
    app.run(debug=True)
