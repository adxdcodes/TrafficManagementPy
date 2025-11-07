-- Fix coordinates for current zones - proper Raipur coordinates
-- Run this in your Supabase SQL Editor

UPDATE public.traffic_zones 
SET 
    latitude = CASE name
        WHEN 'Civil Lines' THEN 21.2544
        WHEN 'Pandri' THEN 21.2167
        WHEN 'Shankar Nagar' THEN 21.2311
        WHEN 'Telibandha' THEN 21.2144
        WHEN 'Kota' THEN 21.2708
        ELSE latitude
    END,
    longitude = CASE name
        WHEN 'Civil Lines' THEN 81.6296
        WHEN 'Pandri' THEN 81.6381
        WHEN 'Shankar Nagar' THEN 81.6708
        WHEN 'Telibandha' THEN 81.6736
        WHEN 'Kota' THEN 81.6458
        ELSE longitude
    END
WHERE name IN ('Civil Lines', 'Pandri', 'Shankar Nagar', 'Telibandha', 'Kota');

-- Also update any rows with invalid coordinates (outside Raipur area)
UPDATE public.traffic_zones 
SET 
    latitude = 21.2514,
    longitude = 81.6091
WHERE latitude < 20 OR latitude > 23 OR longitude < 80 OR longitude > 84;

-- Verify all zones now have proper Raipur coordinates
SELECT 
    name, 
    latitude, 
    longitude,
    CASE 
        WHEN latitude BETWEEN 21.0 AND 21.5 AND longitude BETWEEN 81.3 AND 82.0 THEN '✅ Valid Raipur coordinates'
        ELSE '❌ Invalid coordinates'
    END as coordinate_status
FROM public.traffic_zones 
ORDER BY name;