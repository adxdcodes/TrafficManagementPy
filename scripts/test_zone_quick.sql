-- Quick test: Add coordinates to existing zones in Supabase
-- Run this in your Supabase SQL Editor
-- This script ONLY updates existing zones, does not insert new ones

-- First, make sure columns exist
ALTER TABLE public.traffic_zones 
ADD COLUMN IF NOT EXISTS latitude double precision,
ADD COLUMN IF NOT EXISTS longitude double precision;

-- Update existing zones with coordinates
UPDATE public.traffic_zones 
SET 
    zone_name = COALESCE(zone_name, name),
    latitude = CASE name
        WHEN 'Railway Station Junction' THEN 21.2497
        WHEN 'City Center Mall Area' THEN 21.2379
        WHEN 'Hospital Road Junction' THEN 21.2458
        WHEN 'Airport Access Road' THEN 21.2677
        WHEN 'NIT Raipur Gate' THEN 21.2336
        WHEN 'Telibandha Lake Circle' THEN 21.2144
        WHEN 'Marine Drive Junction' THEN 21.2514
        WHEN 'GE Road Commercial Strip' THEN 21.2450
        ELSE latitude
    END,
    longitude = CASE name
        WHEN 'Railway Station Junction' THEN 81.6295
        WHEN 'City Center Mall Area' THEN 81.6337
        WHEN 'Hospital Road Junction' THEN 81.6120
        WHEN 'Airport Access Road' THEN 81.6261
        WHEN 'NIT Raipur Gate' THEN 81.6461
        WHEN 'Telibandha Lake Circle' THEN 81.6736
        WHEN 'Marine Drive Junction' THEN 81.6296
        WHEN 'GE Road Commercial Strip' THEN 81.6380
        ELSE longitude
    END,
    description = CASE name
        WHEN 'Railway Station Junction' THEN 'High traffic area near Raipur Railway Station with multiple signal points'
        WHEN 'City Center Mall Area' THEN 'Commercial zone with shopping complexes and high pedestrian traffic'
        WHEN 'Hospital Road Junction' THEN 'Medical district with ambulance priority routes'
        WHEN 'Airport Access Road' THEN 'Main access route to Swami Vivekananda Airport'
        WHEN 'NIT Raipur Gate' THEN 'Educational institution entrance with peak morning/evening traffic'
        WHEN 'Telibandha Lake Circle' THEN 'Popular recreational area with weekend congestion'
        WHEN 'Marine Drive Junction' THEN 'Lakeside promenade with heavy evening traffic'
        WHEN 'GE Road Commercial Strip' THEN 'Major commercial corridor with continuous traffic flow'
        ELSE description
    END,
    congestion_level = CASE name
        WHEN 'Railway Station Junction' THEN 'high'
        WHEN 'City Center Mall Area' THEN 'medium'
        WHEN 'Hospital Road Junction' THEN 'medium'
        WHEN 'Airport Access Road' THEN 'low'
        WHEN 'NIT Raipur Gate' THEN 'medium'
        WHEN 'Telibandha Lake Circle' THEN 'low'
        WHEN 'Marine Drive Junction' THEN 'high'
        WHEN 'GE Road Commercial Strip' THEN 'high'
        ELSE congestion_level
    END,
    avg_speed = CASE name
        WHEN 'Railway Station Junction' THEN 18.5
        WHEN 'City Center Mall Area' THEN 25.3
        WHEN 'Hospital Road Junction' THEN 22.8
        WHEN 'Airport Access Road' THEN 45.2
        WHEN 'NIT Raipur Gate' THEN 28.5
        WHEN 'Telibandha Lake Circle' THEN 35.0
        WHEN 'Marine Drive Junction' THEN 15.8
        WHEN 'GE Road Commercial Strip' THEN 20.2
        ELSE avg_speed
    END,
    vehicle_density = CASE name
        WHEN 'Railway Station Junction' THEN 85
        WHEN 'City Center Mall Area' THEN 62
        WHEN 'Hospital Road Junction' THEN 58
        WHEN 'Airport Access Road' THEN 35
        WHEN 'NIT Raipur Gate' THEN 48
        WHEN 'Telibandha Lake Circle' THEN 42
        WHEN 'Marine Drive Junction' THEN 92
        WHEN 'GE Road Commercial Strip' THEN 78
        ELSE vehicle_density
    END;

-- Verify the zones now have coordinates
SELECT 
    id, 
    name, 
    zone_name, 
    latitude, 
    longitude, 
    congestion_level,
    avg_speed,
    vehicle_density,
    description
FROM public.traffic_zones 
ORDER BY id;

