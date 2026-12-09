from django.core.cache import cache

from .tasks import members, tags


def sidebar(request):
    popular = cache.get('popular_tags')
    best = cache.get('best_members')
    return {
        'popular_tags': tags() if popular is None else popular,
        'best_members': members() if best is None else best,
    }
