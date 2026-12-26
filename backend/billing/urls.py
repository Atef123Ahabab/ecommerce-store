from django.urls import path
from billing.views import CheckoutView, stripe_webhook

urlpatterns = [
    path("billing/checkout/", CheckoutView.as_view(), name="billing-checkout"),
    path("webhooks/stripe/", stripe_webhook, name="stripe-webhook"),
]

from .views import OrderListView, QuoteCreateView, QuoteListView, InvoiceListView
urlpatterns += [
    path("billing/orders/", OrderListView.as_view(), name="order-list"),
    path("billing/quotes/", QuoteListView.as_view(), name="quote-list"),
    path("billing/quotes/create/", QuoteCreateView.as_view(), name="quote-create"),
    path("billing/invoices/", InvoiceListView.as_view(), name="invoice-list"),
]
