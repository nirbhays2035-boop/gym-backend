from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/', include('accounts.urls')),
    path('api/v1/gyms/', include('gyms.urls')),
    path('api/v1/members/', include('members.urls')),
    path('api/v1/plans/', include('plans.urls')),
    path('api/v1/payments/', include('payments.urls')),
    path('api/v1/attendance/', include('attendance.urls')),
    path('api/v1/classes/', include('classes.urls')),
    path('api/v1/tickets/', include('tickets.urls')),
    # Docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]