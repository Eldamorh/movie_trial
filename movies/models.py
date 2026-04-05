from django.db import models
from django.contrib.postgres.fields import ArrayField

class Genre(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    title = models.CharField(max_length=50)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
        }


class Person(models.Model):
    class PersonType(models.TextChoices):
        DIRECTOR = 'director', 'Director'
        WRITER = 'writer', 'Writer'
        ACTOR = 'actor', 'Actor'

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)

    types = ArrayField(
        models.CharField(
            max_length=20,
            choices=PersonType.choices
        ),
        default=list,
        blank=True
    )

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.first_name} {self.last_name}'

    def to_dict(self):
        return {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
        }


class Movie(models.Model):
    class MpaRating(models.TextChoices):
        G = 'G', 'G'
        PG = 'PG', 'PG'
        PG13 = 'PG-13', 'PG-13'
        R = 'R', 'R'
        NC17 = 'NC-17', 'NC-17'

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    title = models.CharField(max_length=50)
    description = models.CharField(max_length=5000, blank=True, default='')
    poster = models.ImageField(upload_to='posters/', null=True, blank=True)
    bg_picture = models.ImageField(upload_to='bg_pictures/', null=True, blank=True)
    release_year = models.IntegerField()
    mpa_rating = models.CharField(max_length=5, choices=MpaRating.choices)
    imdb_rating = models.FloatField()
    duration = models.IntegerField(help_text='Duration in minutes')
    genres = models.ManyToManyField(Genre, related_name='movies', blank=True)
    directors = models.ManyToManyField(Person, related_name='directed_movies', blank=True)
    writers = models.ManyToManyField(Person, related_name='written_movies', blank=True)
    stars = models.ManyToManyField(Person, related_name='starred_movies', blank=True)

    class Meta:
        ordering = ['-release_year', 'title']

    def __str__(self):
        return f'{self.title} ({self.release_year})'

    def to_dict(self, request=None):
        def file_url(field):
            if not field:
                return None
            if request:
                return request.build_absolute_uri(field.url)
            return field.url

        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'poster': file_url(self.poster),
            'bg_picture': file_url(self.bg_picture),
            'release_year': self.release_year,
            'mpa_rating': self.mpa_rating,
            'imdb_rating': self.imdb_rating,
            'duration': self.duration,
            'genres': [g.to_dict() for g in self.genres.all()],
            'directors': [p.to_dict() for p in self.directors.all()],
            'writers': [p.to_dict() for p in self.writers.all()],
            'stars': [p.to_dict() for p in self.stars.all()],
        }
