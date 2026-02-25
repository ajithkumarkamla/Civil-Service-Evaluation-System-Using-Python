from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.conf import settings
import os
from datetime import datetime
import shutil


class Command(BaseCommand):
    help = 'Creates a backup of the database and media files'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output-dir',
            type=str,
            default='backups',
            help='Directory to store backups (default: backups/)'
        )

    def handle(self, *args, **options):
        output_dir = options['output_dir']
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Create backup directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Backup database
        db_filename = f'db_backup_{timestamp}.json'
        db_filepath = os.path.join(output_dir, db_filename)
        
        self.stdout.write(self.style.WARNING(f'Creating database backup...'))
        
        with open(db_filepath, 'w', encoding='utf-8') as f:
            call_command(
                'dumpdata',
                exclude=['contenttypes', 'auth.permission', 'sessions.session'],
                indent=2,
                stdout=f
            )
        
        self.stdout.write(self.style.SUCCESS(f'✓ Database backup created: {db_filepath}'))
        
        # Backup media files
        if os.path.exists(settings.MEDIA_ROOT):
            media_backup_dir = os.path.join(output_dir, f'media_backup_{timestamp}')
            
            self.stdout.write(self.style.WARNING(f'Creating media files backup...'))
            
            shutil.copytree(settings.MEDIA_ROOT, media_backup_dir)
            
            self.stdout.write(self.style.SUCCESS(f'✓ Media files backup created: {media_backup_dir}'))
        
        # Create backup info file
        info_filename = f'backup_info_{timestamp}.txt'
        info_filepath = os.path.join(output_dir, info_filename)
        
        with open(info_filepath, 'w') as f:
            f.write(f'Backup Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')
            f.write(f'Database Backup: {db_filename}\n')
            if os.path.exists(settings.MEDIA_ROOT):
                f.write(f'Media Backup: media_backup_{timestamp}/\n')
            f.write(f'\nTo restore database:\n')
            f.write(f'python manage.py loaddata {db_filepath}\n')
        
        self.stdout.write(self.style.SUCCESS(f'\n✓ Backup completed successfully!'))
        self.stdout.write(self.style.SUCCESS(f'Backup location: {os.path.abspath(output_dir)}'))
        
        # Clean up old backups (keep last 7 days)
        self.cleanup_old_backups(output_dir, days=7)
    
    def cleanup_old_backups(self, backup_dir, days=7):
        """Remove backups older than specified days"""
        from datetime import timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days)
        removed_count = 0
        
        for filename in os.listdir(backup_dir):
            filepath = os.path.join(backup_dir, filename)
            
            # Get file creation time
            file_time = datetime.fromtimestamp(os.path.getctime(filepath))
            
            # Remove if older than cutoff
            if file_time < cutoff_date:
                if os.path.isfile(filepath):
                    os.remove(filepath)
                    removed_count += 1
                elif os.path.isdir(filepath):
                    shutil.rmtree(filepath)
                    removed_count += 1
        
        if removed_count > 0:
            self.stdout.write(self.style.WARNING(f'Cleaned up {removed_count} old backup(s)'))
