"""
Management command to populate Raipur traffic data (fallback version without GIS)
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from processor.models_fallback import Zone, TrafficSignal, AdaptiveSignalRule
import json


class Command(BaseCommand):
    help = 'Populate database with Raipur traffic zones and signals (non-GIS version)'

    def handle(self, *args, **options):
        self.stdout.write('Setting up Raipur traffic data (non-GIS version)...')
        
        # Create Raipur zones with basic polygon bounds
        zones_data = [
            {
                'name': 'Civil Lines',
                'bounds': {
                    "type": "Polygon",
                    "coordinates": [[[81.62, 21.25], [81.65, 21.25], [81.65, 21.28], [81.62, 21.28], [81.62, 21.25]]]
                },
                'congestion_level': 'medium'
            },
            {
                'name': 'Pandri',
                'bounds': {
                    "type": "Polygon", 
                    "coordinates": [[[81.58, 21.22], [81.62, 21.22], [81.62, 21.25], [81.58, 21.25], [81.58, 21.22]]]
                },
                'congestion_level': 'high'
            },
            {
                'name': 'Shankar Nagar',
                'bounds': {
                    "type": "Polygon",
                    "coordinates": [[[81.65, 21.28], [81.68, 21.28], [81.68, 21.31], [81.65, 21.31], [81.65, 21.28]]]
                },
                'congestion_level': 'low'
            },
            {
                'name': 'Telibandha',
                'bounds': {
                    "type": "Polygon",
                    "coordinates": [[[81.55, 21.19], [81.58, 21.19], [81.58, 21.22], [81.55, 21.22], [81.55, 21.19]]]
                },
                'congestion_level': 'medium'
            },
            {
                'name': 'Kota',
                'bounds': {
                    "type": "Polygon",
                    "coordinates": [[[81.68, 21.25], [81.72, 21.25], [81.72, 21.28], [81.68, 21.28], [81.68, 21.25]]]
                },
                'congestion_level': 'low'
            }
        ]
        
        zones_created = 0
        for zone_data in zones_data:
            zone, created = Zone.objects.get_or_create(
                name=zone_data['name'],
                defaults={
                    'bounds_json': zone_data['bounds'],
                    'congestion_level': zone_data['congestion_level'],
                    'avg_speed': 25.0,
                    'vehicle_density': 15.0
                }
            )
            if created:
                zones_created += 1
                self.stdout.write(f'  ✓ Created zone: {zone.name}')
        
        self.stdout.write(f'Created {zones_created} new zones')
        
        # Get created zones
        civil_lines = Zone.objects.get(name='Civil Lines')
        pandri = Zone.objects.get(name='Pandri')
        shankar_nagar = Zone.objects.get(name='Shankar Nagar')
        telibandha = Zone.objects.get(name='Telibandha')
        kota = Zone.objects.get(name='Kota')
        
        # Create major traffic signals in Raipur
        signals_data = [
            {
                'name': 'Telibandha Chowk',
                'latitude': 21.2094,
                'longitude': 81.5689,
                'zone': telibandha,
                'congestion_level': 'high',
                'vehicle_count': 18
            },
            {
                'name': 'Pandri Railway Crossing',
                'latitude': 21.2300,
                'longitude': 81.6000,
                'zone': pandri,
                'congestion_level': 'high',
                'vehicle_count': 22
            },
            {
                'name': 'Civil Lines Square',
                'latitude': 21.2650,
                'longitude': 81.6350,
                'zone': civil_lines,
                'congestion_level': 'medium',
                'vehicle_count': 12
            },
            {
                'name': 'Shankar Nagar Main Road',
                'latitude': 21.2950,
                'longitude': 81.6650,
                'zone': shankar_nagar,
                'congestion_level': 'low',
                'vehicle_count': 6
            },
            {
                'name': 'Kota Junction',
                'latitude': 21.2650,
                'longitude': 81.7000,
                'zone': kota,
                'congestion_level': 'low',
                'vehicle_count': 4
            },
            {
                'name': 'Sector 1 Signal',
                'latitude': 21.2400,
                'longitude': 81.6200,
                'zone': pandri,
                'congestion_level': 'medium',
                'vehicle_count': 10
            },
            {
                'name': 'GE Road Signal',
                'latitude': 21.2200,
                'longitude': 81.5800,
                'zone': telibandha,
                'congestion_level': 'high',
                'vehicle_count': 16
            },
            {
                'name': 'VIP Road Junction',
                'latitude': 21.2750,
                'longitude': 81.6500,
                'zone': civil_lines,
                'congestion_level': 'medium',
                'vehicle_count': 8
            }
        ]
        
        signals_created = 0
        for signal_data in signals_data:
            signal, created = TrafficSignal.objects.get_or_create(
                name=signal_data['name'],
                defaults={
                    'latitude': signal_data['latitude'],
                    'longitude': signal_data['longitude'],
                    'zone': signal_data['zone'],
                    'congestion_level': signal_data['congestion_level'],
                    'vehicle_count': signal_data['vehicle_count'],
                    'current_state': 'green',
                    'signal_timing_ns': 35,
                    'signal_timing_ew': 30,
                    'is_adaptive': True
                }
            )
            if created:
                signals_created += 1
                self.stdout.write(f'  ✓ Created signal: {signal.name}')
        
        self.stdout.write(f'Created {signals_created} new traffic signals')
        
        # Create some adaptive signal rules
        rules_created = 0
        for signal in TrafficSignal.objects.all():
            # High congestion rule
            rule1, created1 = AdaptiveSignalRule.objects.get_or_create(
                signal=signal,
                name=f"High Congestion Rule - {signal.name}",
                defaults={
                    'condition_json': {
                        'type': 'vehicle_count',
                        'operator': '>',
                        'value': 15
                    },
                    'action_json': {
                        'type': 'extend_green',
                        'ns_extension': 10,
                        'ew_extension': 5
                    },
                    'priority': 10
                }
            )
            
            # Low congestion rule
            rule2, created2 = AdaptiveSignalRule.objects.get_or_create(
                signal=signal,
                name=f"Low Congestion Rule - {signal.name}",
                defaults={
                    'condition_json': {
                        'type': 'vehicle_count',
                        'operator': '<',
                        'value': 5
                    },
                    'action_json': {
                        'type': 'reduce_green',
                        'ns_reduction': 5,
                        'ew_reduction': 5
                    },
                    'priority': 5
                }
            )
            
            if created1:
                rules_created += 1
            if created2:
                rules_created += 1
        
        self.stdout.write(f'Created {rules_created} new adaptive signal rules')
        
        # Print summary
        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.SUCCESS('Raipur Traffic Data Setup Complete!'))
        self.stdout.write('='*50)
        self.stdout.write(f'Total Zones: {Zone.objects.count()}')
        self.stdout.write(f'Total Traffic Signals: {TrafficSignal.objects.count()}')
        self.stdout.write(f'Total Adaptive Rules: {AdaptiveSignalRule.objects.count()}')
        self.stdout.write('')
        self.stdout.write('Next steps:')
        self.stdout.write('1. Run: daphne -b 127.0.0.1 -p 8000 tm_project.asgi:application')
        self.stdout.write('2. Visit: http://127.0.0.1:8000/')
        self.stdout.write('3. Check map: http://127.0.0.1:8000/map/')
        self.stdout.write('')