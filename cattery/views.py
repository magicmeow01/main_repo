from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from allauth.account.models import EmailAddress

from .forms import ProfielForm
from .models import Cat, CatSubscription, UserProfile, HomePage, DesignSettings


def home(request):
    listed_qs = Cat.objects.filter(status=Cat.Status.LISTED).order_by('-created_at')
    display_qs = Cat.objects.filter(status__in=[Cat.Status.LISTED, Cat.Status.ASSIGNED]).order_by('-created_at')
    cats = list(display_qs)
    homepage = HomePage.get_solo()
    design = DesignSettings.get_solo()
    primary = cats[:4]
    extra = cats[4:10]
    limit = getattr(homepage, 'carousel_limit', 4) or 4
    try:
        limit = int(limit)
    except Exception:
        limit = 4
    use_carousel = len(cats) > limit
    # Show all cats in carousel mode; otherwise limit to threshold for the grid
    carousel_cats = cats if use_carousel else cats[:max(1, limit)]
    extra_threshold = homepage.extra_threshold or 6
    show_extra = len(cats) >= extra_threshold and len(extra) > 0
    selection_list = list(listed_qs[:8])
    container_class = 'w-full max-w-none mx-0' if getattr(homepage, 'full_width', False) else 'container mx-auto'
    allowed = ['hero', 'features', 'cats', 'overig', 'about']
    raw_order = (design.section_order or 'hero,features,cats,overig,about').split(',')
    order = [k.strip() for k in raw_order if k.strip() in allowed]
    # apply visibility flags
    visibility = {
        'hero': design.show_hero,
        'features': design.show_features,
        'cats': design.show_cats,
        'overig': design.show_overig,
        'about': design.show_about,
    }
    section_order = [k for k in order if visibility.get(k, True)]
    return render(
        request,
        'cattery/home.html',
        {
            'cats': primary,
            'cats_extra': extra,
            'show_extra': show_extra,
            'selection_list': selection_list,
            'homepage': homepage,
            'container_class': container_class,
            'design': design,
            'section_order': section_order,
            'carousel_cats': carousel_cats,
            'use_carousel': use_carousel,
        },
    )


def cat_detail(request, pk: int):
    cat = get_object_or_404(Cat.objects.prefetch_related('photos'), pk=pk)
    # Determine subscription state and position for current user
    user_subscribed = False
    position = None
    total_subs = 0
    if request.user.is_authenticated:
        subs = list(CatSubscription.objects.filter(cat=cat).select_related('user').order_by('created_at'))
        total_subs = len(subs)
        for idx, s in enumerate(subs, start=1):
            if s.user_id == request.user.id:
                user_subscribed = True
                position = idx
                break
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect(f"{reverse('account_login')}?next={cat.get_absolute_url()}")
        is_verified = EmailAddress.objects.filter(user=request.user, verified=True).exists()
        if not is_verified:
            messages.error(request, 'Verifieer eerst je e-mailadres om je in te schrijven.')
            return redirect(cat.get_absolute_url())
        action = request.POST.get('action', 'subscribe')
        if action == 'unsubscribe':
            deleted, _ = CatSubscription.objects.filter(user=request.user, cat=cat).delete()
            if deleted:
                messages.success(request, 'Je inschrijving is verwijderd.')
            else:
                messages.info(request, 'Je was niet ingeschreven voor deze kat.')
        else:
            try:
                CatSubscription.objects.get_or_create(user=request.user, cat=cat)
                messages.success(request, 'Je bent ingeschreven voor deze kat.')
            except Exception:
                messages.info(request, 'Je was al ingeschreven voor deze kat.')
        return redirect(cat.get_absolute_url())
    return render(request, 'cattery/cat_detail.html', {
        'cat': cat,
        'user_subscribed': user_subscribed,
        'subscription_position': position,
        'subscription_total': total_subs,
    })


@login_required
def cat_unsubscribe(request, pk: int):
    cat = get_object_or_404(Cat, pk=pk)
    if request.method == 'POST':
        CatSubscription.objects.filter(user=request.user, cat=cat).delete()
        messages.success(request, f'Je bent uitgeschreven voor {cat.naam}.')
        return redirect('my_subscriptions')
    return redirect(cat.get_absolute_url())


@login_required
def subscriptions_view(request):
    subs = CatSubscription.objects.filter(user=request.user).select_related('cat').order_by('-created_at')
    # compute positions for each sub
    positions = {}
    for s in subs:
        same = CatSubscription.objects.filter(cat=s.cat).order_by('created_at').values_list('user_id', flat=True)
        try:
            positions[s.cat_id] = list(same).index(request.user.id) + 1
        except ValueError:
            positions[s.cat_id] = None
    return render(request, 'cattery/subscriptions.html', {
        'subscriptions': subs,
        'positions': positions,
    })


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    subs = CatSubscription.objects.filter(user=request.user).select_related('cat').order_by('-created_at')
    positions = {}
    for s in subs:
        same = CatSubscription.objects.filter(cat=s.cat).order_by('created_at').values_list('user_id', flat=True)
        try:
            positions[s.cat_id] = list(same).index(request.user.id) + 1
        except ValueError:
            positions[s.cat_id] = None
    if request.method == 'POST':
        form = ProfielForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profiel opgeslagen.')
            return redirect('profile')
    else:
        form = ProfielForm(instance=profile)
    return render(request, 'cattery/profile.html', {
        'form': form,
        'profile': profile,
        'subscriptions': subs,
        'positions': positions,
    })
