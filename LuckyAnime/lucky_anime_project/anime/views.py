from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.core.paginator import Paginator
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import CommentForm, LoginForm, RegisterForm, WatchlistForm
from .models import Anime, Genre, Watchlist


def home(request):
    featured_animes = Anime.objects.filter(is_featured=True).prefetch_related('genres')[:5]
    ongoing_animes = Anime.objects.filter(status=Anime.STATUS_ONGOING).prefetch_related('genres')[:10]
    popular_animes = Anime.objects.order_by('-rating', '-views_count').prefetch_related('genres')[:10]
    genres = Genre.objects.all()

    return render(request, 'anime/home.html', {
        'featured_animes': featured_animes,
        'ongoing_animes': ongoing_animes,
        'popular_animes': popular_animes,
        'genres': genres,
    })


def catalog(request):
    queryset = Anime.objects.prefetch_related('genres').all()

    query = request.GET.get('q', '').strip()
    genre_slug = request.GET.get('genre', '').strip()
    status = request.GET.get('status', '').strip()
    anime_type = request.GET.get('type', '').strip()
    sort = request.GET.get('sort', '-updated_at').strip()

    if query:
        queryset = queryset.filter(
            Q(title__icontains=query)
            | Q(original_title__icontains=query)
            | Q(description__icontains=query)
        )
    if genre_slug:
        queryset = queryset.filter(genres__slug=genre_slug)
    if status:
        queryset = queryset.filter(status=status)
    if anime_type:
        queryset = queryset.filter(anime_type=anime_type)

    allowed_sorts = {
        '-updated_at': '-updated_at',
        '-rating': '-rating',
        '-release_year': '-release_year',
        '-views_count': '-views_count',
    }
    queryset = queryset.order_by(allowed_sorts.get(sort, '-updated_at'))

    paginator = Paginator(queryset.distinct(), 18)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'anime/catalog.html', {
        'page_obj': page_obj,
        'genres': Genre.objects.all(),
        'current_query': query,
        'current_genre': genre_slug,
        'current_status': status,
        'current_type': anime_type,
        'current_sort': sort,
        'status_choices': Anime.STATUS_CHOICES,
        'type_choices': Anime.TYPE_CHOICES,
    })


def anime_detail(request, slug):
    anime = get_object_or_404(Anime.objects.prefetch_related('genres', 'episodes'), slug=slug)
    Anime.objects.filter(pk=anime.pk).update(views_count=F('views_count') + 1)

    episodes = anime.episodes.all()
    ep_number = request.GET.get('ep')
    current_episode = None
    if episodes.exists():
        if ep_number and ep_number.isdigit():
            current_episode = episodes.filter(number=int(ep_number)).first()
        if current_episode is None:
            current_episode = episodes.first()

    comments = anime.comments.filter(is_approved=True).select_related('user')
    comment_form = CommentForm()

    if request.method == 'POST' and 'submit_comment' in request.POST:
        if not request.user.is_authenticated:
            return redirect('anime:login')
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.anime = anime
            comment.user = request.user
            comment.save()
            messages.success(request, 'Комментарий добавлен!')
            return redirect(f'{anime.get_absolute_url()}#comments')

    user_watchlist = None
    watchlist_form = WatchlistForm()
    if request.user.is_authenticated:
        user_watchlist = Watchlist.objects.filter(user=request.user, anime=anime).first()
        if user_watchlist:
            watchlist_form = WatchlistForm(instance=user_watchlist)

    related_animes = (
        Anime.objects.filter(genres__in=anime.genres.all())
        .exclude(pk=anime.pk)
        .distinct()[:6]
    )

    return render(request, 'anime/anime_detail.html', {
        'anime': anime,
        'episodes': episodes,
        'current_episode': current_episode,
        'comments': comments,
        'comment_form': comment_form,
        'user_watchlist': user_watchlist,
        'watchlist_form': watchlist_form,
        'related_animes': related_animes,
    })


@login_required
def update_watchlist(request, slug):
    anime = get_object_or_404(Anime, slug=slug)
    if request.method == 'POST':
        if 'remove' in request.POST:
            Watchlist.objects.filter(user=request.user, anime=anime).delete()
            messages.info(request, f'«{anime.title}» удалено из вашего списка.')
        else:
            form = WatchlistForm(request.POST)
            if form.is_valid():
                Watchlist.objects.update_or_create(
                    user=request.user,
                    anime=anime,
                    defaults={'status': form.cleaned_data['status']},
                )
                messages.success(request, 'Статус в вашем списке обновлён!')
    return redirect(anime.get_absolute_url())


def register_view(request):
    if request.user.is_authenticated:
        return redirect('anime:home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('anime:home')
    else:
        form = RegisterForm()
    return render(request, 'anime/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'anime/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = 'anime:home'


@login_required
def profile_view(request):
    active_tab = request.GET.get('tab', Watchlist.LIST_WATCHING)
    items = Watchlist.objects.filter(user=request.user).select_related('anime')
    counts = {
        key: items.filter(status=key).count()
        for key, _ in Watchlist.LIST_CHOICES
    }
    filtered_items = items.filter(status=active_tab) if active_tab in counts else items

    return render(request, 'anime/profile.html', {
        'filtered_items': filtered_items,
        'list_choices': Watchlist.LIST_CHOICES,
        'active_tab': active_tab,
        'counts': counts,
    })
