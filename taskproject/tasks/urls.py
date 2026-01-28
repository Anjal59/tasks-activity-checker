from django.urls import path
from .views import TaskListView, update_task, task_report
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('tasks/', TaskListView.as_view(), name='tasks_list'),
    path('tasks/<int:pk>/', update_task, name='update_task'),
    path('tasks/<int:pk>/report/', task_report, name='task_report'),
]
