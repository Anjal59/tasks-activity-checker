from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from .models import Task
from .serializers import TaskSerializer
from rest_framework_simplejwt.tokens import RefreshToken

# JWT Authentication is handled by DRF SimpleJWT views (default)

# GET all tasks assigned to logged-in user
class TaskListView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(assigned_to=self.request.user)

# PUT task status and report
@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_task(request, pk):
    try:
        task = Task.objects.get(pk=pk, assigned_to=request.user)
    except Task.DoesNotExist:
        return Response({'error': 'Task not found'}, status=404)
    
    status = request.data.get('status')
    report = request.data.get('completion_report')
    hours = request.data.get('worked_hours')

    if status == 'Completed':
        if not report or not hours:
            return Response({'error': 'Completion report and worked hours are required'}, status=400)
        task.completion_report = report
        task.worked_hours = hours

    task.status = status
    task.save()
    return Response({'message': 'Task updated successfully'})

# GET task report (Admin/SuperAdmin only)
@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def task_report(request, pk):
    try:
        task = Task.objects.get(pk=pk, status='Completed')
    except Task.DoesNotExist:
        return Response({'error': 'Completed task not found'}, status=404)
    
    data = {
        'title': task.title,
        'assigned_to': task.assigned_to.username,
        'completion_report': task.completion_report,
        'worked_hours': task.worked_hours,
    }
    return Response(data)

