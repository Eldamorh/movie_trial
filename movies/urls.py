from django.urls import path
from .views import GenreListView, MovieListView, MovieDetailView

urlpatterns = [
    path('genres/', GenreListView.as_view(), name='genre-list'),
    path('movies/', MovieListView.as_view(), name='movie-list'),
    path('movies/<int:movie_id>/', MovieDetailView.as_view(), name='movie-detail'),
]
