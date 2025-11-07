"""
Management command to test Supabase connection and sync data
"""
from django.core.management.base import BaseCommand
from processor.supabase_simple import get_supabase_service, sync_django_to_supabase


class Command(BaseCommand):
    help = 'Test Supabase connection and sync traffic data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--test-only',
            action='store_true',
            help='Only test connection, do not sync data',
        )
        parser.add_argument(
            '--sync',
            action='store_true',
            help='Sync local Django data to Supabase',
        )

    def handle(self, *args, **options):
        self.stdout.write('🔗 Testing Supabase Connection...')
        
        # Get Supabase service
        service = get_supabase_service()
        if not service:
            self.stdout.write(
                self.style.ERROR('❌ Failed to initialize Supabase service')
            )
            self.stdout.write('Check your SUPABASE_URL and SUPABASE_ANON_KEY in .env')
            return
        
        self.stdout.write(
            self.style.SUCCESS(f'✅ Supabase service initialized')
        )
        self.stdout.write(f'   URL: {service.url}')
        self.stdout.write(f'   Key: {service.key[:20]}...')
        
        # Test connection
        if service.test_connection():
            self.stdout.write(
                self.style.SUCCESS('✅ Supabase connection successful!')
            )
        else:
            self.stdout.write(
                self.style.WARNING('⚠️  Supabase connection test failed (this is normal if tables don\'t exist yet)')
            )
        
        if options['test_only']:
            self.stdout.write('Test complete.')
            return
        
        if options['sync']:
            self.stdout.write('\n📤 Syncing Django data to Supabase...')
            
            if sync_django_to_supabase():
                self.stdout.write(
                    self.style.SUCCESS('✅ Data sync completed successfully!')
                )
            else:
                self.stdout.write(
                    self.style.ERROR('❌ Data sync failed')
                )
        
        self.stdout.write('\n' + '='*50)
        self.stdout.write('📋 Next Steps:')
        self.stdout.write('='*50)
        self.stdout.write('1. Create tables in Supabase dashboard:')
        self.stdout.write('   • traffic_signals')
        self.stdout.write('   • traffic_zones') 
        self.stdout.write('   • traffic_logs')
        self.stdout.write('')
        self.stdout.write('2. Run: python manage.py test_supabase --sync')
        self.stdout.write('')
        self.stdout.write('3. Check your Supabase dashboard for synced data')
        self.stdout.write('')
        
        # Show sample table creation SQL
        self.stdout.write('📝 Sample SQL for traffic_signals table:')
        self.stdout.write('-' * 40)
        sql = '''
CREATE TABLE traffic_signals (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    latitude FLOAT NOT NULL,
    longitude FLOAT NOT NULL,
    zone_name VARCHAR(200),
    current_state VARCHAR(20) DEFAULT 'unknown',
    vehicle_count INTEGER DEFAULT 0,
    congestion_level VARCHAR(20) DEFAULT 'low',
    signal_timing_ns INTEGER DEFAULT 30,
    signal_timing_ew INTEGER DEFAULT 30,
    is_adaptive BOOLEAN DEFAULT true,
    last_updated TIMESTAMP DEFAULT NOW(),
    created_at TIMESTAMP DEFAULT NOW()
);
        '''
        self.stdout.write(sql.strip())
        self.stdout.write('')