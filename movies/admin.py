from django.contrib import admin
from .models import Movie, Genre, Person


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'created_at', 'updated_at')
    search_fields = ('title',)
    ordering = ('title',)


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ('id', 'first_name', 'last_name', 'types_display', 'created_at')
    search_fields = ('first_name', 'last_name')
    list_filter = ('types',)
    ordering = ('last_name', 'first_name')

    def types_display(self, obj):
        return ', '.join(obj.types) if obj.types else '—'
    types_display.short_description = 'Types'


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'title', 'release_year', 'mpa_rating',
        'imdb_rating', 'duration', 'created_at',
    )
    search_fields = ('title', 'description')
    list_filter = ('mpa_rating', 'release_year', 'genres')
    filter_horizontal = ('genres', 'directors', 'writers', 'stars')
    ordering = ('-release_year', 'title')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'description', 'release_year', 'mpa_rating', 'imdb_rating', 'duration'),
        }),
        ('Relations', {
            'fields': ('genres', 'directors', 'writers', 'stars'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
