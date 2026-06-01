from django.db import models
from django.conf import settings


class Person(models.Model):
    GENDER_CHOICES = [
        ('M', 'Erkak'),
        ('F', 'Ayol'),
    ]

    # Asosiy ma'lumotlar
    first_name = models.CharField(max_length=100, verbose_name='Ism')
    last_name = models.CharField(max_length=100, verbose_name='Familiya')
    middle_name = models.CharField(max_length=100, blank=True, verbose_name='Otasining ismi')
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, verbose_name='Jinsi')
    birth_date = models.DateField(null=True, blank=True, verbose_name='Tug\'ilgan sana')
    death_date = models.DateField(null=True, blank=True, verbose_name='Vafot etgan sana')
    birth_place = models.CharField(max_length=200, blank=True, verbose_name='Tug\'ilgan joy')
    photo = models.ImageField(upload_to='persons/', null=True, blank=True, verbose_name='Rasm')
    bio = models.TextField(blank=True, verbose_name='Biografiya')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Telefon')
    address = models.TextField(blank=True, verbose_name='Manzil')

    # Shajara bog'liqliklar (o'ziga o'zi recursive)
    father = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='children_as_father', verbose_name='Otasi'
    )
    mother = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='children_as_mother', verbose_name='Onasi'
    )

    # Akkount bilan bog'liqlik (ixtiyoriy - ro'yxatdan o'tmagan ham bo'lishi mumkin)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='person', verbose_name='Foydalanuvchi'
    )

    # Kim qo'shgan
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='added_persons', verbose_name='Qo\'shgan'
    )

    is_alive = models.BooleanField(default=True, verbose_name='Tirik')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Shaxs'
        verbose_name_plural = 'Shaxslar'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    @property
    def full_name(self):
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        return ' '.join(parts)

    def get_ancestors(self):
        """Barcha ajdodlarni qaytaradi"""
        ancestors = []
        person = self
        while person.father:
            person = person.father
            ancestors.append(person)
        return ancestors

    def get_descendants(self):
        """Barcha avlodlarni qaytaradi (BFS)"""
        descendants = []
        queue = list(self.children_as_father.all()) + list(self.children_as_mother.all())
        while queue:
            child = queue.pop(0)
            descendants.append(child)
            queue += list(child.children_as_father.all()) + list(child.children_as_mother.all())
        return descendants


class Marriage(models.Model):
    STATUS_CHOICES = [
        ('married', 'Nikohda'),
        ('divorced', 'Ajrashgan'),
        ('widowed', 'Beva'),
    ]

    husband = models.ForeignKey(
        Person, on_delete=models.CASCADE,
        related_name='marriages_as_husband', verbose_name='Er'
    )
    wife = models.ForeignKey(
        Person, on_delete=models.CASCADE,
        related_name='marriages_as_wife', verbose_name='Xotin'
    )
    marriage_date = models.DateField(null=True, blank=True, verbose_name='Nikoh sanasi')
    divorce_date = models.DateField(null=True, blank=True, verbose_name='Ajrashish sanasi')
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='married', verbose_name='Holat'
    )

    class Meta:
        verbose_name = 'Nikoh'
        verbose_name_plural = 'Nikohlar'
        unique_together = ('husband', 'wife')

    def __str__(self):
        return f"{self.husband} + {self.wife}"
