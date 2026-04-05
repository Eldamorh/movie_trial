import json
from django.test import TestCase, Client
from movies.models import Genre, Person, Movie


def make_movie(title='Test Movie', release_year=2000, **kwargs):
    defaults = dict(
        mpa_rating='PG-13',
        imdb_rating=7.5,
        duration=120,
        description='A test movie.',
    )
    defaults.update(kwargs)
    return Movie.objects.create(title=title, release_year=release_year, **defaults)


class GenreListViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.g1 = Genre.objects.create(title='Drama')
        self.g2 = Genre.objects.create(title='Action')

    def test_returns_200(self):
        r = self.client.get('/api/v1/genres/')
        self.assertEqual(r.status_code, 200)

    def test_returns_list(self):
        r = self.client.get('/api/v1/genres/')
        data = r.json()
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 2)

    def test_genre_shape(self):
        r = self.client.get('/api/v1/genres/')
        item = r.json()[0]
        self.assertIn('id', item)
        self.assertIn('title', item)
        self.assertEqual(set(item.keys()), {'id', 'title'})

    def test_empty_list(self):
        Genre.objects.all().delete()
        r = self.client.get('/api/v1/genres/')
        self.assertEqual(r.json(), [])

    def test_post_not_allowed(self):
        r = self.client.post('/api/v1/genres/', data='{}', content_type='application/json')
        self.assertEqual(r.status_code, 405)


class MovieListViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.genre_drama = Genre.objects.create(title='Drama')
        self.genre_action = Genre.objects.create(title='Action')
        self.director = Person.objects.create(
            first_name='Frank', last_name='Darabont', types=['director']
        )
        self.actor = Person.objects.create(
            first_name='Tim', last_name='Robbins', types=['actor']
        )

        self.m1 = make_movie('The Shawshank Redemption', 1994, mpa_rating='R', imdb_rating=9.3, duration=142)
        self.m1.genres.set([self.genre_drama])
        self.m1.directors.set([self.director])
        self.m1.stars.set([self.actor])

        self.m2 = make_movie('The Godfather', 1972, mpa_rating='R', imdb_rating=9.2, duration=175)
        self.m2.genres.set([self.genre_drama])

        self.m3 = make_movie('Die Hard', 1988, mpa_rating='R', imdb_rating=8.2, duration=132)
        self.m3.genres.set([self.genre_action])

    def test_returns_200(self):
        r = self.client.get('/api/v1/movies/')
        self.assertEqual(r.status_code, 200)

    def test_response_shape(self):
        r = self.client.get('/api/v1/movies/')
        data = r.json()
        self.assertIn('pages', data)
        self.assertIn('total', data)
        self.assertIn('results', data)

    def test_total_count(self):
        r = self.client.get('/api/v1/movies/')
        self.assertEqual(r.json()['total'], 3)

    def test_movie_shape(self):
        r = self.client.get('/api/v1/movies/')
        movie = r.json()['results'][0]
        expected_keys = {
            'id', 'title', 'description', 'release_year', 'mpa_rating',
            'imdb_rating', 'duration', 'poster', 'bg_picture',
            'genres', 'directors', 'writers', 'stars',
        }
        self.assertEqual(set(movie.keys()), expected_keys)

    def test_person_shape_in_movie(self):
        r = self.client.get('/api/v1/movies/')
        # find the Shawshank movie
        shawshank = next(m for m in r.json()['results'] if 'Shawshank' in m['title'])
        director = shawshank['directors'][0]
        self.assertEqual(set(director.keys()), {'id', 'first_name', 'last_name'})
        # no 'types' field
        self.assertNotIn('types', director)

    def test_genre_shape_in_movie(self):
        r = self.client.get('/api/v1/movies/')
        shawshank = next(m for m in r.json()['results'] if 'Shawshank' in m['title'])
        genre = shawshank['genres'][0]
        self.assertEqual(set(genre.keys()), {'id', 'title'})

    # ── Filter by genre ────────────────────────────────────────────────────────

    def test_filter_by_valid_genre(self):
        r = self.client.get(f'/api/v1/movies/?genre={self.genre_action.pk}')
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data['total'], 1)
        self.assertEqual(data['results'][0]['title'], 'Die Hard')

    def test_filter_by_genre_returns_multiple(self):
        r = self.client.get(f'/api/v1/movies/?genre={self.genre_drama.pk}')
        self.assertEqual(r.json()['total'], 2)

    def test_filter_by_nonexistent_genre_returns_400(self):
        r = self.client.get('/api/v1/movies/?genre=99999')
        self.assertEqual(r.status_code, 400)
        self.assertIn('genre__invalid', r.json()['error'])

    def test_filter_by_non_integer_genre_returns_400(self):
        r = self.client.get('/api/v1/movies/?genre=abc')
        self.assertEqual(r.status_code, 400)
        self.assertIn('genre__invalid', r.json()['error'])

    def test_only_first_genre_param_used(self):
        # Multiple genre params — only first is used, no crash
        r = self.client.get(
            f'/api/v1/movies/?genre={self.genre_action.pk}&genre={self.genre_drama.pk}'
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['total'], 1)

    # ── Filter by src ──────────────────────────────────────────────────────────

    def test_filter_by_src_startswith(self):
        r = self.client.get('/api/v1/movies/?src=The')
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data['total'], 2)
        titles = [m['title'] for m in data['results']]
        self.assertIn('The Shawshank Redemption', titles)
        self.assertIn('The Godfather', titles)

    def test_filter_by_src_case_insensitive(self):
        r = self.client.get('/api/v1/movies/?src=the')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['total'], 2)

    def test_filter_by_src_too_short_returns_400(self):
        r = self.client.get('/api/v1/movies/?src=T')
        self.assertEqual(r.status_code, 400)
        self.assertIn('src__invalid', r.json()['error'])

    def test_filter_by_src_too_long_returns_400(self):
        r = self.client.get('/api/v1/movies/?src=' + 'A' * 21)
        self.assertEqual(r.status_code, 400)
        self.assertIn('src__invalid', r.json()['error'])

    def test_filter_by_src_exactly_2_chars_ok(self):
        r = self.client.get('/api/v1/movies/?src=Di')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['total'], 1)

    def test_filter_by_src_exactly_20_chars_ok(self):
        # Create movie with long title
        make_movie('A' * 20)
        r = self.client.get('/api/v1/movies/?src=' + 'A' * 20)
        self.assertEqual(r.status_code, 200)

    def test_filter_by_src_no_match(self):
        r = self.client.get('/api/v1/movies/?src=XZ')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['total'], 0)

    # ── Pagination ─────────────────────────────────────────────────────────────

    def test_pagination_pages_field(self):
        r = self.client.get('/api/v1/movies/')
        data = r.json()
        self.assertGreaterEqual(data['pages'], 1)

    def test_pagination_page_param(self):
        for i in range(15):
            make_movie(f'Extra Movie {i:02d}')
        r1 = self.client.get('/api/v1/movies/?page=1')
        r2 = self.client.get('/api/v1/movies/?page=2')
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(len(r1.json()['results']), 10)
        total = r1.json()['total']
        self.assertEqual(total, 18)
        self.assertEqual(r1.json()['pages'], 2)




class MovieDetailViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.genre = Genre.objects.create(title='Drama')
        self.director = Person.objects.create(
            first_name='Frank', last_name='Darabont', types=['director']
        )
        self.writer = Person.objects.create(
            first_name='Stephen', last_name='King', types=['writer']
        )
        self.star = Person.objects.create(
            first_name='Tim', last_name='Robbins', types=['actor']
        )
        self.movie = make_movie(
            'The Shawshank Redemption', 1994,
            mpa_rating='R', imdb_rating=9.3, duration=142,
            description='Two imprisoned men bond over a number of years.',
        )
        self.movie.genres.set([self.genre])
        self.movie.directors.set([self.director])
        self.movie.writers.set([self.writer])
        self.movie.stars.set([self.star])

    def test_returns_200(self):
        r = self.client.get(f'/api/v1/movies/{self.movie.pk}/')
        self.assertEqual(r.status_code, 200)

    def test_returns_correct_movie(self):
        r = self.client.get(f'/api/v1/movies/{self.movie.pk}/')
        data = r.json()
        self.assertEqual(data['id'], self.movie.pk)
        self.assertEqual(data['title'], 'The Shawshank Redemption')
        self.assertEqual(data['release_year'], 1994)
        self.assertEqual(data['mpa_rating'], 'R')
        self.assertAlmostEqual(data['imdb_rating'], 9.3, places=1)
        self.assertEqual(data['duration'], 142)

    def test_response_shape(self):
        r = self.client.get(f'/api/v1/movies/{self.movie.pk}/')
        data = r.json()
        expected_keys = {
            'id', 'title', 'description', 'release_year', 'mpa_rating',
            'imdb_rating', 'duration', 'poster', 'bg_picture',
            'genres', 'directors', 'writers', 'stars',
        }
        self.assertEqual(set(data.keys()), expected_keys)

    def test_genres_populated(self):
        r = self.client.get(f'/api/v1/movies/{self.movie.pk}/')
        genres = r.json()['genres']
        self.assertEqual(len(genres), 1)
        self.assertEqual(genres[0]['title'], 'Drama')
        self.assertEqual(set(genres[0].keys()), {'id', 'title'})

    def test_directors_populated(self):
        r = self.client.get(f'/api/v1/movies/{self.movie.pk}/')
        directors = r.json()['directors']
        self.assertEqual(len(directors), 1)
        self.assertEqual(directors[0]['last_name'], 'Darabont')
        self.assertEqual(set(directors[0].keys()), {'id', 'first_name', 'last_name'})

    def test_writers_populated(self):
        r = self.client.get(f'/api/v1/movies/{self.movie.pk}/')
        writers = r.json()['writers']
        self.assertEqual(len(writers), 1)
        self.assertEqual(writers[0]['last_name'], 'King')

    def test_stars_populated(self):
        r = self.client.get(f'/api/v1/movies/{self.movie.pk}/')
        stars = r.json()['stars']
        self.assertEqual(len(stars), 1)
        self.assertEqual(stars[0]['last_name'], 'Robbins')

    def test_not_found_returns_404(self):
        r = self.client.get('/api/v1/movies/99999/')
        self.assertEqual(r.status_code, 404)

    def test_not_found_error_code(self):
        r = self.client.get('/api/v1/movies/99999/')
        data = r.json()
        self.assertIn('error', data)
        self.assertIn('movie__not_found', data['error'])

    def test_post_not_allowed(self):
        r = self.client.post(
            f'/api/v1/movies/{self.movie.pk}/',
            data='{}',
            content_type='application/json',
        )
        self.assertEqual(r.status_code, 405)

    def test_poster_and_bg_picture_none_when_not_set(self):
        r = self.client.get(f'/api/v1/movies/{self.movie.pk}/')
        data = r.json()
        self.assertIsNone(data['poster'])
        self.assertIsNone(data['bg_picture'])
