import logging
from datetime import timedelta

import requests
from celery import shared_task
from celery.exceptions import OperationalError
from dateutil.relativedelta import relativedelta
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.mail import send_mail
from django.db.models import Sum
from django.utils import timezone

from .models import Answer, Question, Tag

logger = logging.getLogger(__name__)


@shared_task
def tags():
    rows = list(Tag.objects.popular(timezone.now() - relativedelta(months=3)))
    cache.set('popular_tags', rows)
    return rows


@shared_task
def members():
    since = timezone.now() - timedelta(days=7)
    rating = {}
    for model in (Question, Answer):
        rows = model.objects.filter(created_at__gte=since).annotate(
            score=Sum('likes__value', default=0)
        ).order_by().values_list('author_id', 'score')
        for user_id, score in rows:
            rating[user_id] = max(score, rating.get(user_id, score))
    ids = sorted(rating, key=lambda pk: (-rating[pk], pk))[:10]
    users = get_user_model().objects.in_bulk(ids)
    names = [users[pk].first_name or users[pk].username for pk in ids if pk in users]
    cache.set('best_members', names)
    return names


@shared_task
def publish(answer_id, question_id):
    response = requests.post(
        settings.CENTRIFUGO_API_URL,
        headers={'X-API-Key': settings.CENTRIFUGO_API_KEY},
        json={'channel': f'answers:{question_id}', 'data': {'id': answer_id}},
        timeout=5,
    )
    response.raise_for_status()
    if response.json().get('error'):
        raise ValueError('Centrifugo не принял сообщение.')


@shared_task
def email(answer_id, url):
    answer = Answer.objects.select_related('question__author').filter(pk=answer_id).first()
    if answer and answer.question.author.email:
        send_mail(
            'Новый ответ на ваш вопрос',
            f'{answer.question.title}\n\n{answer.text}\n\n{url}',
            settings.DEFAULT_FROM_EMAIL,
            [answer.question.author.email],
        )


def notify(answer, url):
    try:
        publish.delay(answer.pk, answer.question_id)
        email.delay(answer.pk, url)
    except OperationalError:
        logger.exception('Не удалось поставить уведомления в очередь.')
