from django.contrib import admin
from django.utils.html import format_html
from .models import Anime, Comment, Episode, Genre, Watchlist


admin.site.site_header = 'YummyAnime — Панель администратора'
admin.site.site_title = 'YummyAnime Admin'
admin.site.index_title = 'Управление контентом сайта'


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


class EpisodeInline(admin.TabularInline):
    model = Episode
    extra = 1
    fields = ('number', 'title', 'video_url', 'embed_code', 'duration_minutes')
    ordering = ('number',)


@admin.register(Anime)
class AnimeAdmin(admin.ModelAdmin):
    list_display = (
        'poster_preview',
        'title',
        'anime_type',
        'status',
        'release_year',
        'rating',
        'episodes_total',
        'is_featured',
        'updated_at',
    )
    list_display_links = ('poster_preview', 'title')
    list_filter = ('status', 'anime_type', 'release_year', 'is_featured', 'genres')
    list_editable = ('status', 'rating', 'is_featured')
    search_fields = ('title', 'original_title', 'studio', 'description')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('genres',)
    inlines = [EpisodeInline]
    readonly_fields = ('views_count', 'created_at', 'updated_at')
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'original_title', 'slug', 'description', 'genres')
        }),
        ('Медиа и обложки', {
            'fields': ('poster', 'poster_url', 'banner_url')
        }),
        ('Характеристики и статус', {
            'fields': ('anime_type', 'status', 'release_year', 'studio', 'rating', 'age_rating', 'is_featured')
        }),
        ('Статистика', {
            'fields': ('views_count', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    @admin.display(description='Постер')
    def poster_preview(self, obj):
        if obj.display_poster:
            return format_html(
                '<img src="{}" style="width: 42px; height: 58px; object-fit: cover; border-radius: 4px;" />',
                obj.display_poster,
            )
        return '—'

    @admin.display(description='Серий')
    def episodes_total(self, obj):
        return obj.episodes.count()


@admin.register(Episode)
class EpisodeAdmin(admin.ModelAdmin):
    list_display = ('anime', 'number', 'title', 'duration_minutes', 'created_at')
    list_filter = ('anime',)
    search_fields = ('anime__title', 'title')
    ordering = ('anime', 'number')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'anime', 'short_text', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at')
    list_editable = ('is_approved',)
    search_fields = ('user__username', 'anime__title', 'text')
    actions = ['approve_comments', 'hide_comments']

    @admin.display(description='Текст')
    def short_text(self, obj):
        return obj.text[:60] + ('...' if len(obj.text) > 60 else '')

    @admin.action(description='Одобрить выбранные комментарии')
    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)

    @admin.action(description='Скрыть выбранные комментарии')
    def hide_comments(self, request, queryset):
        queryset.update(is_approved=False)


@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'anime', 'status', 'updated_at')
    list_filter = ('status',)
    search_fields = ('user__username', 'anime__title')
