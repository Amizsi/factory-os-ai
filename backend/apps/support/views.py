from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import SupportTicket, TicketMessage, KnowledgeBaseArticle, Announcement
from apps.core.permissions import IsTenantAdmin

class TicketViewSet(viewsets.ModelViewSet):
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'description']
    def get_queryset(self):
        return SupportTicket.objects.filter(tenant=self.request.tenant) if self.request.tenant else SupportTicket.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
    @action(detail=True, methods=['post'])
    def add_message(self, request, pk=None):
        ticket = self.get_object()
        msg = TicketMessage.objects.create(ticket=ticket, user=request.user, message=request.data.get('message', ''))
        return Response({'id': str(msg.id), 'message': msg.message, 'created_at': msg.created_at})

class ArticleViewSet(viewsets.ModelViewSet):
    queryset = KnowledgeBaseArticle.objects.filter(is_published=True)
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'content', 'tags']
    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        article = self.get_object()
        article.views_count += 1
        article.save(update_fields=['views_count'])
        return Response({'count': article.views_count})

class AnnouncementViewSet(viewsets.ModelViewSet):
    queryset = Announcement.objects.filter(is_active=True)
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'content']
    permission_classes = [IsTenantAdmin]
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
