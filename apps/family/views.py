from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Person, Marriage
from .serializers import PersonSerializer, PersonTreeSerializer, MarriageSerializer


class PersonViewSet(viewsets.ModelViewSet):
    serializer_class = PersonSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Person.objects.select_related('father', 'mother', 'user').all()

    def perform_create(self, serializer):
        serializer.save(added_by=self.request.user)

    @action(detail=True, methods=['get'])
    def tree(self, request, pk=None):
        """Shaxsning daraxt ko'rinishini qaytaradi"""
        person = self.get_object()
        serializer = PersonTreeSerializer(person, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def ancestors(self, request, pk=None):
        """Barcha ajdodlarni qaytaradi"""
        person = self.get_object()
        ancestors = person.get_ancestors()
        serializer = PersonSerializer(ancestors, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def descendants(self, request, pk=None):
        """Barcha avlodlarni qaytaradi"""
        person = self.get_object()
        descendants = person.get_descendants()
        serializer = PersonSerializer(descendants, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def children(self, request, pk=None):
        """Farzandlarni qaytaradi"""
        person = self.get_object()
        children = list(person.children_as_father.all()) + list(person.children_as_mother.all())
        serializer = PersonSerializer(children, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def roots(self, request):
        """Otasi bo'lmagan (katta ajdodlar) shaxslarni qaytaradi"""
        roots = Person.objects.filter(father__isnull=True)
        serializer = PersonSerializer(roots, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def my_family(self, request):
        """Login qilgan foydalanuvchining oila a'zolarini qaytaradi"""
        try:
            person = request.user.person
        except Person.DoesNotExist:
            return Response(
                {'detail': "Siz hali shajara tizimiga qo'shilmagansiz"}, status=404
            )

        family = set()
        family.add(person)
        if person.father:
            family.add(person.father)
        if person.mother:
            family.add(person.mother)
        family.update(person.children_as_father.all())
        family.update(person.children_as_mother.all())

        serializer = PersonSerializer(list(family), many=True, context={'request': request})
        return Response(serializer.data)


class MarriageViewSet(viewsets.ModelViewSet):
    serializer_class = MarriageSerializer
    permission_classes = (permissions.IsAuthenticated,)
    queryset = Marriage.objects.select_related('husband', 'wife').all()
