from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('patient/<str:patient_id>/', views.patient_detail, name='patient_detail'),
    path('patient/<str:patient_id>/comment/', views.add_comment, name='add_comment'),
    path('patient/<str:patient_id>/export/', views.export_report, name='export_report'),
    path('api/patients/', views.api_patients, name='api_patients'),
    path('api/sensor_data/<str:patient_id>/', views.api_sensor_data, name='api_sensor_data'),
]
