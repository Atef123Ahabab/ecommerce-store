from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from django.contrib.auth.models import User

from users.serializers import UserSerializer, RegisterSerializer
from users.permissions import IsAdmin, IsUser


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            _bootstrap_first_admin_and_org(user)
            return Response({"message": "User registered successfully."})
        return Response(serializer.errors, status=400)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        user = User.objects.filter(username=username).first()
        if user and user.check_password(password):
            refresh = RefreshToken.for_user(user)
            profile = getattr(user, "profile", None)
            return Response(
                {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                    "role": (
                        "ADMIN" if getattr(user, "is_staff", False) or getattr(user, "is_superuser", False)
                        else getattr(profile, "role", "CUSTOMER")
                    ),
                    "username": user.username,
                }
            )
        return Response({"error": "Invalid credentials"}, status=400)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class AdminOnlyView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        return Response({"message": "Welcome, admin!"})


class UserOnlyView(APIView):
    permission_classes = [IsUser]

    def get(self, request):
        return Response({"message": "Welcome, regular user!"})


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from django.contrib.auth import get_user_model


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        profile = getattr(request.user, "profile", None)
        return bool(profile and profile.role == "ADMIN")


class ChangeRoleView(APIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        U = get_user_model()
        try:
            user = U.objects.get(pk=pk)
        except U.DoesNotExist:
            return Response({"detail": "User not found"}, status=status.HTTP_404_NOT_FOUND)
        role = request.data.get("role")
        if role not in ("ADMIN", "DEALER", "DISTRIBUTOR", "SALES_REP", "SELLER", "CUSTOMER"):
            return Response({"detail": "Invalid role"}, status=status.HTTP_400_BAD_REQUEST)
        profile, _ = user.profile.__class__.objects.get_or_create(user=user)
        profile.role = role
        profile.save()
        return Response({"id": str(user.id), "username": user.username, "role": role})


def _bootstrap_first_admin_and_org(user):
    """If this is the first non-superuser account, promote to ADMIN and give it an org."""
    from organizations.models import Organization, Membership
    from django.contrib.auth import get_user_model
    U = get_user_model()
    total = U.objects.filter(is_superuser=False).count()
    profile, _ = user.profile.__class__.objects.get_or_create(user=user)
    if total <= 1 and profile.role != "ADMIN":
        profile.role = "ADMIN"
        profile.save()
        org, _ = Organization.objects.get_or_create(name=f"{user.username}'s organization")
        Membership.objects.get_or_create(user=user, organization=org, defaults={"role": "OWNER"})
    else:
        Membership.objects.get_or_create(
            user=user,
            organization=Organization.objects.get_or_create(name=f"{user.username}'s organization")[0],
            defaults={"role": "OWNER"},
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh = request.data.get("refresh")
        if not refresh:
            return Response({"detail": "refresh token required"}, status=400)
        try:
            RefreshToken(refresh).blacklist()
        except TokenError:
            return Response({"detail": "Invalid or expired token"}, status=400)
        return Response({"detail": "Logged out"})
