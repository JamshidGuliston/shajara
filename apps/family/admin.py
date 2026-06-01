from django.contrib import admin
from .models import Person, Marriage


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'gender', 'birth_date', 'father', 'is_alive', 'user')
    list_filter = ('gender', 'is_alive')
    search_fields = ('first_name', 'last_name', 'middle_name', 'phone')
    raw_id_fields = ('father', 'mother', 'user', 'added_by')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Marriage)
class MarriageAdmin(admin.ModelAdmin):
    list_display = ('husband', 'wife', 'status', 'marriage_date')
    list_filter = ('status',)
    raw_id_fields = ('husband', 'wife')
