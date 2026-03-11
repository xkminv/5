import logging
from django.conf import settings
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from django.core.management.base import BaseCommand
from django_apscheduler.jobstores import DjangoJobStore
from django.core.mail import send_mail
from django.utils import timezone
import datetime
from news.models import Post, User

logger = logging.getLogger(__name__)

# Функция рассылки (Требование задания)
def weekly_newsletter():
    last_week = timezone.now() - datetime.timedelta(days=7)
    recent_posts = Post.objects.filter(created_at__gte=last_week)

    if not recent_posts.exists(): return

    for user in User.objects.all():
        if user.email:
            user_categories = user.categories.all()
            if user_categories.exists():
                user_posts = recent_posts.filter(categories__in=user_categories).distinct()
                if user_posts.exists():
                    subject = 'Свежие статьи за неделю!'
                    message = 'Новые статьи по вашим подпискам:\n\n'
                    for post in user_posts:
                        url = f"{settings.SITE_URL}{post.get_absolute_url()}"
                        message += f'- {post.title}: {url}\n'

                    send_mail(
                        subject=subject, message=message,
                        from_email=settings.DEFAULT_FROM_EMAIL, recipient_list=[user.email]
                    )

class Command(BaseCommand):
    help = "Runs apscheduler."
    def handle(self, *args, **options):
        scheduler = BlockingScheduler(timezone=settings.TIME_ZONE)
        scheduler.add_jobstore(DjangoJobStore(), "default")

        # Запуск каждую пятницу в 18:00
        scheduler.add_job(
            weekly_newsletter,
            trigger=CronTrigger(day_of_week="fri", hour="18", minute="00"),
            id="weekly_newsletter", max_instances=1, replace_existing=True,
        )
        logger.info("Added job 'weekly_newsletter'.")
        try:
            logger.info("Starting scheduler...")
            scheduler.start()
        except KeyboardInterrupt:
            logger.info("Stopping scheduler...")
            scheduler.shutdown()
