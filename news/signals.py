from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from django.contrib.auth.models import User, Group
from django.core.mail import send_mail
from django.conf import settings
from .models import Post

# 1. Добавление в группу common и Приветственное письмо
@receiver(post_save, sender=User)
def welcome_and_group(sender, instance, created, **kwargs):
    if created:
        try:
            group = Group.objects.get(name='common')
            instance.groups.add(group)
        except Group.DoesNotExist:
            pass

        # Приветственное письмо (Требование задания)
        send_mail(
            subject=f'Добро пожаловать, {instance.username}!',
            message=f'Привет, {instance.username}! Вы успешно зарегистрировались.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[instance.email]
        )

# 2. Рассылка подписчикам при новой статье (Требование задания)
@receiver(m2m_changed, sender=Post.categories.through)
def notify_subscribers(sender, instance, action, **kwargs):
    if action == 'post_add':
        emails = set()
        for cat in instance.categories.all():
            for user in cat.subscribers.all():
                if user.email:
                    emails.add(user.email)

        if emails:
            subject = f'Новая статья: {instance.title}'
            preview = instance.text[:50] + '...' if len(instance.text) > 50 else instance.text
            url = f"{settings.SITE_URL}{instance.get_absolute_url()}"
            message = f'Новая статья!\n\n{instance.title}\n{preview}\n\nЧитать: {url}'

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=list(emails)
            )
