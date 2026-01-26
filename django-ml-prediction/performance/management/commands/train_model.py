from django.core.management.base import BaseCommand
from performance.train_model import train

class Command(BaseCommand):
    help = 'Train the machine learning model for student performance prediction'

    def handle(self, *args, **options):
        try:
            train()
            self.stdout.write(
                self.style.SUCCESS('✓ Model trained successfully!')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Error training model: {str(e)}')
            )
