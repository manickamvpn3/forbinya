"""
Custom Star Map Generator for SE17 1GQ
Only the date changes - location is fixed
"""

import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

# Fixed location: SE17 1GQ (Elephant & Castle area, London)
LOCATION_NAME = "SE17 1GQ, London"
LATITUDE = 51.4942
LONGITUDE = -0.0967


def get_date_input():
    """Get date and time from user"""
    print("=" * 60)
    print("✨ STAR MAP GENERATOR FOR SE17 1GQ ✨")
    print("=" * 60)
    print()
    print(f"Location: {LOCATION_NAME}")
    print(f"Coordinates: {LATITUDE}°N, {abs(LONGITUDE)}°W")
    print()
    
    # Date input
    while True:
        try:
            print("Enter the date and time:")
            year = int(input("  Year (e.g., 2024): "))
            month = int(input("  Month (1-12): "))
            day = int(input("  Day (1-31): "))
            hour = int(input("  Hour (0-23, 24-hour format): "))
            minute = int(input("  Minute (0-59): "))
            
            date = datetime(year, month, day, hour, minute)
            print()
            break
        except ValueError:
            print("Invalid date! Please try again.\n")
    
    # Optional custom message
    custom_message = "I love you!"
    
    return date, custom_message


def local_sidereal_time(dt, longitude):
    """Calculate approximate local sidereal time"""
    J2000 = datetime(2000, 1, 1, 12, 0)
    days = (dt - J2000).total_seconds() / 86400.0
    lst = (100.46 + 0.985647 * days + longitude + 15 * (dt.hour + dt.minute/60.0)) % 360
    return lst


def equatorial_to_horizontal(ra_hours, dec_deg, lst, lat):
    """Convert equatorial to horizontal coordinates"""
    # Hour angle
    ha = (lst - ra_hours * 15) % 360
    if ha > 180:
        ha -= 360
    
    ha_rad = np.radians(ha)
    dec_rad = np.radians(dec_deg)
    lat_rad = np.radians(lat)
    
    # Altitude
    sin_alt = np.sin(dec_rad) * np.sin(lat_rad) + np.cos(dec_rad) * np.cos(lat_rad) * np.cos(ha_rad)
    alt = np.degrees(np.arcsin(sin_alt))
    
    # Azimuth
    alt_rad = np.radians(alt)
    cos_az = (np.sin(dec_rad) - np.sin(alt_rad) * np.sin(lat_rad)) / (np.cos(alt_rad) * np.cos(lat_rad))
    cos_az = np.clip(cos_az, -1, 1)
    az = np.degrees(np.arccos(cos_az))
    
    if np.sin(ha_rad) > 0:
        az = 360 - az
    
    return alt, az


def create_star_map(date, custom_message=""):
    """Generate the star map"""
    
    # Major stars catalog (RA in hours, Dec in degrees, magnitude)
    stars = {
        # Ursa Major (Big Dipper)
        'Dubhe': (11.062, 61.751, 1.8),
        'Merak': (11.031, 56.382, 2.4),
        'Phecda': (11.897, 53.695, 2.4),
        'Megrez': (12.257, 57.033, 3.3),
        'Alioth': (12.900, 55.960, 1.8),
        'Mizar': (13.398, 54.925, 2.2),
        'Alkaid': (13.792, 49.313, 1.9),
        
        # Orion
        'Betelgeuse': (5.919, 7.407, 0.5),
        'Rigel': (5.242, -8.202, 0.1),
        'Bellatrix': (5.418, 6.350, 1.6),
        'Mintaka': (5.533, -0.299, 2.2),
        'Alnilam': (5.603, -1.202, 1.7),
        'Alnitak': (5.679, -1.943, 1.8),
        'Saiph': (5.796, -9.670, 2.1),
        
        # Cassiopeia
        'Schedar': (0.675, 56.537, 2.2),
        'Caph': (0.153, 59.150, 2.3),
        'Gamma Cas': (0.945, 60.717, 2.5),
        'Ruchbah': (1.430, 60.235, 2.7),
        'Segin': (1.901, 63.670, 3.4),
        
        # Other bright stars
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
    
    # Create the plot
    fig = plt.figure(figsize=(14, 14))
    ax = fig.add_subplot(111, projection='polar')
    
    # Configure polar plot
    ax.set_theta_zero_location('N')
    ax.set_theta_direction(-1)
    
    # Plot each star
    visible_stars = []
    for name, (ra, dec, mag) in stars.items():
        alt, az = equatorial_to_horizontal(ra, dec, lst, LATITUDE)
        
        if alt > 0:  # Only visible stars
            theta = np.radians(az)
            r = 90 - alt
            
            # Size based on magnitude (brighter = larger)
            size = (4 - mag) * 30
            if size < 10:
                size = 10
            
            ax.scatter(theta, r, s=size, c='white', alpha=0.9, edgecolors='lightblue', linewidth=0.5)
            
            # Label bright stars
            if mag < 1.5:
                ax.text(theta, r-5, name, ha='center', va='top', 
                       fontsize=8, color='lightcyan', weight='bold')
            
            visible_stars.append(name)
    
    # Add constellation lines
    constellations = {
        'Orion': [
            ['Betelgeuse', 'Bellatrix'],
            ['Betelgeuse', 'Mintaka'],
            ['Bellatrix', 'Mintaka'],
            ['Mintaka', 'Alnilam'],
            ['Alnilam', 'Alnitak'],
            ['Alnitak', 'Saiph'],
            ['Saiph', 'Rigel'],
            ['Rigel', 'Bellatrix'],
            ['Rigel', 'Mintaka'],
        ],
        'Ursa Major': [
            ['Dubhe', 'Merak'],
            ['Merak', 'Phecda'],
            ['Phecda', 'Megrez'],
            ['Megrez', 'Alioth'],
            ['Alioth', 'Mizar'],
            ['Mizar', 'Alkaid'],
            ['Megrez', 'Dubhe'],
        ],
        'Cassiopeia': [
            ['Schedar', 'Caph'],
            ['Caph', 'Gamma Cas'],
            ['Gamma Cas', 'Ruchbah'],
            ['Ruchbah', 'Segin'],
        ],
    }
    
    # Draw constellation lines
    for constellation_name, lines in constellations.items():
        for star1_name, star2_name in lines:
            if star1_name in visible_stars and star2_name in visible_stars:
                # Get positions for both stars
                ra1, dec1, _ = stars[star1_name]
                alt1, az1 = equatorial_to_horizontal(ra1, dec1, lst, LATITUDE)
                
                ra2, dec2, _ = stars[star2_name]
                alt2, az2 = equatorial_to_horizontal(ra2, dec2, lst, LATITUDE)
                
                if alt1 > 0 and alt2 > 0:
                    theta1, r1 = np.radians(az1), 90 - alt1
                    theta2, r2 = np.radians(az2), 90 - alt2
                    
                    # Draw line
                    ax.plot([theta1, theta2], [r1, r2], 
                           color='cyan', alpha=0.4, linewidth=1.5, linestyle='-')
    
    # Formatting
    ax.set_ylim(0, 90)
    ax.set_yticks(range(0, 91, 30))
    ax.set_yticklabels(['Zenith', '60°', '30°', 'Horizon'], color='white')
    ax.set_facecolor('#0a1128')
    fig.patch.set_facecolor('#020814')
    ax.grid(True, color='gray', alpha=0.2, linestyle='--')
    
    # Cardinal directions
    ax.set_xticks(np.radians([0, 45, 90, 135, 180, 225, 270, 315]))
    ax.set_xticklabels(['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'], 
                       color='white', fontsize=12, weight='bold')
    
    # Title
    date_str = date.strftime('%B %d, %Y at %I:%M %p')
    if custom_message:
        title_text = f"""The Night Sky Above {LOCATION_NAME}
{date_str}
{custom_message}"""
    else:
        title_text = f"""The Night Sky Above {LOCATION_NAME}
{date_str}"""
    
    plt.title(title_text, color='white', pad=30, fontsize=14, 
             weight='bold', style='italic')
    
    # Add coordinates at the bottom
    fig.text(0.5, 0.02, 
            f'Coordinates: {LATITUDE}°N, {abs(LONGITUDE)}°W | {len(visible_stars)} stars visible',
            ha='center', color='lightgray', fontsize=10, style='italic')
    
    # Save
    
    print()
    print("=" * 60)
    print(f"✨ Star map created successfully!")
    print(f"📅 Date/Time: {date_str}")
    print(f"⭐ Visible stars: {len(visible_stars)}")
    print("=" * 60)
    print()
    
    plt.show()


if __name__ == "__main__":
    # Get date input only
    date, custom_message = get_date_input()
    
    # Create the star map
    filename = create_star_map(date, custom_message)
