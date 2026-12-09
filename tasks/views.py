from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import TaskForm
from .models import Task


def task_list(request):
    query = request.GET.get("q", "").strip()
    tasks = Task.objects.all()

    if query:
        tasks = tasks.filter(Q(title__icontains=query))

    paginator = Paginator(tasks, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "tasks/task_list.html",
        {
            "page_obj": page_obj,
            "query": query,
        },
    )


def task_add(request):
    if request.method == "POST":
        form = TaskForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Task added successfully.")
            return redirect("tasks:task_list")

        messages.error(request, "Please correct the errors below.")
    else:
        form = TaskForm()

    return render(
        request,
        "tasks/task_form.html",
        {
            "form": form,
            "heading": "Add a task",
        },
    )


def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)

        if form.is_valid():
            form.save()
            messages.success(request, "Task updated successfully.")
            return redirect("tasks:task_list")

        messages.error(request, "Please correct the errors below.")
    else:
        form = TaskForm(instance=task)

    return render(
        request,
        "tasks/task_form.html",
        {
            "form": form,
            "heading": "Edit task",
        },
    )


def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("tasks:task_list")

    return render(
        request,
        "tasks/task_confirm_delete.html",
        {"task": task},
    )


@require_POST
def task_toggle_complete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.completed = not task.completed
    task.save(update_fields=["completed"])

    if task.completed:
        messages.success(request, f'"{task.title}" marked complete.')
    else:
        messages.success(request, f'"{task.title}" marked incomplete.')

    return redirect("tasks:task_list")