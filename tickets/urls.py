from django.urls import path
from . import views

urlpatterns = [
    path('', views.TicketListCreateView.as_view(), name='ticket-list-create'),
    path('<uuid:id>/', views.TicketDetailView.as_view(), name='ticket-detail'),
    path('<uuid:ticket_id>/reply/', views.reply_ticket, name='ticket-reply'),
]
