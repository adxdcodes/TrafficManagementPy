from django.core.management.base import BaseCommand
from django.contrib.gis.geos import Point, Polygon
from processor.traffic_models import Zone, TrafficSignal, AdaptiveSignalRule
from django.utils import timezone


class Command(BaseCommand):
    help = 'Populate database with Raipur traffic zones and signals'
    
    def handle(self, *args, **options):
        self.stdout.write('Setting up Raipur traffic management data...')
        
        # Create traffic zones
        self.create_zones()
        
        # Create traffic signals
        self.create_signals()
        
        # Create adaptive signal rules
        self.create_adaptive_rules()
        
        self.stdout.write(
            self.style.SUCCESS('Successfully set up Raipur traffic data!')
        )
    
    def create_zones(self):
        """Create traffic management zones for Raipur"""
        zones_data = [
            {
                'name': 'Civil Lines',
                'bounds': [
                    [81.6057, 21.2497],
                    [81.6157, 21.2497], 
                    [81.6157, 21.2597],
                    [81.6057, 21.2597],
                    [81.6057, 21.2497]
                ],
                'congestion_level': 'medium',
                'avg_speed': 25.0
            },
            {
                'name': 'Pandri',
                'bounds': [
                    [81.5957, 21.2297],
                    [81.6057, 21.2297],
                    [81.6057, 21.2397], 
                    [81.5957, 21.2397],
                    [81.5957, 21.2297]
                ],
                'congestion_level': 'low',
                'avg_speed': 35.0
            },
            {
                'name': 'Shankar Nagar',
                'bounds': [
                    [81.6157, 21.2597],
                    [81.6257, 21.2597],
                    [81.6257, 21.2697],
                    [81.6157, 21.2697],
                    [81.6157, 21.2597]
                ],
                'congestion_level': 'high',
                'avg_speed': 15.0
            },
            {
                'name': 'Telibandha',
                'bounds': [
                    [81.6357, 21.2197],
                    [81.6457, 21.2197],
                    [81.6457, 21.2297],
                    [81.6357, 21.2297],
                    [81.6357, 21.2197]
                ],
                'congestion_level': 'medium',
                'avg_speed': 28.0
            },
            {
                'name': 'Raipur Junction Area',
                'bounds': [
                    [81.6057, 21.2397],
                    [81.6157, 21.2397],
                    [81.6157, 21.2497],
                    [81.6057, 21.2497],
                    [81.6057, 21.2397]
                ],
                'congestion_level': 'high',
                'avg_speed': 18.0
            }
        ]
        
        for zone_data in zones_data:
            # Convert coordinates to Polygon
            coords = [(coord[0], coord[1]) for coord in zone_data['bounds']]
            polygon = Polygon(coords)
            
            zone, created = Zone.objects.get_or_create(
                name=zone_data['name'],
                defaults={
                    'bounds': polygon,
                    'congestion_level': zone_data['congestion_level'],
                    'avg_speed': zone_data['avg_speed'],
                    'vehicle_density': 0.0,
                    'last_updated': timezone.now()
                }
            )
            
            if created:
                self.stdout.write(f'Created zone: {zone.name}')
            else:
                self.stdout.write(f'Zone already exists: {zone.name}')
    
    def create_signals(self):
        """Create traffic signals for major intersections in Raipur"""
        signals_data = [
            {
                'name': 'GE Road - Ring Road Junction',
                'location': [81.6091, 21.2514],
                'zone_name': 'Civil Lines',
                'current_state': 'green',
                'vehicle_count': 15,
                'camera_url': '/media/vids/1.mp4'
            },
            {
                'name': 'Pandri Main Road Signal',
                'location': [81.6007, 21.2347],
                'zone_name': 'Pandri', 
                'current_state': 'red',
                'vehicle_count': 8,
                'camera_url': '/media/vids/2.mp4'
            },
            {
                'name': 'Civil Lines Square',
                'location': [81.6107, 21.2547],
                'zone_name': 'Civil Lines',
                'current_state': 'yellow',
                'vehicle_count': 22,
                'camera_url': '/media/vids/3.mp4'
            },
            {
                'name': 'Shankar Nagar Chowk',
                'location': [81.6207, 21.2647],
                'zone_name': 'Shankar Nagar',
                'current_state': 'green',
                'vehicle_count': 31,
                'camera_url': '/media/vids/4.mp4'
            },
            {
                'name': 'Telibandha T-Point',
                'location': [81.6407, 21.2247],
                'zone_name': 'Telibandha',
                'current_state': 'red',
                'vehicle_count': 18,
                'camera_url': '/media/vids/1.mp4'
            },
            {
                'name': 'Railway Station Road',
                'location': [81.6057, 21.2447],
                'zone_name': 'Raipur Junction Area',
                'current_state': 'green',
                'vehicle_count': 25,
                'camera_url': '/media/vids/2.mp4'
            },
            {
                'name': 'Sector 1 Main Gate',
                'location': [81.6257, 21.2747],
                'zone_name': 'Shankar Nagar',
                'current_state': 'yellow',
                'vehicle_count': 12,
                'camera_url': '/media/vids/3.mp4'
            },
            {
                'name': 'Mowa Chowk',
                'location': [81.5957, 21.2197],
                'zone_name': 'Pandri',
                'current_state': 'green',
                'vehicle_count': 6,
                'camera_url': '/media/vids/4.mp4'
            }
        ]
        
        for signal_data in signals_data:
            # Get the zone
            try:
                zone = Zone.objects.get(name=signal_data['zone_name'])
            except Zone.DoesNotExist:
                self.stdout.write(f'Zone not found: {signal_data["zone_name"]}')
                continue
            
            # Create point from coordinates
            point = Point(signal_data['location'][0], signal_data['location'][1])
            
            # Calculate congestion level based on vehicle count
            vehicle_count = signal_data['vehicle_count']
            if vehicle_count > 25:
                congestion_level = 'high'
            elif vehicle_count > 10:
                congestion_level = 'medium'
            else:
                congestion_level = 'low'
            
            signal, created = TrafficSignal.objects.get_or_create(
                name=signal_data['name'],
                defaults={
                    'location': point,
                    'zone': zone,
                    'current_state': signal_data['current_state'],
                    'vehicle_count': vehicle_count,
                    'congestion_level': congestion_level,
                    'signal_timing_ns': 35,  # Default 35 seconds
                    'signal_timing_ew': 30,  # Default 30 seconds
                    'camera_url': signal_data['camera_url'],
                    'is_adaptive': True,
                    'last_updated': timezone.now()
                }
            )
            
            if created:
                self.stdout.write(f'Created signal: {signal.name}')
            else:
                self.stdout.write(f'Signal already exists: {signal.name}')
    
    def create_adaptive_rules(self):
        """Create adaptive signal control rules"""
        signals = TrafficSignal.objects.all()
        
        for signal in signals:
            rule, created = AdaptiveSignalRule.objects.get_or_create(
                signal=signal,
                defaults={
                    'rule_type': 'volume_based',
                    'min_green_time': 15,
                    'max_green_time': 60,
                    'volume_threshold_low': 5,
                    'volume_threshold_high': 25,
                    'peak_hour_factor': 1.3,
                    'is_active': True
                }
            )
            
            if created:
                self.stdout.write(f'Created adaptive rule for: {signal.name}')
            else:
                self.stdout.write(f'Adaptive rule already exists for: {signal.name}')