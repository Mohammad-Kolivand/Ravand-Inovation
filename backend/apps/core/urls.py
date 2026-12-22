from django.urls import include, path

from apps.core.dashboard import DashboardSummaryView

urlpatterns = [
    path('dashboard/', DashboardSummaryView.as_view(), name='dashboard-summary'),
    path('auth/', include('apps.accounts.urls')),
    path('products/', include('apps.products.urls')),
    path('equipment/', include('apps.equipment.urls')),
    path('solutions/', include('apps.solutions.urls')),
    path('licenses/', include('apps.licenses.urls')),
    path('services/', include('apps.services.urls')),
    path('software/', include('apps.software.urls')),
    path('pages/', include('apps.pages.urls')),
    path('media/', include('apps.media_manager.urls')),
    path('seo/', include('apps.seo.urls')),
    path('settings/', include('apps.settings.urls')),
    path('audit-logs/', include('apps.audit_logs.urls')),
    path('careers/', include('apps.careers.urls')),
    path('articles/', include('apps.articles.urls')),
    path('contact/', include('apps.contact.urls')),
]
