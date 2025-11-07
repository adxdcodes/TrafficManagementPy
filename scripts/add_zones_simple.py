"""
Simple script to add sample traffic zones to Supabase
"""

import os
from supabase import create_client, Client

# Supabase credentials from environment
SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://gmsfgliegikpegmyntkg.supabase.co")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

if not SUPABASE_KEY:
    print("❌ Error: SUPABASE_KEY environment variable not set!")
    print("Please set it using: $env:SUPABASE_KEY='your-key-here' (PowerShell)")
    exit(1)

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Sample zones for Raipur
sample_zones = [
    {
        "zone_name": "Railway Station Junction",
        "description": "High traffic area near Raipur Railway Station with multiple signal points",
        "latitude": 21.2497,
        "longitude": 81.6295,
        "congestion_level": "high",
        "avg_speed": 18.5,
        "vehicle_density": 85
    },
    {
        "zone_name": "City Center Mall Area",
        "description": "Commercial zone with shopping complexes and high pedestrian traffic",
        "latitude": 21.2379,
        "longitude": 81.6337,
        "congestion_level": "medium",
        "avg_speed": 25.3,
        "vehicle_density": 62
    },
    {
        "zone_name": "Hospital Road Junction",
        "description": "Medical district with ambulance priority routes",
        "latitude": 21.2458,
        "longitude": 81.6120,
        "congestion_level": "medium",
        "avg_speed": 22.8,
        "vehicle_density": 58
    },
    {
        "zone_name": "Airport Access Road",
        "description": "Main access route to Swami Vivekananda Airport",
        "latitude": 21.2677,
        "longitude": 81.6261,
        "congestion_level": "low",
        "avg_speed": 45.2,
        "vehicle_density": 35
    },
    {
        "zone_name": "NIT Raipur Gate",
        "description": "Educational institution entrance with peak morning/evening traffic",
        "latitude": 21.2336,
        "longitude": 81.6461,
        "congestion_level": "medium",
        "avg_speed": 28.5,
        "vehicle_density": 48
    },
    {
        "zone_name": "Telibandha Lake Circle",
        "description": "Popular recreational area with weekend congestion",
        "latitude": 21.2144,
        "longitude": 81.6736,
        "congestion_level": "low",
        "avg_speed": 35.0,
        "vehicle_density": 42
    },
    {
        "zone_name": "Marine Drive Junction",
        "description": "Lakeside promenade with heavy evening traffic",
        "latitude": 21.2514,
        "longitude": 81.6296,
        "congestion_level": "high",
        "avg_speed": 15.8,
        "vehicle_density": 92
    },
    {
        "zone_name": "GE Road Commercial Strip",
        "description": "Major commercial corridor with continuous traffic flow",
        "latitude": 21.2450,
        "longitude": 81.6380,
        "congestion_level": "high",
        "avg_speed": 20.2,
        "vehicle_density": 78
    }
]

def add_zones():
    """Add sample zones to Supabase"""
    print("🚀 Starting to add sample traffic zones to Supabase...")
    print(f"📊 Total zones to add: {len(sample_zones)}\n")
    
    success_count = 0
    error_count = 0
    
    for i, zone in enumerate(sample_zones, 1):
        try:
            # Insert zone into Supabase
            result = supabase.table('traffic_zones').insert(zone).execute()
            
            if result.data:
                success_count += 1
                print(f"✅ [{i}/{len(sample_zones)}] Added: {zone['zone_name']}")
                print(f"   📍 Location: {zone['latitude']}, {zone['longitude']}")
                print(f"   🚦 Congestion: {zone['congestion_level']}")
                print(f"   ⚡ Avg Speed: {zone['avg_speed']} km/h")
                print(f"   🚗 Vehicle Density: {zone['vehicle_density']} vehicles/min\n")
            else:
                error_count += 1
                print(f"⚠️  [{i}/{len(sample_zones)}] Failed to add: {zone['zone_name']}\n")
                
        except Exception as e:
            error_count += 1
            print(f"❌ [{i}/{len(sample_zones)}] Error adding {zone['zone_name']}: {str(e)}\n")
            continue
    
    print("=" * 60)
    print(f"✨ Completed! Success: {success_count}, Errors: {error_count}")
    print("🗺️  Visit http://127.0.0.1:8000/traffic/map/ to see them on the map")
    print("=" * 60)

if __name__ == "__main__":
    add_zones()
