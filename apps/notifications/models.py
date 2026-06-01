from django.db import models
from django.conf import settings


class Notification(models.Model):
    NOTIF_TYPES = [
        ('invitation', 'Taklifnoma'),
        ('event_reminder', 'Tadbir eslatmasi'),
        ('family_request', 'Oila so\'rovi'),
        ('new_member', 'Yangi a\'zo'),
        ('system', 'Tizim xabari'),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='notifications', verbose_name='Qabul qiluvchi'
    )
    notif_type = models.CharField(
        max_length=20, choices=NOTIF_TYPES, default='system', verbose_name='Tur'
    )
    title = models.CharField(max_length=200, verbose_name='Sarlavha')
    message = models.TextField(verbose_name='Xabar')
    is_read = models.BooleanField(default=False, verbose_name='O\'qildi')
    created_at = models.DateTimeField(auto_now_add=True)

    # Ixtiyoriy - qaysi obyektga bog'liq
    related_event_id = models.PositiveIntegerField(null=True, blank=True)
    related_person_id = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = 'Bildirishnoma'
        verbose_name_plural = 'Bildirishnomalar'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient} - {self.title}"
