import stripe
from datetime import datetime
from django.utils import timezone
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from organizations.models import Membership
from billing.models import Subscription

stripe.api_key = settings.STRIPE_SECRET_KEY


class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        membership = Membership.objects.filter(user=request.user).first()
        if not membership:
            return Response({"detail": "No organization for this user"},
                            status=status.HTTP_400_BAD_REQUEST)
        org = membership.organization
        sub, _ = Subscription.objects.get_or_create(organization=org)

        try:
            session = stripe.checkout.Session.create(
                mode="subscription",
                line_items=[{"price": settings.STRIPE_PRICE_ID_BASIC, "quantity": 1}],
                customer_email=request.user.email or None,
                success_url=f"{settings.FRONTEND_URL}/billing?status=success",
                cancel_url=f"{settings.FRONTEND_URL}/billing?status=cancel",
                metadata={"organization_id": str(org.id)},
            )
            sub.stripe_customer_id = session.customer or ""
            sub.save(update_fields=["stripe_customer_id"])
            return Response({"url": session.url, "session_id": session.id})
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except Exception:
        return HttpResponse(status=400)

    obj = event["data"]["object"]

    if event["type"] == "checkout.session.completed":
        org_id = (obj.get("metadata") or {}).get("organization_id")
        if org_id:
            Subscription.objects.update_or_create(
                organization_id=org_id,
                defaults={
                    "stripe_customer_id": obj.get("customer") or "",
                    "stripe_subscription_id": obj.get("subscription") or "",
                    "status": "ACTIVE",
                },
            )

    elif event["type"] in ("customer.subscription.updated", "customer.subscription.deleted"):
        sub_id = obj.get("id")
        status_map = {"active": "ACTIVE", "past_due": "PAST_DUE",
                      "canceled": "CANCELED", "incomplete": "INCOMPLETE"}
        new_status = status_map.get(obj.get("status", ""), "INCOMPLETE")
        updates = {"status": new_status}
        cpe = obj.get("current_period_end")
        if cpe:
            updates["current_period_end"] = timezone.make_aware(
                datetime.fromtimestamp(cpe, timezone.UTC))
        Subscription.objects.filter(stripe_subscription_id=sub_id).update(**updates)

    return HttpResponse(status=200)

from rest_framework import generics, permissions
from .models import Order, Quote, Invoice
from .serializers import OrderSerializer, QuoteSerializer, InvoiceSerializer


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class QuoteCreateView(generics.CreateAPIView):
    serializer_class = QuoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class QuoteListView(generics.ListAPIView):
    serializer_class = QuoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Quote.objects.filter(user=self.request.user)


class InvoiceListView(generics.ListAPIView):
    serializer_class = InvoiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Invoice.objects.filter(user=self.request.user)
