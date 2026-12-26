from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import DealerApplication
from .serializers import DealerApplicationSerializer


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        profile = getattr(request.user, "profile", None)
        return bool(profile and profile.role == "ADMIN")


class DealerApplicationCreateView(generics.CreateAPIView):
    serializer_class = DealerApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class DealerApplicationListView(generics.ListAPIView):
    queryset = DealerApplication.objects.all().order_by("-created_at")
    serializer_class = DealerApplicationSerializer
    permission_classes = [IsAdminRole]


class DealerApplicationDecisionView(APIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        try:
            app = DealerApplication.objects.get(pk=pk)
        except DealerApplication.DoesNotExist:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        decision = request.data.get("status")
        if decision not in ("APPROVED", "REJECTED"):
            return Response({"detail": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)
        app.status = decision
        app.notes = request.data.get("notes", "")
        app.save()
        if decision == "APPROVED":
            profile = getattr(app.user, "profile", None)
            if profile:
                profile.role = "DEALER"
                profile.save()
        return Response(DealerApplicationSerializer(app).data)
