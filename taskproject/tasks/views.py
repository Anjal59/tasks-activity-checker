from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required

from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes

from .models import Task
from .serializers import TaskSerializer
from .forms import TaskForm


# -------------------- HTML BASED CUSTOM VIEWS --------------------

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('task_list')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})

    return render(request, 'login.html')


@login_required
def task_list(request):
    tasks = Task.objects.all()
    return render(request, 'task_list.html', {'tasks': tasks})


@login_required
def task_create(request):
    form = TaskForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('task_list')

    return render(request, 'task_create.html', {'form': form})


@login_required
def task_complete(request, id):
    task = get_object_or_404(Task, id=id)

    if request.method == 'POST':
        task.worked_hours = request.POST.get('worked_hours')
        task.completion_report = request.POST.get('report')
        task.status = 'Completed'
        task.save()
        return redirect('task_list')

    return render(request, 'task_complete.html', {'task': task})


# -------------------- API BASED CUSTOM VIEWS --------------------

class TaskListView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(assigned_to=self.request.user)


@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_task(request, pk):
    try:
        task = Task.objects.get(pk=pk, assigned_to=request.user)
    except Task.DoesNotExist:
        return Response({'error': 'Task not found'}, status=404)
    
    status_value = request.data.get('status')
    report = request.data.get('completion_report')
    hours = request.data.get('worked_hours')

    if status_value == 'Completed':
        if not report or not hours:
            return Response({'error': 'Completion report and worked hours are required'}, status=400)
        task.completion_report = report
        task.worked_hours = hours

    task.status = status_value
    task.save()

    return Response({'message': 'Task updated successfully'})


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
