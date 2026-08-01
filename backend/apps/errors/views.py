from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import ErrorGroup, ErrorLog, ErrorComment
from apps.core.permissions import IsSuperAdmin


class ErrorGroupViewSet(viewsets.ModelViewSet):
    """Error groups (Sentry-like grouping)."""
    queryset = ErrorGroup.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'severity', 'environment']
    search_fields = ['error_type', 'message', 'module']
    ordering = ['-last_seen']
    permission_classes = [IsSuperAdmin]

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        group = self.get_object()
        group.assignee_id = request.data.get('user_id')
        group.save()
        return Response({'status': 'assigned'})

    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        group = self.get_object()
        group.status = 'resolved'
        group.save()
        return Response({'status': 'resolved'})

    @action(detail=True, methods=['post'])
    def add_comment(self, request, pk=None):
        group = self.get_object()
        comment = ErrorComment.objects.create(
            group=group,
            user=request.user,
            text=request.data.get('text', ''),
        )
        return Response({'id': str(comment.id), 'text': comment.text, 'created_at': comment.created_at})
