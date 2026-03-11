from django_filters import FilterSet, CharFilter, DateFilter
from django.forms import DateInput
from .models import Post
class PostFilter(FilterSet):
    title = CharFilter(lookup_expr='icontains', label='Название')
    date = DateFilter(field_name='created_at', lookup_expr='gt', label='Позже', widget=DateInput(attrs={'type': 'date'}))
    class Meta: model = Post; fields = ['title', 'date']
