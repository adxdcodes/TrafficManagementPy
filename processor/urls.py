from django.urls import path
from . import views

urlpatterns = [
    path('videos/', views.VideoUploadView.as_view(), name='video-upload'),
    path('videos/<int:pk>/', views.VideoJobDetail.as_view(), name='video-detail'),
    path('cameras/', views.CameraListView.as_view(), name='camera-list'),
    path('streams/assign/', views.AssignCameraToStreamView.as_view(), name='assign-stream'),
]
