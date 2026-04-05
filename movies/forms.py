from django import forms
from .models import Genre

class MovieListFilterForm(forms.Form):
    genre = forms.IntegerField(
        required=False,
        error_messages={
            'invalid': 'genre__invalid',
        }
    )
    src = forms.CharField(
        required=False,
        min_length=2,
        max_length=20,
        error_messages={
            'min_length': 'src__invalid',
            'max_length': 'src__invalid',
        }
    )
    page = forms.IntegerField(
        required=False,
        min_value=1,
        error_messages={
            'invalid': 'page__invalid',
            'min_value': 'page__invalid',
        }
    )
    def __init__(self, data=None, **kwargs):
        if data is not None:
            data = data.copy()
            if data.getlist('genre'):
                data.setlist('genre', [data.getlist('genre')[0]])
        super().__init__(data, **kwargs)

    def clean_genre(self):
        genre_id = self.cleaned_data.get('genre')
        if genre_id is not None:
            if not Genre.objects.filter(pk=genre_id).exists():
                raise forms.ValidationError('genre__invalid')
        return genre_id
    
