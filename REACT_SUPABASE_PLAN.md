# 🚦 Raipur Traffic Management - Django + PostGIS Expansion Plan

## 📋 Project Overview

This document outlines the expansion of the existing **TrafficManagementPy** system to include a comprehensive congestion-monitoring dashboard for Raipur, Chhattisgarh using **Django** backend with **PostGIS** for geographic data and modern JavaScript frontend.

## 🏗️ Architecture Overview

### Current System (Django Backend)
- **Video Processing**: 4-channel dashboard with YOLO detection
- **Real-time Processing**: WebSocket-based camera stream analysis
- **Database**: Django models (VideoJob, Camera)
- **API**: Django REST Framework endpoints

### New System Addition (Django + PostGIS)
- **Frontend**: Django templates with modern JavaScript (Leaflet.js, Chart.js)
- **Database**: PostgreSQL with PostGIS extension via Django GeoDjango
- **Map Integration**: OpenStreetMap with Leaflet.js
- **Real-time Updates**: Django Channels WebSocket + AJAX polling

## 🎯 Implementation Phases

### Phase 1: Landing Page & Navigation Hub ✅
**Status**: COMPLETED
- Created modern landing page (`templates/landing.html`)
- Updated URL routing to serve landing page at root (`/`)
- Video dashboard moved to `/dashboard/`
- Navigation structure: Home → Dashboard → Map → Analytics

### Phase 2: React Application Setup
**Goal**: Create React app with Supabase foundation

#### 2.1 Create React Application
```bash
# In project root
npx create-react-app raipur-traffic-dashboard
cd raipur-traffic-dashboard

# Install core dependencies
npm install @supabase/supabase-js
npm install react-router-dom
npm install react-leaflet leaflet
npm install @mui/material @emotion/react @emotion/styled
npm install recharts  # For charts/analytics
```

#### 2.2 Project Structure
```
raipur-traffic-dashboard/
├── public/
│   ├── Videos/           # Traffic camera video files
│   └── index.html
├── src/
│   ├── components/
│   │   ├── Map/
│   │   │   ├── RaipurMap.js
│   │   │   ├── SignalMarker.js
│   │   │   └── CongestionOverlay.js
│   │   ├── Dashboard/
│   │   │   ├── ZoneCard.js
│   │   │   ├── StatsPanel.js
│   │   │   └── VideoPlayer.js
│   │   └── Common/
│   │       ├── Header.js
│   │       └── Navigation.js
│   ├── services/
│   │   ├── supabase.js
│   │   └── trafficAPI.js
│   ├── pages/
│   │   ├── MapView.js
│   │   ├── Dashboard.js
│   │   └── Analytics.js
│   └── App.js
```

#### 2.3 Environment Setup
```env
# .env.local
REACT_APP_SUPABASE_URL=your_supabase_url
REACT_APP_SUPABASE_ANON_KEY=your_supabase_anon_key
REACT_APP_DJANGO_API_URL=http://127.0.0.1:8000/api
```

### Phase 3: Supabase Database Design

#### 3.1 Enable PostGIS Extension
```sql
-- In Supabase SQL Editor
CREATE EXTENSION IF NOT EXISTS postgis;
```

#### 3.2 Create Database Tables
```sql
-- Traffic Signals Table
CREATE TABLE signals (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    location GEOGRAPHY(POINT, 4326),  -- Lat/Lon coordinates
    zone_id INTEGER REFERENCES zones(id),
    current_state TEXT DEFAULT 'unknown', -- 'red', 'green', 'yellow'
    vehicle_count INTEGER DEFAULT 0,
    congestion_level TEXT DEFAULT 'low', -- 'low', 'medium', 'high'
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    signal_timing_ns INTEGER DEFAULT 30, -- North-South green duration (seconds)
    signal_timing_ew INTEGER DEFAULT 30, -- East-West green duration (seconds)
    is_adaptive BOOLEAN DEFAULT true,
    camera_url TEXT, -- Link to camera feed
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Traffic Zones Table
CREATE TABLE zones (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    bounds GEOMETRY(POLYGON, 4326), -- Zone boundary polygon
    congestion_level TEXT DEFAULT 'low',
    avg_speed FLOAT DEFAULT 0.0,
    vehicle_density FLOAT DEFAULT 0.0,
    stats_json JSONB, -- Additional statistics
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Traffic Logs Table (Historical Data)
CREATE TABLE traffic_logs (
    id SERIAL PRIMARY KEY,
    signal_id INTEGER REFERENCES signals(id),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    vehicle_count INTEGER,
    congestion_index FLOAT,
    avg_speed FLOAT,
    signal_state TEXT,
    metadata JSONB -- Additional detection data
);

-- Real-time Vehicle Detections
CREATE TABLE vehicle_detections (
    id SERIAL PRIMARY KEY,
    signal_id INTEGER REFERENCES signals(id),
    detection_time TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    vehicle_type TEXT, -- 'car', 'truck', 'bus', 'motorcycle'
    confidence FLOAT,
    bbox_json JSONB, -- Bounding box coordinates
    direction TEXT, -- 'north', 'south', 'east', 'west'
    processed_by TEXT DEFAULT 'yolo_system'
);
```

#### 3.3 Sample Data for Raipur
```sql
-- Insert Raipur zones
INSERT INTO zones (name, bounds, congestion_level) VALUES 
('Civil Lines', ST_GeomFromText('POLYGON((81.6057 21.2497, 81.6157 21.2497, 81.6157 21.2597, 81.6057 21.2597, 81.6057 21.2497))', 4326), 'medium'),
('Pandri', ST_GeomFromText('POLYGON((81.5957 21.2297, 81.6057 21.2297, 81.6057 21.2397, 81.5957 21.2397, 81.5957 21.2297))', 4326), 'low'),
('Shankar Nagar', ST_GeomFromText('POLYGON((81.6157 21.2597, 81.6257 21.2597, 81.6257 21.2697, 81.6157 21.2697, 81.6157 21.2597))', 4326), 'high');

-- Insert major traffic signals in Raipur
INSERT INTO signals (name, location, zone_id, current_state, vehicle_count) VALUES 
('GE Road - Ring Road Junction', ST_GeogFromText('POINT(81.6091 21.2514)'), 1, 'green', 15),
('Pandri Main Road', ST_GeogFromText('POINT(81.6007 21.2347)'), 2, 'red', 8),
('Civil Lines Square', ST_GeogFromText('POINT(81.6107 21.2547)'), 1, 'yellow', 22),
('Shankar Nagar Chowk', ST_GeogFromText('POINT(81.6207 21.2647)'), 3, 'green', 31);
```

### Phase 4: React Components Development

#### 4.1 Supabase Service Setup
```javascript
// src/services/supabase.js
import { createClient } from '@supabase/supabase-js';

const supabaseUrl = process.env.REACT_APP_SUPABASE_URL;
const supabaseKey = process.env.REACT_APP_SUPABASE_ANON_KEY;

export const supabase = createClient(supabaseUrl, supabaseKey);

// Traffic data services
export const trafficService = {
  // Get all signals with locations
  async getSignals() {
    const { data, error } = await supabase
      .from('signals')
      .select(`
        *,
        zones (name, congestion_level)
      `);
    return { data, error };
  },

  // Get all zones
  async getZones() {
    const { data, error } = await supabase
      .from('zones')
      .select('*');
    return { data, error };
  },

  // Subscribe to real-time signal updates
  subscribeToSignals(callback) {
    return supabase
      .channel('signals')
      .on('postgres_changes', {
        event: '*',
        schema: 'public',
        table: 'signals'
      }, callback)
      .subscribe();
  },

  // Update signal data
  async updateSignal(id, updates) {
    const { data, error } = await supabase
      .from('signals')
      .update(updates)
      .eq('id', id);
    return { data, error };
  }
};
```

#### 4.2 Interactive Map Component
```javascript
// src/components/Map/RaipurMap.js
import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polygon } from 'react-leaflet';
import { trafficService } from '../../services/supabase';
import SignalMarker from './SignalMarker';
import 'leaflet/dist/leaflet.css';

// Raipur coordinates
const RAIPUR_CENTER = [21.2514, 81.6091];
const RAIPUR_ZOOM = 12;

const RaipurMap = ({ onSignalClick }) => {
  const [signals, setSignals] = useState([]);
  const [zones, setZones] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadMapData();
    
    // Subscribe to real-time updates
    const subscription = trafficService.subscribeToSignals((payload) => {
      console.log('Signal updated:', payload);
      // Update signals state with new data
      loadMapData();
    });

    return () => {
      subscription.unsubscribe();
    };
  }, []);

  const loadMapData = async () => {
    try {
      const [signalsResult, zonesResult] = await Promise.all([
        trafficService.getSignals(),
        trafficService.getZones()
      ]);

      if (signalsResult.data) setSignals(signalsResult.data);
      if (zonesResult.data) setZones(zonesResult.data);
    } catch (error) {
      console.error('Error loading map data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getZoneColor = (congestionLevel) => {
    switch (congestionLevel) {
      case 'high': return '#ef4444';
      case 'medium': return '#f59e0b';
      case 'low': return '#10b981';
      default: return '#6b7280';
    }
  };

  return (
    <div style={{ height: '600px', width: '100%' }}>
      <MapContainer center={RAIPUR_CENTER} zoom={RAIPUR_ZOOM} style={{ height: '100%' }}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        
        {/* Render zone polygons */}
        {zones.map(zone => (
          <Polygon
            key={zone.id}
            positions={convertGeometryToLatLng(zone.bounds)}
            pathOptions={{ 
              color: getZoneColor(zone.congestion_level),
              fillOpacity: 0.2,
              weight: 2
            }}
          >
            <Popup>
              <div>
                <h3>{zone.name}</h3>
                <p>Congestion: {zone.congestion_level}</p>
                <p>Avg Speed: {zone.avg_speed || 'N/A'} km/h</p>
              </div>
            </Popup>
          </Polygon>
        ))}

        {/* Render traffic signals */}
        {signals.map(signal => (
          <SignalMarker
            key={signal.id}
            signal={signal}
            onClick={() => onSignalClick && onSignalClick(signal)}
          />
        ))}
      </MapContainer>
      
      {loading && (
        <div style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%)' }}>
          Loading map data...
        </div>
      )}
    </div>
  );
};

// Helper function to convert PostGIS geometry to Leaflet format
const convertGeometryToLatLng = (geometry) => {
  // This would need to parse the PostGIS geometry format
  // For now, return sample coordinates
  return [[21.2497, 81.6057], [21.2497, 81.6157], [21.2597, 81.6157], [21.2597, 81.6057]];
};

export default RaipurMap;
```

#### 4.3 Zone Dashboard Component
```javascript
// src/components/Dashboard/ZoneCard.js
import React from 'react';
import { Card, CardContent, Typography, Chip, Box } from '@mui/material';
import { Traffic, Speed, Timer } from '@mui/icons-material';

const ZoneCard = ({ zone, onClick }) => {
  const getCongestionColor = (level) => {
    switch (level) {
      case 'high': return 'error';
      case 'medium': return 'warning';
      case 'low': return 'success';
      default: return 'default';
    }
  };

  return (
    <Card 
      sx={{ 
        minWidth: 275, 
        cursor: 'pointer',
        '&:hover': { elevation: 8 }
      }}
      onClick={() => onClick && onClick(zone)}
    >
      <CardContent>
        <Typography variant="h5" component="div" gutterBottom>
          {zone.name}
        </Typography>
        
        <Box display="flex" alignItems="center" gap={1} mb={2}>
          <Traffic />
          <Chip 
            label={`${zone.congestion_level} congestion`}
            color={getCongestionColor(zone.congestion_level)}
            size="small"
          />
        </Box>

        <Box display="flex" justifyContent="space-between" mt={2}>
          <Box textAlign="center">
            <Speed />
            <Typography variant="h6">{zone.avg_speed || 0}</Typography>
            <Typography variant="caption">km/h avg</Typography>
          </Box>
          
          <Box textAlign="center">
            <Traffic />
            <Typography variant="h6">{zone.vehicle_density || 0}</Typography>
            <Typography variant="caption">vehicles</Typography>
          </Box>
          
          <Box textAlign="center">
            <Timer />
            <Typography variant="h6">2m</Typography>
            <Typography variant="caption">ago</Typography>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );
};

export default ZoneCard;
```

### Phase 5: Django-Supabase Integration

#### 5.1 Django Management Command
```python
# management/commands/sync_traffic_data.py
from django.core.management.base import BaseCommand
from supabase import create_client, Client
from processor.models import VideoJob
import json
import os

class Command(BaseCommand):
    help = 'Sync traffic detection results to Supabase'
    
    def __init__(self):
        self.supabase: Client = create_client(
            os.getenv('SUPABASE_URL'),
            os.getenv('SUPABASE_KEY')
        )
    
    def handle(self, *args, **options):
        # Get recent completed jobs
        recent_jobs = VideoJob.objects.filter(
            status='success',
            finished_at__isnull=False
        ).order_by('-finished_at')[:10]
        
        for job in recent_jobs:
            if job.result_json:
                self.sync_job_results(job)
    
    def sync_job_results(self, job):
        """Sync individual job results to Supabase"""
        try:
            # Extract vehicle detection data
            detections = job.result_json.get('detections', [])
            vehicle_count = len(detections)
            
            # Update signal data (assuming job has associated signal)
            signal_data = {
                'vehicle_count': vehicle_count,
                'congestion_level': self.calculate_congestion(vehicle_count),
                'last_updated': job.finished_at.isoformat()
            }
            
            # Insert into Supabase
            result = self.supabase.table('signals').update(signal_data).eq('id', 1).execute()
            
            self.stdout.write(f'Synced job {job.id} - {vehicle_count} vehicles detected')
            
        except Exception as e:
            self.stderr.write(f'Error syncing job {job.id}: {str(e)}')
    
    def calculate_congestion(self, vehicle_count):
        """Calculate congestion level based on vehicle count"""
        if vehicle_count > 25:
            return 'high'
        elif vehicle_count > 10:
            return 'medium'
        else:
            return 'low'
```

#### 5.2 Celery Task for Real-time Updates
```python
# processor/tasks.py (add to existing file)
from supabase import create_client
import os

@shared_task
def update_supabase_signal_data(signal_id, vehicle_count, detections):
    """Update Supabase with real-time detection results"""
    try:
        supabase = create_client(
            os.getenv('SUPABASE_URL'),
            os.getenv('SUPABASE_KEY')
        )
        
        # Calculate congestion metrics
        congestion_level = 'high' if vehicle_count > 25 else 'medium' if vehicle_count > 10 else 'low'
        
        # Update signal
        signal_update = supabase.table('signals').update({
            'vehicle_count': vehicle_count,
            'congestion_level': congestion_level,
            'last_updated': 'now()'
        }).eq('id', signal_id).execute()
        
        # Insert detection records
        for detection in detections:
            detection_record = {
                'signal_id': signal_id,
                'vehicle_type': detection.get('class_name', 'unknown'),
                'confidence': detection.get('confidence', 0.0),
                'bbox_json': detection.get('bbox', {}),
                'detection_time': 'now()'
            }
            
            supabase.table('vehicle_detections').insert(detection_record).execute()
        
        return {'status': 'success', 'updated_signal': signal_id}
        
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
```

### Phase 6: Adaptive Signal Control Algorithm

#### 6.1 Signal Timing Algorithm
```python
# services/adaptive_signals.py
import math
from typing import Dict, List
from dataclasses import dataclass

@dataclass
class SignalTiming:
    north_south_green: int
    east_west_green: int
    yellow_duration: int = 3
    all_red_duration: int = 2

class AdaptiveSignalController:
    def __init__(self):
        self.min_green_time = 15  # Minimum green duration
        self.max_green_time = 60  # Maximum green duration
        self.base_cycle_time = 90  # Base cycle duration
    
    def calculate_optimal_timing(self, traffic_data: Dict) -> SignalTiming:
        """
        Calculate optimal signal timing based on traffic volume
        
        Args:
            traffic_data: {
                'north_south_count': int,
                'east_west_count': int,
                'peak_hour_factor': float,
                'pedestrian_demand': bool
            }
        """
        ns_count = traffic_data.get('north_south_count', 0)
        ew_count = traffic_data.get('east_west_count', 0)
        total_count = ns_count + ew_count
        
        if total_count == 0:
            # Default timing when no traffic
            return SignalTiming(30, 30)
        
        # Calculate proportional green times
        ns_ratio = ns_count / total_count
        ew_ratio = ew_count / total_count
        
        # Available green time (cycle - yellow - all_red times)
        available_green = self.base_cycle_time - (2 * 3) - (2 * 2)  # 78 seconds
        
        # Distribute green time proportionally
        ns_green = max(self.min_green_time, 
                      min(self.max_green_time, 
                          int(available_green * ns_ratio)))
        
        ew_green = max(self.min_green_time,
                      min(self.max_green_time,
                          int(available_green * ew_ratio)))
        
        # Adjust if total exceeds available time
        total_calculated = ns_green + ew_green
        if total_calculated > available_green:
            adjustment_factor = available_green / total_calculated
            ns_green = int(ns_green * adjustment_factor)
            ew_green = int(ew_green * adjustment_factor)
        
        return SignalTiming(ns_green, ew_green)
    
    def apply_adaptive_logic(self, signal_id: int, detection_data: List[Dict]):
        """Apply adaptive signal control based on real-time detection"""
        # Group detections by direction
        direction_counts = {'north': 0, 'south': 0, 'east': 0, 'west': 0}
        
        for detection in detection_data:
            direction = detection.get('direction', 'unknown')
            if direction in direction_counts:
                direction_counts[direction] += 1
        
        # Combine opposing directions
        ns_count = direction_counts['north'] + direction_counts['south']
        ew_count = direction_counts['east'] + direction_counts['west']
        
        # Calculate new timing
        traffic_data = {
            'north_south_count': ns_count,
            'east_west_count': ew_count,
            'peak_hour_factor': self.get_peak_hour_factor(),
            'pedestrian_demand': False  # Would integrate with pedestrian sensors
        }
        
        new_timing = self.calculate_optimal_timing(traffic_data)
        
        # Update signal timing in database
        self.update_signal_timing(signal_id, new_timing)
        
        return new_timing
    
    def get_peak_hour_factor(self) -> float:
        """Get current peak hour factor based on time of day"""
        from datetime import datetime
        
        current_hour = datetime.now().hour
        
        # Morning peak: 7-9 AM
        if 7 <= current_hour <= 9:
            return 1.3
        # Evening peak: 5-7 PM
        elif 17 <= current_hour <= 19:
            return 1.4
        # Regular hours
        else:
            return 1.0
    
    def update_signal_timing(self, signal_id: int, timing: SignalTiming):
        """Update signal timing in Supabase"""
        try:
            from supabase import create_client
            import os
            
            supabase = create_client(
                os.getenv('SUPABASE_URL'),
                os.getenv('SUPABASE_KEY')
            )
            
            update_data = {
                'signal_timing_ns': timing.north_south_green,
                'signal_timing_ew': timing.east_west_green,
                'last_updated': 'now()'
            }
            
            result = supabase.table('signals').update(update_data).eq('id', signal_id).execute()
            
            print(f"Updated signal {signal_id}: NS={timing.north_south_green}s, EW={timing.east_west_green}s")
            
        except Exception as e:
            print(f"Error updating signal timing: {e}")
```

## 🚀 Deployment Strategy

### Development Environment
1. **Django Backend**: Continue using existing setup (localhost:8000)
2. **React Frontend**: Run on localhost:3000 during development
3. **Supabase**: Cloud-hosted PostgreSQL database
4. **Integration**: CORS configuration for cross-origin requests

### Production Deployment
1. **Django + React**: Serve React build files through Django static files
2. **Database**: Supabase production database
3. **Real-time**: WebSocket connections for both Django Channels and Supabase
4. **Caching**: Redis for Django, Supabase built-in caching

## 📊 Expected Benefits

### Technical Advantages
- **Scalability**: Supabase handles database scaling automatically
- **Real-time**: Built-in subscriptions for live updates
- **Geographic Queries**: PostGIS extension for spatial operations
- **Modern UI**: React components with Material-UI
- **Mobile-Ready**: Responsive design with touch-friendly controls

### Traffic Management Benefits
- **Adaptive Control**: Signal timing adjusts to real traffic conditions
- **Visual Monitoring**: Interactive map shows congestion in real-time
- **Data-Driven Decisions**: Historical analytics for traffic planning
- **Reduced Congestion**: Optimized signal timing reduces wait times
- **Scalable System**: Easy to add new intersections and zones

## 📝 Next Steps

1. **Complete Landing Page** ✅ (Done)
2. **Set up React Application** (Next priority)
3. **Configure Supabase Database** (Parallel with React setup)
4. **Implement Map Components** (After database is ready)
5. **Integrate Django Backend** (Connect existing YOLO results)
6. **Deploy Adaptive Signal Logic** (Final phase)

---

**🎯 Goal**: Transform Raipur traffic management from reactive monitoring to proactive, AI-driven adaptive control system using modern web technologies and real-time data processing.

**📍 Target**: Smart city traffic infrastructure for Raipur, Chhattisgarh with scalable, data-driven congestion management.