from django.db import models
from django.conf import settings


class Event(models.Model):
    EVENT_TYPES = [
        ('wedding', 'To\'y'),
        ('funeral', 'Aza'),
        ('birthday', 'Tug\'ilgan kun'),
        ('gathering', 'Yig\'in'),
        ('circumcision', 'Sunnat to\'yi'),
        ('engagement', 'Unashtiruv'),
        ('other', 'Boshqa'),
    ]

    title = models.CharField(max_length=200, verbose_name='Nomi')
    description = models.TextField(blank=True, verbose_name='Tavsif')
    event_type = models.CharField(
        max_length=20, choices=EVENT_TYPES, default='gathering', verbose_name='Tur'
    )
    date = models.DateTimeField(verbose_name='Sana va vaqt')
    location = models.CharField(max_length=300, verbose_name='Joyi')
    location_url = models.URLField(blank=True, verbose_name='Xarita manzili')
    image = models.ImageField(upload_to='events/', null=True, blank=True, verbose_name='Rasm')

    # Kim yaratgan
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='created_events', verbose_name='Yaratuvchi'
    )

    # Qaysi shaxsga oid (masalan, to'y - kuyov, aza - marhum)
    related_person = models.ForeignKey(
        'family.Person', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='events', verbose_name='Bog\'liq shaxs'
    )

    is_public = models.BooleanField(default=False, verbose_name='Hammaga ochiq')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Tadbir'
        verbose_name_plural = 'Tadbirlar'
        ordering = ['-date']

    def __str__(self):
        return f"{self.get_event_type_display()} - {self.title}"


class Invitation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),
        ('accepted', 'Qabul qilindi'),
        ('declined', 'Rad etildi'),
        ('maybe', 'Ehtimol'),
    ]

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE,
        related_name='invitations', verbose_name='Tadbir'
    )
    # Taklif qilingan shaxs (ro'yxatdan o'tmagan ham bo'lishi mumkin)
    invitee_person = models.ForeignKey(
        'family.Person', null=True, blank=True, on_delete=models.CASCADE,
        related_name='invitations', verbose_name='Taklif qilingan shaxs'
    )
    invitee_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE,
        related_name='invitations_received', verbose_name='Taklif qilingan foydalanuvchi'
    )
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='invitations_sent', verbose_name='Kim taklif qildi'
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Holat'
    )
    note = models.TextField(blank=True, verbose_name='Izoh')
    sent_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Taklifnoma'
        verbose_name_plural = 'Taklifnomalar'

    def __str__(self):
        invitee = self.invitee_person or self.invitee_user
        return f"{self.event} -> {invitee}"
