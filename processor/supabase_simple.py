"""
Simple Supabase REST API service for TrafficManagementPy
Uses your existing SUPABASE_URL and SUPABASE_ANON_KEY
"""
import os
from django.conf import settings
from supabase import create_client, Client
import json
from datetime import datetime
from typing import Dict, List, Optional


class SupabaseService:
    """Simple Supabase service using REST API"""
    
    def __init__(self):
        self.url = os.environ.get('SUPABASE_URL')
        self.key = os.environ.get('SUPABASE_ANON_KEY')
        
        if not self.url or not self.key:
            raise ValueError("SUPABASE_URL and SUPABASE_ANON_KEY must be set in environment")
        
        self.supabase: Client = create_client(self.url, self.key)
        self.enabled = True
    
    def test_connection(self) -> bool:
        """Test if Supabase connection works"""
        try:
            # Try to query a simple table or create one
            result = self.supabase.table('connection_test').select("*").limit(1).execute()
            return True
        except Exception as e:
            print(f"Supabase connection test failed: {e}")
            return False
    
    def create_tables(self) -> bool:
        """Create necessary tables in Supabase if they don't exist"""
        try:
            # Note: In Supabase, you typically create tables via the dashboard
            # or SQL queries, not through the REST API
            print("Tables should be created via Supabase dashboard or SQL")
            return True
        except Exception as e:
            print(f"Error creating tables: {e}")
            return False
    
    def sync_traffic_signal(self, signal_data: Dict) -> bool:
        """Sync a traffic signal to Supabase"""
        try:
            # Convert Django model data to Supabase format
            supabase_data = {
                'id': signal_data.get('id'),
                'name': signal_data.get('name'),
                'latitude': signal_data.get('latitude'),
                'longitude': signal_data.get('longitude'),
                'zone_name': signal_data.get('zone_name', 'Unknown'),
                'current_state': signal_data.get('current_state', 'unknown'),
                'vehicle_count': signal_data.get('vehicle_count', 0),
                'congestion_level': signal_data.get('congestion_level', 'low'),
                'signal_timing_ns': signal_data.get('signal_timing_ns', 30),
                'signal_timing_ew': signal_data.get('signal_timing_ew', 30),
                'is_adaptive': signal_data.get('is_adaptive', True),
                'last_updated': datetime.now().isoformat(),
                'created_at': signal_data.get('created_at', datetime.now().isoformat())
            }
            
            # Upsert (insert or update) the signal data
            result = self.supabase.table('traffic_signals').upsert(supabase_data).execute()
            return len(result.data) > 0
            
        except Exception as e:
            print(f"Error syncing traffic signal: {e}")
            return False
    
    def sync_traffic_zone(self, zone_data: Dict) -> bool:
        """Sync a traffic zone to Supabase"""
        try:
            supabase_data = {
                'id': zone_data.get('id'),
                'name': zone_data.get('name'),
                'bounds_json': zone_data.get('bounds_json'),
                'congestion_level': zone_data.get('congestion_level', 'low'),
                'avg_speed': zone_data.get('avg_speed', 0),
                'vehicle_density': zone_data.get('vehicle_density', 0),
                'stats_json': zone_data.get('stats_json'),
                'last_updated': datetime.now().isoformat(),
                'created_at': zone_data.get('created_at', datetime.now().isoformat())
            }
            
            result = self.supabase.table('traffic_zones').upsert(supabase_data).execute()
            return len(result.data) > 0
            
        except Exception as e:
            print(f"Error syncing traffic zone: {e}")
            return False
    
    def sync_traffic_log(self, log_data: Dict) -> bool:
        """Sync traffic log entry to Supabase"""
        try:
            supabase_data = {
                'signal_id': log_data.get('signal_id'),
                'timestamp': log_data.get('timestamp', datetime.now().isoformat()),
                'vehicle_count': log_data.get('vehicle_count', 0),
                'congestion_index': log_data.get('congestion_index', 0.0),
                'avg_speed': log_data.get('avg_speed', 0.0),
                'signal_state': log_data.get('signal_state', 'unknown'),
                'metadata': log_data.get('metadata')
            }
            
            result = self.supabase.table('traffic_logs').insert(supabase_data).execute()
            return len(result.data) > 0
            
        except Exception as e:
            print(f"Error syncing traffic log: {e}")
            return False
    
    def get_traffic_signals(self) -> List[Dict]:
        """Get all traffic signals from Supabase"""
        try:
            result = self.supabase.table('traffic_signals').select("*").execute()
            return result.data
        except Exception as e:
            print(f"Error getting traffic signals: {e}")
            return []
    
    def get_traffic_zones(self) -> List[Dict]:
        """Get all traffic zones from Supabase"""
        try:
            result = self.supabase.table('traffic_zones').select("*").execute()
            return result.data
        except Exception as e:
            print(f"Error getting traffic zones: {e}")
            return []
    
    def get_recent_logs(self, limit: int = 100) -> List[Dict]:
        """Get recent traffic logs from Supabase"""
        try:
            result = (self.supabase.table('traffic_logs')
                     .select("*")
                     .order('timestamp', desc=True)
                     .limit(limit)
                     .execute())
            return result.data
        except Exception as e:
            print(f"Error getting traffic logs: {e}")
            return []
    
    # CRUD operations for traffic signals
    
    def get_signal_by_id(self, signal_id: int) -> Optional[Dict]:
        """Get a single traffic signal by ID from Supabase"""
        try:
            result = (self.supabase.table('traffic_signals')
                     .select("*")
                     .eq('id', signal_id)
                     .single()
                     .execute())
            return result.data
        except Exception as e:
            print(f"Error getting signal {signal_id}: {e}")
            return None
    
    def create_signal(self, signal_data: Dict) -> Optional[Dict]:
        """Create a new traffic signal in Supabase"""
        try:
            # Prepare data for insertion
            insert_data = {
                'name': signal_data.get('name'),
                'latitude': signal_data.get('latitude'),
                'longitude': signal_data.get('longitude'),
                'zone_name': signal_data.get('zone_name', 'Raipur Central'),
                'current_state': signal_data.get('current_state', 'unknown'),
                'vehicle_count': signal_data.get('vehicle_count', 0),
                'congestion_level': signal_data.get('congestion_level', 'low'),
                'signal_timing_ns': signal_data.get('signal_timing_ns', 30),
                'signal_timing_ew': signal_data.get('signal_timing_ew', 30),
                'is_adaptive': signal_data.get('is_adaptive', True),
            }
            
            # Add optional fields only if they exist in the schema
            if 'is_active' in signal_data:
                insert_data['is_active'] = signal_data['is_active']
            if 'location' in signal_data:
                insert_data['location'] = signal_data['location']
            
            # Don't set timestamps - let database defaults handle them
            # If you need to set them manually:
            # insert_data['last_updated'] = datetime.now().isoformat()
            # insert_data['created_at'] = datetime.now().isoformat()
            
            result = self.supabase.table('traffic_signals').insert(insert_data).execute()
            return result.data[0] if result.data else None
            
        except Exception as e:
            print(f"Error creating signal: {e}")
            print(f"Data attempted: {insert_data}")
            return None
    
    def update_signal(self, signal_id: int, signal_data: Dict) -> Optional[Dict]:
        """Update a traffic signal in Supabase"""
        try:
            # Prepare update data (only include fields that are provided)
            update_data = {}
            
            if 'name' in signal_data:
                update_data['name'] = signal_data['name']
            if 'latitude' in signal_data:
                update_data['latitude'] = signal_data['latitude']
            if 'longitude' in signal_data:
                update_data['longitude'] = signal_data['longitude']
            if 'zone_name' in signal_data:
                update_data['zone_name'] = signal_data['zone_name']
            if 'current_state' in signal_data:
                update_data['current_state'] = signal_data['current_state']
            if 'vehicle_count' in signal_data:
                update_data['vehicle_count'] = signal_data['vehicle_count']
            if 'congestion_level' in signal_data:
                update_data['congestion_level'] = signal_data['congestion_level']
            if 'signal_timing_ns' in signal_data:
                update_data['signal_timing_ns'] = signal_data['signal_timing_ns']
            if 'signal_timing_ew' in signal_data:
                update_data['signal_timing_ew'] = signal_data['signal_timing_ew']
            if 'is_adaptive' in signal_data:
                update_data['is_adaptive'] = signal_data['is_adaptive']
            if 'is_active' in signal_data:
                update_data['is_active'] = signal_data['is_active']
            if 'location' in signal_data:
                update_data['location'] = signal_data['location']
            
            # Don't manually set last_updated - let the database trigger handle it
            # If no trigger exists, uncomment this:
            # update_data['last_updated'] = datetime.now().isoformat()
            
            result = (self.supabase.table('traffic_signals')
                     .update(update_data)
                     .eq('id', signal_id)
                     .execute())
            return result.data[0] if result.data else None
            
        except Exception as e:
            print(f"Error updating signal {signal_id}: {e}")
            print(f"Data attempted: {update_data}")
            return None
    
    def delete_signal(self, signal_id: int) -> bool:
        """Delete a traffic signal from Supabase"""
        try:
            result = (self.supabase.table('traffic_signals')
                     .delete()
                     .eq('id', signal_id)
                     .execute())
            return True
            
        except Exception as e:
            print(f"Error deleting signal {signal_id}: {e}")
            return False


# Global instance
_supabase_service = None

def get_supabase_service() -> Optional[SupabaseService]:
    """Get the global Supabase service instance"""
    global _supabase_service
    
    if _supabase_service is None:
        try:
            _supabase_service = SupabaseService()
        except Exception as e:
            print(f"Failed to initialize Supabase service: {e}")
            return None
    
    return _supabase_service


def sync_django_to_supabase():
    """Sync all Django data to Supabase"""
    from processor.models_fallback import Zone, TrafficSignal, TrafficLog
    
    service = get_supabase_service()
    if not service:
        print("Supabase service not available")
        return False
    
    try:
        # Sync zones
        zones = Zone.objects.all()
        for zone in zones:
            zone_data = {
                'id': zone.id,
                'name': zone.name,
                'bounds_json': zone.bounds_json,
                'congestion_level': zone.congestion_level,
                'avg_speed': zone.avg_speed,
                'vehicle_density': zone.vehicle_density,
                'stats_json': zone.stats_json,
                'created_at': zone.created_at.isoformat() if zone.created_at else None
            }
            service.sync_traffic_zone(zone_data)
        
        # Sync signals
        signals = TrafficSignal.objects.all()
        for signal in signals:
            signal_data = {
                'id': signal.id,
                'name': signal.name,
                'latitude': signal.latitude,
                'longitude': signal.longitude,
                'zone_name': signal.zone.name if signal.zone else 'Unknown',
                'current_state': signal.current_state,
                'vehicle_count': signal.vehicle_count,
                'congestion_level': signal.congestion_level,
                'signal_timing_ns': signal.signal_timing_ns,
                'signal_timing_ew': signal.signal_timing_ew,
                'is_adaptive': signal.is_adaptive,
                'is_active': getattr(signal, 'is_active', True),
                'location': getattr(signal, 'location', ''),
                'last_updated': signal.updated_at.isoformat() if hasattr(signal, 'updated_at') and signal.updated_at else None,
                'created_at': signal.created_at.isoformat() if signal.created_at else None
            }
            service.sync_traffic_signal(signal_data)
        
        print(f"Synced {zones.count()} zones and {signals.count()} signals to Supabase")
        return True
        
    except Exception as e:
        print(f"Error syncing to Supabase: {e}")
        return False