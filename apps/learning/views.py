from django.shortcuts import render
from django.views.decorators.http import require_safe


@require_safe
def demo(request):
    """Client-side prototype, not a persisted learning session."""
    return render(request, 'learning/demo.html')
