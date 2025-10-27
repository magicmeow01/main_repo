from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, render

from .models import Cat


@staff_member_required
def subscriptions_overview(request, cat_id: int):
    cat = get_object_or_404(Cat, pk=cat_id)
    subs = cat.subscriptions.select_related('user').order_by('-created_at')
    return render(request, 'admin/subscriptions_overview.html', {'cat': cat, 'subscriptions': subs})

