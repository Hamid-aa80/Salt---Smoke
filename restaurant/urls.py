from django.urls import path

from . import views

urlpatterns = [
    path("health", views.health),
    path("docs", views.api_docs),
    path("reservations", views.reservations),
    path("reservations/<int:reservation_id>", views.reservation_detail),
    path("newsletter/signup", views.newsletter_signup),
    path("newsletter/signups", views.newsletter_signups),
    path("menu", views.menu_items),
    path("menu/<int:item_id>", views.menu_item_detail),
]
