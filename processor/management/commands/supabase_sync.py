"""
Management command to sync traffic data with Supabase
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from processor.supabase_service import SupabaseService


class Command(BaseCommand):
    help = 'Sync traffic data with Supabase database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--action',
            type=str,
            choices=['test', 'sync-zones', 'sync-signals', 'sync-all', 'fetch'],
            default='test',
            help='Action to perform'
        )

    def handle(self, *args, **options):
        action = options['action']
        
        self.stdout.write('🔄 Initializing Supabase service...')
        supabase_service = SupabaseService()
        
        if not supabase_service.is_enabled():
            self.stdout.write(
                self.style.ERROR('❌ Supabase service is not enabled. Check your configuration.')
            )
            return
        
        self.stdout.write(self.style.SUCCESS('✅ Supabase service initialized'))
        
        if action == 'test':
            self.test_connection(supabase_service)
        elif action == 'sync-zones':
            self.sync_zones(supabase_service)
        elif action == 'sync-signals':
            self.sync_signals(supabase_service)
        elif action == 'sync-all':
            self.sync_zones(supabase_service)
            self.sync_signals(supabase_service)
        elif action == 'fetch':
            self.fetch_data(supabase_service)
    
    def test_connection(self, service):
        """Test Supabase connection"""
        self.stdout.write('🧪 Testing Supabase connection...')
        
        try:
            # Try to fetch table info
            result = service.client.table('raipur_signals').select('count', count='exact').execute()
            self.stdout.write(
                self.style.SUCCESS(f'✅ Connection successful! Found {result.count} records in signals table')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Connection test failed: {e}')
            )
    
    def sync_zones(self, service):
        """Sync zones to Supabase"""
        self.stdout.write('🗺️ Syncing zones to Supabase...')
        
        result = service.sync_all_zones()
        
        if result['success']:
            self.stdout.write(
                self.style.SUCCESS(f'✅ {result["message"]}')
            )
        else:
            self.stdout.write(
                self.style.ERROR(f'❌ Failed to sync zones: {result["message"]}')
            )
    
    def sync_signals(self, service):
        """Sync signals to Supabase"""
        self.stdout.write('🚦 Syncing traffic signals to Supabase...')
        
        result = service.sync_all_signals()
        
        if result['success']:
            self.stdout.write(
                self.style.SUCCESS(f'✅ {result["message"]}')
            )
        else:
            self.stdout.write(
                self.style.ERROR(f'❌ Failed to sync signals: {result["message"]}')
            )
    
    def fetch_data(self, service):
        """Fetch data from Supabase"""
        self.stdout.write('📥 Fetching data from Supabase...')
        
        data = service.get_realtime_data_from_supabase()
        
        if data.get('success', False):
            self.stdout.write(
                self.style.SUCCESS(
                    f'✅ Fetched {len(data["signals"])} signals and {len(data["zones"])} zones'
                )
            )
            
            # Show sample data
            if data['signals']:
                sample_signal = data['signals'][0]
                self.stdout.write(f'   📍 Sample signal: {sample_signal.get("name", "Unknown")}')
            
            if data['zones']:
                sample_zone = data['zones'][0]
                self.stdout.write(f'   🏘️ Sample zone: {sample_zone.get("name", "Unknown")}')
                
        else:
            self.stdout.write(
                self.style.ERROR(f'❌ Failed to fetch data: {data.get("error", "Unknown error")}')
            )