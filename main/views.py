from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.db.models import F, ExpressionWrapper, IntegerField
from django.db.models.functions import Coalesce
from .models import Quote
from .forms import QuoteForm, QuoteSourceForm
from .utils import get_random_quote


def index(request):
    """Главная страница с цитатой"""
    quote = get_random_quote()
    return render(request, 'main/index.html', {'quote': quote})


@require_POST
@csrf_exempt
def like_quote(request, quote_id):
    """Поставить лайк цитате"""
    quote = get_object_or_404(Quote, id=quote_id)
    quote.like()
    return JsonResponse({'likes': quote.likes, 'dislikes': quote.dislikes})


@require_POST
@csrf_exempt
def dislike_quote(request, quote_id):
    """Поставить дизлайк цитате"""
    quote = get_object_or_404(Quote, id=quote_id)
    quote.dislike()
    return JsonResponse({'likes': quote.likes, 'dislikes': quote.dislikes})


def top_quotes(request):
    """Страница с топ-10 цитат по рейтингу"""
    top_quotes = Quote.objects.annotate(
        annotated_rating=ExpressionWrapper(
            F('likes') - F('dislikes'),
            output_field=IntegerField()
        )
    ).order_by('-annotated_rating', '-views')[:10]

    return render(request, 'main/top_quotes.html', {'quotes': top_quotes})


def add_quote(request):
    """Добавление новой цитаты"""
    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('index')
    else:
        form = QuoteForm()

    return render(request, 'main/add_quote.html', {'form': form})


def add_source(request):
    """Добавление нового источника"""
    if request.method == 'POST':
        form = QuoteSourceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('add_quote')
    else:
        form = QuoteSourceForm()

    return render(request, 'main/add_source.html', {'form': form})