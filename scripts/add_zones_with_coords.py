"""
Add sample traffic zones with coordinates directly through Django
Run with: python manage.py shell < scripts/add_zones_with_coords.py
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tm_project.settings')

# Add the project directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

django.setup()

from processor.models_fallback import Zone

# Sample zones for Raipur with coordinates
sample_zones = [
    {
        "name": "Railway Station Junction",
        "zone_name": "Railway Station Junction",
        "description": "High traffic area near Raipur Railway Station with multiple signal points",
        "center_latitude": 21.2497,
        "center_longitude": 81.6295,
        "congestion_level": "high",
        "avg_speed": 18.5,
        "vehicle_density": 85,
        "radius": 1000
    },
    {
        "name": "City Center Mall Area",
        "zone_name": "City Center Mall Area",
        "description": "Commercial zone with shopping complexes and high pedestrian traffic",
        "center_latitude": 21.2379,
        "center_longitude": 81.6337,
        "congestion_level": "medium",
        "avg_speed": 25.3,
        "vehicle_density": 62,
        "radius": 1000
    },
    {
        "name": "Hospital Road Junction",
        "zone_name": "Hospital Road Junction",
        "description": "Medical district with ambulance priority routes",
        "center_latitude": 21.2458,
        "center_longitude": 81.6120,
        "congestion_level": "medium",
        "avg_speed": 22.8,
        "vehicle_density": 58,
        "radius": 1000
    },
    {
        "name": "Airport Access Road",
        "zone_name": "Airport Access Road",
        "description": "Main access route to Swami Vivekananda Airport",
        "center_latitude": 21.2677,
        "center_longitude": 81.6261,
        "congestion_level": "low",
        "avg_speed": 45.2,
        "vehicle_density": 35,
        "radius": 1500
    },
    {
        "name": "NIT Raipur Gate",
        "zone_name": "NIT Raipur Gate",
        "description": "Educational institution entrance with peak morning/evening traffic",
        "center_latitude": 21.2336,
        "center_longitude": 81.6461,
        "congestion_level": "medium",
        "avg_speed": 28.5,
        "vehicle_density": 48,
        "radius": 800
    },
    {
        "name": "Telibandha Lake Circle",
        "zone_name": "Telibandha Lake Circle",
        "description": "Popular recreational area with weekend congestion",
        "center_latitude": 21.2144,
        "center_longitude": 81.6736,
        "congestion_level": "low",
        "avg_speed": 35.0,
        "vehicle_density": 42,
        "radius": 1200
    },
    {
        "name": "Marine Drive Junction",
        "zone_name": "Marine Drive Junction",
        "description": "Lakeside promenade with heavy evening traffic",
        "center_latitude": 21.2514,
        "center_longitude": 81.6296,
        "congestion_level": "high",
        "avg_speed": 15.8,
        "vehicle_density": 92,
        "radius": 900
    },
    {
        "name": "GE Road Commercial Strip",
        "zone_name": "GE Road Commercial Strip",
        "description": "Major commercial corridor with continuous traffic flow",
        "center_latitude": 21.2450,
        "center_longitude": 81.6380,
        "congestion_level": "high",
        "avg_speed": 20.2,
        "vehicle_density": 78,
        "radius": 1500
    }
]

def add_zones():
    """Add sample zones to local Django database"""
    print("🚀 Starting to add sample traffic zones to local database...")
    print(f"📊 Total zones to add: {len(sample_zones)}\n")
    
    success_count = 0
    error_count = 0
    
    for i, zone_data in enumerate(sample_zones, 1):
        try:
            # Check if zone already exists
            existing = Zone.objects.filter(name=zone_data['name']).first()
            if existing:
                print(f"⚠️  [{i}/{len(sample_zones)}] Zone already exists: {zone_data['name']}")
                # Update it with coordinates
                existing.center_latitude = zone_data['center_latitude']
                existing.center_longitude = zone_data['center_longitude']
                existing.congestion_level = zone_data['congestion_level']
                existing.avg_speed = zone_data['avg_speed']
                existing.vehicle_density = zone_data['vehicle_density']
                existing.save()
                print(f"   ✅ Updated with coordinates: {zone_data['center_latitude']}, {zone_data['center_longitude']}\n")
                success_count += 1
            else:
                # Create new zone
                zone = Zone.objects.create(**zone_data)
                success_count += 1
                print(f"✅ [{i}/{len(sample_zones)}] Added: {zone_data['name']}")
                print(f"   📍 Location: {zone_data['center_latitude']}, {zone_data['center_longitude']}")
                print(f"   🚦 Congestion: {zone_data['congestion_level']}")
                print(f"   ⚡ Avg Speed: {zone_data['avg_speed']} km/h")
                print(f"   🚗 Vehicle Density: {zone_data['vehicle_density']} vehicles/min\n")
                
        except Exception as e:
            error_count += 1
            print(f"❌ [{i}/{len(sample_zones)}] Error adding {zone_data['name']}: {str(e)}\n")
            continue
    
    print("=" * 60)
    print(f"✨ Completed! Success: {success_count}, Errors: {error_count}")
    print("🗺️  Visit http://127.0.0.1:8000/traffic/map/ to see them on the map")
    print("=" * 60)

if __name__ == "__main__":
    add_zones()
