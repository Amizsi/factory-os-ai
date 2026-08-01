
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Form, FormField, FormSubmission
from .serializers import (
    FormSerializer, FormListSerializer, FormFieldSerializer,
    FormSubmissionSerializer, FormSubmitSerializer, FormApproveSerializer
)


class FormViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "code", "description", "category"]

    def get_serializer_class(self):
        if self.action == "list":
            return FormListSerializer
        return FormSerializer

    def get_queryset(self):
        return Form.objects.filter(tenant=self.request.tenant).prefetch_related("fields")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        form = self.get_object()
        form.status = "published"
        form.save()
        return Response({"status": "published"})

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        form = self.get_object()
        serializer = FormSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        submission = FormSubmission.objects.create(
            form=form, tenant=request.tenant,
            data=serializer.validated_data["data"],
            submitted_by=request.user,
            geo_location=serializer.validated_data.get("geo_location", {}),
            device_info=serializer.validated_data.get("device_info", {}),
        )
        return Response(FormSubmissionSerializer(submission).data, status=201)

    @action(detail=True, methods=["get"])
    def submissions(self, request, pk=None):
        form = self.get_object()
        subs = FormSubmission.objects.filter(form=form, tenant=request.tenant).order_by("-submitted_at")
        return Response(FormSubmissionSerializer(subs, many=True).data)


class FormFieldViewSet(viewsets.ModelViewSet):
    serializer_class = FormFieldSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return FormField.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class FormSubmissionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = FormSubmissionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return FormSubmission.objects.filter(tenant=self.request.tenant).select_related("form", "submitted_by")

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        sub = self.get_object()
        serializer = FormApproveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data["approved"]:
            sub.status = "approved"
            sub.approved_by = request.user
            sub.approved_at = timezone.now()
        else:
            sub.status = "rejected"
            sub.rejection_reason = serializer.validated_data.get("rejection_reason", "")
        sub.save()
        return Response(FormSubmissionSerializer(sub).data)
