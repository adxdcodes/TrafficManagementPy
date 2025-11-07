"""
Test script to add a sample traffic signal and diagnose 400 errors
"""

import os
from supabase import create_client, Client

# Supabase credentials
SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://gmsfgliegikpegmyntkg.supabase.co")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

if not SUPABASE_KEY:
    print("❌ Error: SUPABASE_KEY environment variable not set!")
    exit(1)

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Test signal data
test_signal = {
    'name': 'Test Signal - Marine Drive',
    'latitude': 21.2514,
    'longitude': 81.6296,
    'zone_name': 'Marine Drive Area',
    'current_state': 'green',
    'vehicle_count': 0,
    'congestion_level': 'low',
    'signal_timing_ns': 30,
    'signal_timing_ew': 30,
    'is_adaptive': True,
}

print("🧪 Testing Signal Creation...")
print(f"📊 Data to insert: {test_signal}\n")

try:
    # Try to insert the signal
    result = supabase.table('traffic_signals').insert(test_signal).execute()
    
    if result.data:
        print("✅ SUCCESS! Signal created:")
        print(f"   ID: {result.data[0]['id']}")
        print(f"   Name: {result.data[0]['name']}")
        print(f"   Location: {result.data[0]['latitude']}, {result.data[0]['longitude']}")
    else:
        print("⚠️  No data returned but no error")
        
except Exception as e:
    print(f"❌ ERROR: {e}")
    print(f"\nFull error details: {type(e).__name__}")
    if hasattr(e, 'message'):
        print(f"Message: {e.message}")
    if hasattr(e, 'details'):
        print(f"Details: {e.details}")

# Now test with optional fields
print("\n" + "="*60)
print("🧪 Testing with Optional Fields (is_active, location)...")

test_signal_full = {
    'name': 'Test Signal 2 - Railway Station',
    'latitude': 21.2497,
    'longitude': 81.6295,
    'zone_name': 'Railway Station Area',
    'current_state': 'red',
    'vehicle_count': 15,
    'congestion_level': 'medium',
    'signal_timing_ns': 45,
    'signal_timing_ew': 35,
    'is_adaptive': False,
    'is_active': True,
    'location': 'Near Raipur Railway Station Main Entrance'
}

print(f"📊 Data to insert: {test_signal_full}\n")

try:
    result = supabase.table('traffic_signals').insert(test_signal_full).execute()
    
    if result.data:
        print("✅ SUCCESS! Signal with optional fields created:")
        print(f"   ID: {result.data[0]['id']}")
        print(f"   Name: {result.data[0]['name']}")
        print(f"   Is Active: {result.data[0].get('is_active')}")
        print(f"   Location: {result.data[0].get('location')}")
    else:
        print("⚠️  No data returned but no error")
        
except Exception as e:
    print(f"❌ ERROR: {e}")
    print("\n💡 This likely means the 'is_active' or 'location' columns don't exist yet.")
    print("   Run the SQL script: scripts/update_supabase_schema.sql")

print("\n" + "="*60)
print("📝 Summary:")
print("   If you see 400 errors, the columns are missing in Supabase.")
print("   Solution: Run the SQL in scripts/update_supabase_schema.sql")
print("="*60)
