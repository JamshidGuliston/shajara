from rest_framework import serializers
from .models import Person, Marriage


class PersonSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    father_name = serializers.CharField(source='father.full_name', read_only=True)
    mother_name = serializers.CharField(source='mother.full_name', read_only=True)
    children_count = serializers.SerializerMethodField()

    class Meta:
        model = Person
        fields = (
            'id', 'first_name', 'last_name', 'middle_name', 'full_name',
            'gender', 'birth_date', 'death_date', 'birth_place',
            'photo', 'bio', 'phone', 'address',
            'father', 'father_name', 'mother', 'mother_name',
            'user', 'is_alive', 'children_count',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at', 'user')

    def get_children_count(self, obj):
        return obj.children_as_father.count() + obj.children_as_mother.count()


class PersonTreeSerializer(serializers.ModelSerializer):
    """Daraxt ko'rinishi uchun - farzandlar recursive"""
    full_name = serializers.ReadOnlyField()
    children = serializers.SerializerMethodField()
    spouse = serializers.SerializerMethodField()

    class Meta:
        model = Person
        fields = (
            'id', 'first_name', 'last_name', 'full_name',
            'gender', 'birth_date', 'death_date', 'photo',
            'is_alive', 'father', 'mother', 'children', 'spouse',
        )

    def get_children(self, obj):
        children = list(obj.children_as_father.all()) + list(obj.children_as_mother.all())
        # Duplicate bo'lishini oldini olish
        unique_children = {c.id: c for c in children}.values()
        return PersonTreeSerializer(unique_children, many=True, context=self.context).data

    def get_spouse(self, obj):
        if obj.gender == 'M':
            marriage = obj.marriages_as_husband.filter(status='married').first()
            if marriage:
                return PersonSerializer(marriage.wife, context=self.context).data
        else:
            marriage = obj.marriages_as_wife.filter(status='married').first()
            if marriage:
                return PersonSerializer(marriage.husband, context=self.context).data
        return None


class MarriageSerializer(serializers.ModelSerializer):
    husband_name = serializers.CharField(source='husband.full_name', read_only=True)
    wife_name = serializers.CharField(source='wife.full_name', read_only=True)

    class Meta:
        model = Marriage
        fields = (
            'id', 'husband', 'husband_name', 'wife', 'wife_name',
            'marriage_date', 'divorce_date', 'status',
        )
