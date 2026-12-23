from django.urls import path
from . import views

app_name = "machines"

urlpatterns = [
    path("", views.DeviceListView.as_view(), name="device_list"),
    path("create/", views.DeviceCreateView.as_view(), name="device_create"),
    path("update/<uuid:pk>/", views.DeviceUpdateView.as_view(), name="device_update"),
    path("delete/<uuid:pk>/", views.DeviceDeleteView.as_view(), name="device_delete"),
    path("wake/<uuid:pk>/", views.DeviceWakeView.as_view(), name="device_wake"),
    path("setup/", views.SetupGuideView.as_view(), name="setup_guide"),
]
