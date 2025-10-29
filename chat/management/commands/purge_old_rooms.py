from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from chat.models import Room


class Command(BaseCommand):
    help = 'Purge rooms and their messages older than N days'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Number of days (rooms older than this will be deleted)',
        )

    def handle(self, *args, **options):
        days = options['days']
        cutoff_date = timezone.now() - timedelta(days=days)
        
        old_rooms = Room.objects.filter(created_at__lt=cutoff_date)
        room_count = old_rooms.count()
        
        message_count = sum(room.messages.count() for room in old_rooms)
        
        old_rooms.delete()
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully deleted {room_count} room(s) and {message_count} message(s) '
                f'older than {days} days'
            )
        )
