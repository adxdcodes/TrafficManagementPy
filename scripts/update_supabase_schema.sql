-- SQL Script to Update Supabase Schema for Traffic Management System
-- Run this in your Supabase SQL Editor

-- ============================================
-- 1. Update traffic_signals table
-- ============================================

-- Add missing columns to traffic_signals
ALTER TABLE public.traffic_signals 
ADD COLUMN IF NOT EXISTS is_active boolean DEFAULT true,
ADD COLUMN IF NOT EXISTS location character varying(500),
ADD COLUMN IF NOT EXISTS updated_at timestamp without time zone DEFAULT now();

-- Add comment to clarify field usage
COMMENT ON COLUMN public.traffic_signals.location IS 'Full address or landmark description';
COMMENT ON COLUMN public.traffic_signals.is_active IS 'Whether the signal is currently operational';
COMMENT ON COLUMN public.traffic_signals.updated_at IS 'Last time the record was updated';

-- Create trigger to auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Drop trigger if exists and recreate
DROP TRIGGER IF EXISTS update_traffic_signals_updated_at ON public.traffic_signals;
CREATE TRIGGER update_traffic_signals_updated_at
    BEFORE UPDATE ON public.traffic_signals
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- 2. Update traffic_zones table
-- ============================================

-- Add zone_name as alias for name (for backward compatibility)
-- Or rename name to zone_name if preferred:
-- ALTER TABLE public.traffic_zones RENAME COLUMN name TO zone_name;

-- Add missing columns to traffic_zones
ALTER TABLE public.traffic_zones 
ADD COLUMN IF NOT EXISTS zone_name character varying,
ADD COLUMN IF NOT EXISTS description text,
ADD COLUMN IF NOT EXISTS latitude double precision,
ADD COLUMN IF NOT EXISTS longitude double precision,
ADD COLUMN IF NOT EXISTS updated_at timestamp without time zone DEFAULT now();

-- Copy name to zone_name if zone_name is null
UPDATE public.traffic_zones 
SET zone_name = name 
WHERE zone_name IS NULL;

-- Create trigger for traffic_zones
DROP TRIGGER IF EXISTS update_traffic_zones_updated_at ON public.traffic_zones;
CREATE TRIGGER update_traffic_zones_updated_at
    BEFORE UPDATE ON public.traffic_zones
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- 3. Add indexes for better performance
-- ============================================

-- Indexes for traffic_signals
CREATE INDEX IF NOT EXISTS idx_traffic_signals_is_active ON public.traffic_signals(is_active);
CREATE INDEX IF NOT EXISTS idx_traffic_signals_zone_name ON public.traffic_signals(zone_name);
CREATE INDEX IF NOT EXISTS idx_traffic_signals_location ON public.traffic_signals USING gin(to_tsvector('english', location));

-- Indexes for traffic_zones
CREATE INDEX IF NOT EXISTS idx_traffic_zones_zone_name ON public.traffic_zones(zone_name);
CREATE INDEX IF NOT EXISTS idx_traffic_zones_congestion ON public.traffic_zones(congestion_level);

-- Indexes for traffic_logs
CREATE INDEX IF NOT EXISTS idx_traffic_logs_signal_id ON public.traffic_logs(signal_id);
CREATE INDEX IF NOT EXISTS idx_traffic_logs_timestamp ON public.traffic_logs(timestamp DESC);

-- ============================================
-- 4. Add constraints and validations
-- ============================================

-- Add check constraints for valid enum values
ALTER TABLE public.traffic_signals
DROP CONSTRAINT IF EXISTS check_current_state,
ADD CONSTRAINT check_current_state 
CHECK (current_state IN ('unknown', 'red', 'yellow', 'green'));

ALTER TABLE public.traffic_signals
DROP CONSTRAINT IF EXISTS check_congestion_level,
ADD CONSTRAINT check_congestion_level 
CHECK (congestion_level IN ('low', 'medium', 'high'));

ALTER TABLE public.traffic_zones
DROP CONSTRAINT IF EXISTS check_zone_congestion_level,
ADD CONSTRAINT check_zone_congestion_level 
CHECK (congestion_level IN ('low', 'medium', 'high'));

-- Add check for valid coordinates
ALTER TABLE public.traffic_signals
DROP CONSTRAINT IF EXISTS check_valid_coordinates,
ADD CONSTRAINT check_valid_coordinates 
CHECK (latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180);

-- ============================================
-- 5. Enable Row Level Security (RLS) - Optional
-- ============================================

-- Uncomment if you want to enable RLS
-- ALTER TABLE public.traffic_signals ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE public.traffic_zones ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE public.traffic_logs ENABLE ROW LEVEL SECURITY;

-- Create policies (adjust as needed)
-- CREATE POLICY "Allow public read access" ON public.traffic_signals FOR SELECT USING (true);
-- CREATE POLICY "Allow authenticated inserts" ON public.traffic_signals FOR INSERT WITH CHECK (auth.role() = 'authenticated');

-- ============================================
-- 6. Verification Queries
-- ============================================

-- Run these to verify the changes:

-- Check traffic_signals structure
SELECT 
    column_name, 
    data_type, 
    is_nullable, 
    column_default
FROM information_schema.columns
WHERE table_schema = 'public' 
  AND table_name = 'traffic_signals'
ORDER BY ordinal_position;

-- Check traffic_zones structure
SELECT 
    column_name, 
    data_type, 
    is_nullable, 
    column_default
FROM information_schema.columns
WHERE table_schema = 'public' 
  AND table_name = 'traffic_zones'
ORDER BY ordinal_position;

-- Sample data check
SELECT id, name, zone_name, is_active, location, created_at, updated_at 
FROM public.traffic_signals 
LIMIT 5;

SELECT id, name, zone_name, description, congestion_level, latitude, longitude
FROM public.traffic_zones 
LIMIT 5;
