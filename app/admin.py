from django.contrib import admin
from .models import Repository, Language, Topic

admin.site.site_header = "Uzinfocom Reports Admin"

class LanguageInline(admin.TabularInline):
    model = Language
    extra = 0
    fields = ('name', 'size')
    readonly_fields = ('name', 'size')
    can_delete = False


class TopicInline(admin.TabularInline):
    model = Topic
    extra = 0
    fields = ('name', 'stars')
    readonly_fields = ('name', 'stars')
    can_delete = False


@admin.register(Repository)
class RepositoryAdmin(admin.ModelAdmin):
    list_display = (
        'name_with_owner', 'primary_language', 'stars', 'forks',
        'watchers', 'is_fork', 'is_archived', 'created_at'
    )
    search_fields = ('name', 'owner', 'name_with_owner', 'description')
    list_filter = (
        'primary_language', 'is_fork', 'is_archived',
        'forking_allowed', 'created_at'
    )
    readonly_fields = (
        'owner', 'name', 'name_with_owner', 'description',
        'stars', 'forks', 'watchers', 'disk_usage_kb',
        'pull_requests', 'issues', 'default_branch_commit_count',
        'assignable_user_count', 'is_fork', 'is_archived',
        'forking_allowed', 'primary_language', 'language_count',
        'topic_count', 'created_at', 'pushed_at', 'license',
        'code_of_conduct', 'parent'
    )
    inlines = [LanguageInline, TopicInline]
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Basic Information', {
            'fields': ('name_with_owner', 'owner', 'name', 'description')
        }),
        ('Statistics', {
            'fields': (
                'stars', 'forks', 'watchers', 'disk_usage_kb',
                'pull_requests', 'issues', 'default_branch_commit_count',
                'assignable_user_count'
            )
        }),
        ('Language & Topics', {
            'fields': ('primary_language', 'language_count', 'topic_count')
        }),
        ('Flags', {
            'fields': ('is_fork', 'is_archived', 'forking_allowed')
        }),
        ('Dates', {
            'fields': ('created_at', 'pushed_at')
        }),
        ('Additional Info', {
            'fields': ('license', 'code_of_conduct', 'parent'),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return True


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ('repository', 'name', 'size')
    search_fields = ('name', 'repository__name_with_owner')
    list_filter = ('name',)
    readonly_fields = ('repository', 'name', 'size')

    def has_add_permission(self, request):
        return False


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('repository', 'name', 'stars')
    search_fields = ('name', 'repository__name_with_owner')
    list_filter = ('name',)
    readonly_fields = ('repository', 'name', 'stars')

    def has_add_permission(self, request):
        return False