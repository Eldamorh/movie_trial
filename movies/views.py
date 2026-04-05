import logging
from django.http import JsonResponse
from django.views.generic import View
from django.core.paginator import Paginator, EmptyPage
from django.conf import settings
from .models import Genre, Movie
from .forms import MovieListFilterForm

logger = logging.getLogger(__name__)

class APIError(Exception):
    def __init__(self, codes, status=400):
        self.codes = codes
        self.status = status


class BaseView(View):
    def dispatch(self, request, *args, **kwargs):
        try:
            return super().dispatch(request, *args, **kwargs)
        except APIError as e:
            return JsonResponse({'error': e.codes}, status=e.status)
        except Exception as exc:
            logger.exception(exc)
            return JsonResponse({'error': ['internal_error']}, status=500)


class GenreListView(BaseView):
    def get(self, request):
        genres = Genre.objects.all()
        data = [genre.to_dict() for genre in genres]
        return JsonResponse(data, safe=False)

    

class MovieListView(BaseView):
    def get(self, request):
        form = MovieListFilterForm(request.GET)
        if not form.is_valid():
            first_field_errors = next(iter(form.errors.values()))
            code = first_field_errors[0]
            raise APIError([code], 400)

        genre_id = form.cleaned_data.get('genre')
        src      = form.cleaned_data.get('src')
        page_num = form.cleaned_data.get('page') or 1

        movies = Movie.objects.prefetch_related('genres', 'directors', 'writers', 'stars')

        if genre_id:
            movies = movies.filter(genres__id=genre_id)
        if src:
            movies = movies.filter(title__istartswith=src)

        paginator = Paginator(movies, settings.API_PAGE_SIZE)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            raise APIError(['page__out_of_bounds'], 400)

        return JsonResponse({
            'pages': paginator.num_pages,
            'total': paginator.count,
            'results': [m.to_dict() for m in page.object_list],
        })

class MovieDetailView(BaseView):
    def get(self, request, movie_id):
        try:
            movie = Movie.objects.prefetch_related(
                'genres', 'directors', 'writers', 'stars'
            ).get(pk=movie_id)
        except Movie.DoesNotExist:
            raise APIError(['movie__not_found'], status=404)
        return JsonResponse(movie.to_dict())

