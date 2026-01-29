from django.urls import path
from . import views   

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('', views.task_list, name='task_list'),
    path('create/', views.task_create, name='task_create'),
    path('complete/<int:id>/', views.task_complete, name='task_complete'),

    # API URLs
    path('api/tasks/', views.TaskListView.as_view(), name='api_task_list'),
    path('api/update/<int:pk>/', views.update_task, name='api_update_task'),
    path('api/report/<int:pk>/', views.task_report, name='api_task_report'),
]

