from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Genre(models.Model):
    name = models.CharField('Название жанра', max_length=100, unique=True)
    slug = models.SlugField('URL-идентификатор', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'
        ordering = ['name']

    def __str__(self):
        return self.name


class Anime(models.Model):
    STATUS_ONGOING = 'ongoing'
    STATUS_RELEASED = 'released'
    STATUS_ANNOUNCE = 'announce'
    STATUS_CHOICES = [
        (STATUS_ONGOING, 'Онгоинг'),
        (STATUS_RELEASED, 'Вышел'),
        (STATUS_ANNOUNCE, 'Анонс'),
    ]

    TYPE_TV = 'tv'
    TYPE_MOVIE = 'movie'
    TYPE_OVA = 'ova'
    TYPE_ONA = 'ona'
    TYPE_CHOICES = [
        (TYPE_TV, 'ТВ-сериал'),
        (TYPE_MOVIE, 'Фильм'),
        (TYPE_OVA, 'OVA'),
        (TYPE_ONA, 'ONA'),
    ]

    title = models.CharField('Название', max_length=255)
    original_title = models.CharField('Оригинальное название', max_length=255, blank=True)
    slug = models.SlugField('URL-идентификатор', max_length=255, unique=True)
    description = models.TextField('Описание')
    poster = models.ImageField('Постер (файл)', upload_to='posters/', blank=True, null=True)
    poster_url = models.URLField('Постер (ссылка)', blank=True)
    banner_url = models.URLField('Фоновый баннер (ссылка)', blank=True)
    release_year = models.PositiveIntegerField('Год выхода', default=2025)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default=STATUS_ONGOING)
    anime_type = models.CharField('Тип', max_length=20, choices=TYPE_CHOICES, default=TYPE_TV)
    studio = models.CharField('Студия', max_length=150, blank=True)
    rating = models.DecimalField('Рейтинг', max_digits=3, decimal_places=1, default=8.0)
    age_rating = models.CharField('Возрастной рейтинг', max_length=20, default='16+')
    genres = models.ManyToManyField(Genre, verbose_name='Жанры', related_name='animes', blank=True)
    views_count = models.PositiveIntegerField('Просмотры', default=0)
    is_featured = models.BooleanField('Показывать в рекомендациях', default=False)
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Аниме'
        verbose_name_plural = 'Аниме'
        ordering = ['-updated_at', '-rating']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('anime:detail', kwargs={'slug': self.slug})

    @property
    def display_poster(self):
        if self.poster:
            return self.poster.url
        if self.poster_url:
            return self.poster_url
        return ''

    @property
    def episodes_count(self):
        return self.episodes.count()


class Episode(models.Model):
    anime = models.ForeignKey(Anime, verbose_name='Аниме', on_delete=models.CASCADE, related_name='episodes')
    number = models.PositiveIntegerField('Номер серии')
    title = models.CharField('Название серии', max_length=255, blank=True)
    video_url = models.URLField('Ссылка на видео (MP4/HLS)', blank=True)
    embed_code = models.URLField('Ссылка для iframe-плеера', blank=True)
    duration_minutes = models.PositiveIntegerField('Длительность (мин)', default=24)
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Серия'
        verbose_name_plural = 'Серии'
        ordering = ['number']
        unique_together = ('anime', 'number')

    def __str__(self):
        if self.title:
            return f'{self.anime.title} — Серия {self.number}: {self.title}'
        return f'{self.anime.title} — Серия {self.number}'


class Watchlist(models.Model):
    LIST_WATCHING = 'watching'
    LIST_PLANNED = 'planned'
    LIST_COMPLETED = 'completed'
    LIST_DROPPED = 'dropped'
    LIST_CHOICES = [
        (LIST_WATCHING, 'Смотрю'),
        (LIST_PLANNED, 'В планах'),
        (LIST_COMPLETED, 'Просмотрено'),
        (LIST_DROPPED, 'Брошено'),
    ]

    user = models.ForeignKey(User, verbose_name='Пользователь', on_delete=models.CASCADE, related_name='watchlist')
    anime = models.ForeignKey(Anime, verbose_name='Аниме', on_delete=models.CASCADE, related_name='in_watchlists')
    status = models.CharField('Статус в списке', max_length=20, choices=LIST_CHOICES, default=LIST_WATCHING)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Список пользователя'
        verbose_name_plural = 'Списки пользователей'
        unique_together = ('user', 'anime')

    def __str__(self):
        return f'{self.user.username}: {self.anime.title} ({self.get_status_display()})'


class Comment(models.Model):
    anime = models.ForeignKey(Anime, verbose_name='Аниме', on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, verbose_name='Пользователь', on_delete=models.CASCADE, related_name='anime_comments')
    text = models.TextField('Комментарий', max_length=1500)
    created_at = models.DateTimeField('Дата публикации', auto_now_add=True)
    is_approved = models.BooleanField('Одобрен', default=True)

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} → {self.anime.title}'
