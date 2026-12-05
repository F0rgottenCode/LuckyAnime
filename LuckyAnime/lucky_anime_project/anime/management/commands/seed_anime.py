from django.core.management.base import BaseCommand
from anime.models import Anime, Episode, Genre


class Command(BaseCommand):
    help = 'Наполняет базу данных тестовыми жанрами, аниме и сериями'

    def handle(self, *args, **options):
        genres_data = [
            ('Экшен', 'action'),
            ('Фэнтези', 'fantasy'),
            ('Приключения', 'adventure'),
            ('Драма', 'drama'),
            ('Сёнен', 'shounen'),
            ('Фантастика', 'sci-fi'),
            ('Комедия', 'comedy'),
            ('Романтика', 'romance'),
        ]
        genres = {}
        for name, slug in genres_data:
            obj, _ = Genre.objects.get_or_create(slug=slug, defaults={'name': name})
            genres[slug] = obj

        sample_video = 'https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4'

        animes_data = [
            {
                'title': 'Провожающая в последний путь Фрирен',
                'original_title': 'Sousou no Frieren',
                'slug': 'frieren-beyond-journeys-end',
                'description': 'После десятилетнего похода и победы над Королём Демонов эльфийка-маг Фрирен отправляется в новое путешествие, чтобы лучше понять людей и ценность быстротечной жизни.',
                'poster_url': 'https://images.unsplash.com/photo-1578632767115-351597cf2477?w=500&q=80',
                'banner_url': 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=1400&q=80',
                'release_year': 2023,
                'status': Anime.STATUS_RELEASED,
                'anime_type': Anime.TYPE_TV,
                'studio': 'Madhouse',
                'rating': 9.3,
                'age_rating': '16+',
                'is_featured': True,
                'genre_slugs': ['fantasy', 'adventure', 'drama'],
                'episodes': 4,
            },
            {
                'title': 'Поднятие уровня в одиночку',
                'original_title': 'Ore dake Level Up na Ken',
                'slug': 'solo-leveling',
                'description': 'В мире, где появились врата в подземелья с монстрами, самый слабый охотник Сон Джин-Ву получает уникальную систему, позволяющую ему бесконечно повышать свой уровень.',
                'poster_url': 'https://images.unsplash.com/photo-1618336753974-aae8e04506aa?w=500&q=80',
                'banner_url': 'https://images.unsplash.com/photo-1534447677768-be436bb09401?w=1400&q=80',
                'release_year': 2024,
                'status': Anime.STATUS_ONGOING,
                'anime_type': Anime.TYPE_TV,
                'studio': 'A-1 Pictures',
                'rating': 8.9,
                'age_rating': '16+',
                'is_featured': True,
                'genre_slugs': ['action', 'fantasy', 'adventure'],
                'episodes': 5,
            },
            {
                'title': 'Магическая битва',
                'original_title': 'Jujutsu Kaisen',
                'slug': 'jujutsu-kaisen',
                'description': 'Школьник Юдзи Итадори проглатывает проклятый палец древнего демона Сукуны и вступает в тайный колледж магов, чтобы бороться с проклятиями.',
                'poster_url': 'https://images.unsplash.com/photo-1607604276583-eef5d076aa5f?w=500&q=80',
                'banner_url': 'https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=1400&q=80',
                'release_year': 2023,
                'status': Anime.STATUS_ONGOING,
                'anime_type': Anime.TYPE_TV,
                'studio': 'MAPPA',
                'rating': 8.8,
                'age_rating': '18+',
                'is_featured': True,
                'genre_slugs': ['action', 'shounen', 'fantasy'],
                'episodes': 3,
            },
            {
                'title': 'Киберпанк: Бегущие по краю',
                'original_title': 'Cyberpunk: Edgerunners',
                'slug': 'cyberpunk-edgerunners',
                'description': 'В футуристическом Найт-Сити, одержимом технологиями и модификациями тела, уличный парень решает выжить, став наёмником вне закона.',
                'poster_url': 'https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=500&q=80',
                'banner_url': 'https://images.unsplash.com/photo-1519608487953-e999c86e7455?w=1400&q=80',
                'release_year': 2022,
                'status': Anime.STATUS_RELEASED,
                'anime_type': Anime.TYPE_ONA,
                'studio': 'Trigger',
                'rating': 8.7,
                'age_rating': '18+',
                'is_featured': False,
                'genre_slugs': ['action', 'sci-fi', 'drama'],
                'episodes': 3,
            },
            {
                'title': 'Твоё имя',
                'original_title': 'Kimi no Na wa.',
                'slug': 'your-name',
                'description': 'Токийский парень Таки и девушка Мицуха из провинции обнаруживают, что между ними существует загадочная связь — во сне они меняются телами.',
                'poster_url': 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=500&q=80',
                'banner_url': 'https://images.unsplash.com/photo-1464802686167-b939a6910659?w=1400&q=80',
                'release_year': 2016,
                'status': Anime.STATUS_RELEASED,
                'anime_type': Anime.TYPE_MOVIE,
                'studio': 'CoMix Wave Films',
                'rating': 9.1,
                'age_rating': '12+',
                'is_featured': False,
                'genre_slugs': ['drama', 'romance', 'fantasy'],
                'episodes': 1,
            },
        ]

        for data in animes_data:
            ep_count = data.pop('episodes')
            genre_slugs = data.pop('genre_slugs')
            anime, created = Anime.objects.get_or_create(slug=data['slug'], defaults=data)
            anime.genres.set([genres[s] for s in genre_slugs])
            if created:
                for i in range(1, ep_count + 1):
                    Episode.objects.create(
                        anime=anime,
                        number=i,
                        title=f'Эпизод {i}',
                        video_url=sample_video,
                        duration_minutes=24,
                    )

        self.stdout.write(self.style.SUCCESS('Демо-данные YummyAnime успешно загружены!'))
