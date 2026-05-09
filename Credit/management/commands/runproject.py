import subprocess
import sys

from django.core.management import BaseCommand

class Command(BaseCommand):
    def handle(self, *args, **options):
        commands = [
            [sys.executable, 'manage.py', 'runserver', '8010'],
            [sys.executable, 'manage.py', 'db_worker'],
            [sys.executable, 'manage.py', 'run_task_scheduler'],
        ]

        process = []
        for command in commands:
            process.append(subprocess.Popen(command))

        self.stdout.write('Проект запущен')
        for process in process:
            process.wait()