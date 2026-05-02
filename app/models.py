from django.db import models

class Repository(models.Model):
    objects = models.Manager()
    owner = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255, db_index=True)
    name_with_owner = models.CharField(max_length=512, db_index=True)
    description = models.TextField(null=True, blank=True)
    stars = models.IntegerField(default=0, db_index=True)
    forks = models.IntegerField(default=0)
    watchers = models.IntegerField(default=0)
    disk_usage_kb = models.IntegerField(default=0)
    pull_requests = models.IntegerField(default=0)
    issues = models.IntegerField(default=0)
    default_branch_commit_count = models.IntegerField(default=0, null=True)
    assignable_user_count = models.IntegerField(default=0)
    is_fork = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    forking_allowed = models.BooleanField(default=True)
    primary_language = models.CharField(max_length=100, null=True, blank=True, db_index=True)
    language_count = models.IntegerField(default=0)
    topic_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(db_index=True)
    pushed_at = models.DateTimeField(null=True, blank=True)
    license = models.CharField(max_length=255, null=True, blank=True)
    code_of_conduct = models.CharField(max_length=255, null=True, blank=True)
    parent = models.CharField(max_length=512, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Репозитории"
        db_table = "repositories"
        indexes = [
            models.Index(fields=['created_at', 'stars']),
            models.Index(fields=['owner', 'name']),
        ]

    def __str__(self):
        return self.name_with_owner

class Language(models.Model):
    objects = models.Manager()

    repository = models.ForeignKey(Repository, on_delete=models.CASCADE, related_name='languages')
    name = models.CharField(max_length=100, db_index=True)
    size = models.BigIntegerField(default=0)

    class Meta:
        verbose_name_plural = "Языки программирования"
        db_table = "languages"
        indexes = [
            models.Index(fields=['name', 'size']),
        ]

    def __str__(self):
        return f"{self.repository.name_with_owner} - {self.name}"


class Topic(models.Model):
    objects = models.Manager()

    repository = models.ForeignKey(Repository, on_delete=models.CASCADE, related_name='topics')
    name = models.CharField(max_length=255, db_index=True)
    stars = models.IntegerField(default=0)

    class Meta:
        verbose_name_plural = "Топики"
        db_table = "topics"

    def __str__(self):
        return f"{self.repository.name_with_owner} - {self.name}"