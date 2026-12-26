from django.urls import path, include
from rest_framework.routers import DefaultRouter
from ai import views  # split: resolve to ai.views package

app_name = "ai"

router = DefaultRouter()
router.register(r"knowledge", views.AIKnowledgeViewSet, basename="knowledge")
router.register(r"documents", views.DocumentViewSet, basename="documents")
router.register(r"chat-history", views.ChatHistoryViewSet, basename="chat-history")
router.register(r"import-jobs", views.ImportJobViewSet, basename="import-jobs")
router.register(r"recommendations", views.AIRecommendationViewSet, basename="recommendations")

urlpatterns = [
    path("", include(router.urls)),
    # Additional custom endpoints
    path("chat/", views.ChatView.as_view(), name="chat"),
    path("search/", views.KnowledgeSearchView.as_view(), name="search"),
    path("embed/", views.EmbeddingTestView.as_view(), name="embed-test"),
]
from django.urls import include, path
urlpatterns += [path('', include('ai.urls.gap2'))]
