"""
Enhanced Supabase integration service for TrafficManagementPy
This service syncs traffic data between Django models and Supabase
"""

import os
from typing import Dict, List, Optional, Any
from django.conf import settings
from django.utils import timezone
import json

try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    print("Supabase client not installed. Install with: pip install supabase")


class SupabaseService:
    """Enhanced service to sync traffic data with Supabase"""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self.enabled = False
        
        # Check for environment variables
        supabase_url = os.environ.get('SUPABASE_URL', '')
        supabase_key = os.environ.get('SUPABASE_ANON_KEY', os.environ.get('SUPABASE_KEY', ''))
        
        if SUPABASE_AVAILABLE and supabase_url and supabase_key:
            try:
                self.client = create_client(supabase_url, supabase_key)
                self.enabled = True
                print("✅ Supabase client initialized successfully")
                print(f"   📡 Connected to: {supabase_url[:30]}...")
            except Exception as e:
                print(f"❌ Failed to initialize Supabase client: {e}")
                self.enabled = False
        else:
            if not SUPABASE_AVAILABLE:
                print("⚠️ Supabase client not installed. Run: pip install supabase")
            else:
                print("⚠️ Supabase not configured. Check SUPABASE_URL and SUPABASE_ANON_KEY in .env file")
    
    def is_enabled(self) -> bool:
        """Check if Supabase integration is enabled"""
        return self.enabled and self.client is not None
    
    def sync_zone_to_supabase(self, zone) -> bool:
        """Sync zone data to Supabase (works with fallback models)"""
        if not self.is_enabled():
            return False
        
        try:
            zone_data = {
                'id': zone.id,
                'name': zone.name,
                'bounds_json': zone.bounds_json,
                'congestion_level': zone.congestion_level,
                'avg_speed': float(zone.avg_speed),
                'vehicle_density': float(zone.vehicle_density),
                'stats_json': zone.stats_json,
                'last_updated': zone.last_updated.isoformat(),
                'created_at': zone.created_at.isoformat(),
            }
            
            result = self.client.table('raipur_zones').upsert(zone_data).execute()
            return True
        except Exception as e:
            print(f"Error syncing zone to Supabase: {e}")
            return False
    
    def sync_signal_to_supabase(self, signal) -> bool:
        """Sync traffic signal data to Supabase (works with fallback models)"""
        if not self.is_enabled():
            return False
        
        try:
            signal_data = {
                'id': signal.id,
                'name': signal.name,
                'latitude': float(signal.latitude),
                'longitude': float(signal.longitude),
                'zone_id': signal.zone.id,
                'zone_name': signal.zone.name,
                'current_state': signal.current_state,
                'vehicle_count': signal.vehicle_count,
                'congestion_level': signal.congestion_level,
                'signal_timing_ns': signal.signal_timing_ns,
                'signal_timing_ew': signal.signal_timing_ew,
                'yellow_duration': signal.yellow_duration,
                'all_red_duration': signal.all_red_duration,
                'is_adaptive': signal.is_adaptive,
                'camera_url': signal.camera_url,
                'last_updated': signal.last_updated.isoformat(),
                'created_at': signal.created_at.isoformat(),
            }
            
            result = self.client.table('raipur_signals').upsert(signal_data).execute()
            return True
        except Exception as e:
            print(f"Error syncing signal to Supabase: {e}")
            return False
    
    def sync_traffic_log_to_supabase(self, log_data: Dict) -> bool:
        """Sync traffic log to Supabase"""
        if not self.is_enabled():
            return False
        
        try:
            result = self.client.table('traffic_logs').insert(log_data).execute()
            return True
        except Exception as e:
            print(f"Error syncing traffic log to Supabase: {e}")
            return False
    
    def sync_vehicle_detection_to_supabase(self, detection_data: Dict) -> bool:
        """Sync vehicle detection to Supabase"""
        if not self.is_enabled():
            return False
        
        try:
            result = self.client.table('vehicle_detections').insert(detection_data).execute()
            return True
        except Exception as e:
            print(f"Error syncing vehicle detection to Supabase: {e}")
            return False
    
    def sync_all_zones(self) -> Dict[str, Any]:
        """Sync all zones to Supabase"""
        if not self.is_enabled():
            return {'success': False, 'message': 'Supabase not enabled'}
        
        try:
            from .models_fallback import Zone
            zones = Zone.objects.all()
            
            success_count = 0
            for zone in zones:
                if self.sync_zone_to_supabase(zone):
                    success_count += 1
            
            return {
                'success': True,
                'synced': success_count,
                'total': zones.count(),
                'message': f'Synced {success_count}/{zones.count()} zones'
            }
        except Exception as e:
            return {'success': False, 'message': f'Error: {e}'}
    
    def sync_all_signals(self) -> Dict[str, Any]:
        """Sync all traffic signals to Supabase"""
        if not self.is_enabled():
            return {'success': False, 'message': 'Supabase not enabled'}
        
        try:
            from .models_fallback import TrafficSignal
            signals = TrafficSignal.objects.all()
            
            success_count = 0
            for signal in signals:
                if self.sync_signal_to_supabase(signal):
                    success_count += 1
            
            return {
                'success': True,
                'synced': success_count,
                'total': signals.count(),
                'message': f'Synced {success_count}/{signals.count()} signals'
            }
        except Exception as e:
            return {'success': False, 'message': f'Error: {e}'}
    
    def get_realtime_data_from_supabase(self) -> Dict:
        """Get real-time traffic data from Supabase"""
        if not self.is_enabled():
            return {'signals': [], 'zones': [], 'error': 'Supabase not enabled'}
        
        try:
            # Get signals data
            signals_result = self.client.table('raipur_signals').select('*').execute()
            zones_result = self.client.table('raipur_zones').select('*').execute()
            
            return {
                'signals': signals_result.data if signals_result.data else [],
                'zones': zones_result.data if zones_result.data else [],
                'timestamp': timezone.now().isoformat(),
                'success': True
            }
        except Exception as e:
            print(f"Error fetching data from Supabase: {e}")
            return {'signals': [], 'zones': [], 'error': str(e), 'success': False}
        
        try:
            # Get signals
            signals_result = self.client.table('signals').select('*').execute()
            zones_result = self.client.table('zones').select('*').execute()
            
            return {
                'signals': signals_result.data,
                'zones': zones_result.data,
                'last_updated': timezone.now().isoformat()
            }
        except Exception as e:
            print(f"Error getting data from Supabase: {e}")
            return {'signals': [], 'zones': [], 'error': str(e)}
    
    def setup_supabase_tables(self) -> bool:
        """Setup Supabase tables with SQL commands"""
        if not self.is_enabled():
            return False
        
        try:
            # SQL commands to create tables in Supabase
            sql_commands = [
                """
                CREATE EXTENSION IF NOT EXISTS postgis;
                """,
                """
                CREATE TABLE IF NOT EXISTS zones (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    bounds GEOMETRY(POLYGON, 4326),
                    congestion_level TEXT DEFAULT 'low',
                    avg_speed FLOAT DEFAULT 0.0,
                    vehicle_density FLOAT DEFAULT 0.0,
                    stats_json JSONB,
                    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
                """,
                """
                CREATE TABLE IF NOT EXISTS signals (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    location GEOGRAPHY(POINT, 4326),
                    zone_id INTEGER REFERENCES zones(id),
                    current_state TEXT DEFAULT 'unknown',
                    vehicle_count INTEGER DEFAULT 0,
                    congestion_level TEXT DEFAULT 'low',
                    signal_timing_ns INTEGER DEFAULT 30,
                    signal_timing_ew INTEGER DEFAULT 30,
                    yellow_duration INTEGER DEFAULT 3,
                    all_red_duration INTEGER DEFAULT 2,
                    is_adaptive BOOLEAN DEFAULT true,
                    camera_url TEXT,
                    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
                """,
                """
                CREATE TABLE IF NOT EXISTS traffic_logs (
                    id SERIAL PRIMARY KEY,
                    signal_id INTEGER REFERENCES signals(id),
                    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    vehicle_count INTEGER,
                    congestion_index FLOAT,
                    avg_speed FLOAT DEFAULT 0.0,
                    signal_state TEXT,
                    metadata JSONB
                );
                """,
                """
                CREATE TABLE IF NOT EXISTS vehicle_detections (
                    id SERIAL PRIMARY KEY,
                    signal_id INTEGER REFERENCES signals(id),
                    detection_time TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    vehicle_type TEXT,
                    confidence FLOAT,
                    bbox_json JSONB,
                    direction TEXT DEFAULT 'unknown',
                    processed_by TEXT DEFAULT 'yolo_system'
                );
                """
            ]
            
            for sql in sql_commands:
                try:
                    result = self.client.rpc('execute_sql', {'sql': sql}).execute()
                    print(f"✅ SQL executed successfully")
                except Exception as e:
                    print(f"⚠️ SQL execution failed (table might already exist): {e}")
            
            return True
        except Exception as e:
            print(f"❌ Error setting up Supabase tables: {e}")
            return False


# Global instance
supabase_service = SupabaseService()


def sync_django_model_to_supabase(model_instance, model_type: str):
    """
    Helper function to sync Django model instances to Supabase
    """
    if not supabase_service.is_enabled():
        return False
    
    try:
        if model_type == 'zone':
            from .traffic_models import Zone
            if isinstance(model_instance, Zone):
                data = {
                    'id': model_instance.id,
                    'name': model_instance.name,
                    'congestion_level': model_instance.congestion_level,
                    'avg_speed': model_instance.avg_speed,
                    'vehicle_density': model_instance.vehicle_density,
                    'last_updated': model_instance.last_updated.isoformat(),
                    # Note: bounds geometry would need special handling
                }
                return supabase_service.sync_zone_to_supabase(data)
        
        elif model_type == 'signal':
            from .traffic_models import TrafficSignal
            if isinstance(model_instance, TrafficSignal):
                data = {
                    'id': model_instance.id,
                    'name': model_instance.name,
                    'zone_id': model_instance.zone.id if model_instance.zone else None,
                    'current_state': model_instance.current_state,
                    'vehicle_count': model_instance.vehicle_count,
                    'congestion_level': model_instance.congestion_level,
                    'signal_timing_ns': model_instance.signal_timing_ns,
                    'signal_timing_ew': model_instance.signal_timing_ew,
                    'camera_url': model_instance.camera_url,
                    'last_updated': model_instance.last_updated.isoformat(),
                    'location': model_instance.location,  # Will be converted in sync method
                }
                return supabase_service.sync_signal_to_supabase(data)
        
        elif model_type == 'traffic_log':
            from .traffic_models import TrafficLog
            if isinstance(model_instance, TrafficLog):
                data = {
                    'signal_id': model_instance.signal.id,
                    'timestamp': model_instance.timestamp.isoformat(),
                    'vehicle_count': model_instance.vehicle_count,
                    'congestion_index': model_instance.congestion_index,
                    'avg_speed': model_instance.avg_speed,
                    'signal_state': model_instance.signal_state,
                    'metadata': model_instance.metadata,
                }
                return supabase_service.sync_traffic_log_to_supabase(data)
        
        elif model_type == 'vehicle_detection':
            from .traffic_models import VehicleDetection
            if isinstance(model_instance, VehicleDetection):
                data = {
                    'signal_id': model_instance.signal.id,
                    'detection_time': model_instance.detection_time.isoformat(),
                    'vehicle_type': model_instance.vehicle_type,
                    'confidence': model_instance.confidence,
                    'bbox_json': model_instance.bbox_json,
                    'direction': model_instance.direction,
                    'processed_by': model_instance.processed_by,
                }
                return supabase_service.sync_vehicle_detection_to_supabase(data)
    
    except Exception as e:
        print(f"Error syncing {model_type} to Supabase: {e}")
        return False
    
    return False