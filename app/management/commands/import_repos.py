import json
from datetime import datetime
from django.core.management.base import BaseCommand
from django.db import transaction
from app.models import Repository, Language, Topic


class Command(BaseCommand):
    help = 'Import GitHub repository data from JSON file'

    def add_arguments(self, parser):
        parser.add_argument(
            'json_file',
            type=str,
            help='Path to the JSON file containing repository data'
        )
        parser.add_argument(
            '--batch_size',
            type=int,
            default=100,
            help='Number of repositories to process in each batch'
        )

    def handle(self, *args, **options):
        json_file = options['json_file']
        batch_size = options['batch_size']

        self.stdout.write(self.style.SUCCESS(f'Loading data from {json_file}...'))

        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'File not found: {json_file}'))
            return
        except json.JSONDecodeError as e:
            self.stdout.write(self.style.ERROR(f'Invalid JSON: {e}'))
            return

        total_repos = len(data)
        self.stdout.write(self.style.SUCCESS(f'Found {total_repos} repositories to import'))

        self.stdout.write('Clearing existing data...')
        Repository.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('Existing data cleared'))

        imported_count = 0
        skipped_count = 0

        for i in range(0, total_repos, batch_size):
            batch = data[i:i + batch_size]

            with transaction.atomic():
                for repo_data in batch:
                    try:
                        created_at = datetime.fromisoformat(
                            repo_data['createdAt'].replace('Z', '+00:00')
                        )
                        pushed_at = None
                        if repo_data.get('pushedAt'):
                            pushed_at = datetime.fromisoformat(
                                repo_data['pushedAt'].replace('Z', '+00:00')
                            )

                        repo = Repository.objects.create(
                            owner=repo_data['owner'],
                            name=repo_data['name'],
                            name_with_owner=repo_data['nameWithOwner'],
                            description=repo_data.get('description'),
                            stars=repo_data.get('stars', 0),
                            forks=repo_data.get('forks', 0),
                            watchers=repo_data.get('watchers', 0),
                            disk_usage_kb=repo_data.get('diskUsageKb', 0),
                            pull_requests=repo_data.get('pullRequests', 0),
                            issues=repo_data.get('issues', 0),
                            default_branch_commit_count=repo_data.get('defaultBranchCommitCount', 0),
                            assignable_user_count=repo_data.get('assignableUserCount', 0),
                            is_fork=repo_data.get('isFork', False),
                            is_archived=repo_data.get('isArchived', False),
                            forking_allowed=repo_data.get('forkingAllowed', True),
                            primary_language=repo_data.get('primaryLanguage'),
                            language_count=repo_data.get('languageCount', 0),
                            topic_count=repo_data.get('topicCount', 0),
                            created_at=created_at,
                            pushed_at=pushed_at,
                            license=repo_data.get('license'),
                            code_of_conduct=repo_data.get('codeOfConduct'),
                            parent=repo_data.get('parent')
                        )

                        languages = repo_data.get('languages', [])
                        for lang in languages:
                            Language.objects.create(
                                repository=repo,
                                name=lang['name'],
                                size=lang.get('size', 0)
                            )

                        topics = repo_data.get('topics', [])
                        for topic in topics:
                            Topic.objects.create(
                                repository=repo,
                                name=topic['name'],
                                stars=topic.get('stars', 0)
                            )

                        imported_count += 1

                    except Exception as e:
                        self.stdout.write(
                            self.style.WARNING(
                                f'Skipped repository {repo_data.get("nameWithOwner", "unknown")}: {e}'
                            )
                        )
                        skipped_count += 1
                        continue

            progress = min(i + batch_size, total_repos)
            self.stdout.write(
                self.style.SUCCESS(f'Progress: {progress}/{total_repos} processed')
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nImport completed!\n'
                f'Imported: {imported_count}\n'
                f'Skipped: {skipped_count}'
            )
        )