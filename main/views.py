import logging

from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.template import TemplateDoesNotExist
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils import timezone
from .forms import ContactForm, RegistrationForm
from .models import Event, Registration

logger = logging.getLogger(__name__)


def index(request):
    events = Event.objects.filter(is_published=True, date__gte=timezone.now()).order_by('date')[:3]
    return render(request, 'main/index.html', {'events': events})


def event_list(request):
    events = Event.objects.filter(is_published=True).order_by('date')
    page_obj = Paginator(events, 6).get_page(request.GET.get('page'))
    return render(request, 'main/events.html', {'events': page_obj.object_list, 'page_obj': page_obj})


def about(request):
    return render(request, 'main/about.html')


def contacts(request):
    form = ContactForm(request.POST if request.method == 'POST' else None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Сообщение отправлено. Спасибо за обратную связь!')
        return redirect('contacts')

    for field in form:
        if field.errors:
            field.field.widget.attrs['aria-invalid'] = 'true'
            field.field.widget.attrs['aria-describedby'] = f'{field.auto_id}_errors'

    return render(request, 'main/contacts.html', {'form': form})


def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id, is_published=True)
    form = RegistrationForm(request.POST if request.method == 'POST' else None)
    active_statuses = ['new', 'confirmed']
    registration_count = Registration.objects.filter(event=event, status__in=active_statuses).count()
    has_spots = event.capacity is None or registration_count < event.capacity

    if request.method == 'POST' and form.is_valid():
        registration = form.save(commit=False)
        registration.event = event
        try:
            with transaction.atomic():
                locked_event = Event.objects.select_for_update().get(pk=event.pk)
                registration_count = Registration.objects.filter(event=event, status__in=active_statuses).count()
                if locked_event.capacity is not None and registration_count >= locked_event.capacity:
                    form.add_error(None, 'Свободных мест на мероприятие больше нет.')
                elif Registration.objects.filter(event=event, email=registration.email).exists():
                    form.add_error('email', 'Вы уже зарегистрированы на это мероприятие.')
                else:
                    registration.save()
        except IntegrityError:
            form.add_error('email', 'Вы уже зарегистрированы на это мероприятие.')
        else:
            if not form.errors:
                try:
                    send_mail(
                        f'Заявка на мероприятие «{event.event_name}»',
                        f"Здравствуйте, {registration.name}! Ваша заявка на мероприятие «{event.event_name}», которое состоится {event.date:%d.%m.%Y в %H:%M}, принята.",
                        None,
                        [registration.email],
                    )
                except Exception:
                    logger.exception('Не удалось отправить письмо о регистрации')
                request.session['pending_registration_id'] = registration.id
                request.session['verification_done'] = False
                messages.success(request, 'Заявка отправлена. Перейдите к подтверждению.')
                return redirect('event_detail', event_id=event.id)

    for field in form:
        if field.errors:
            field.field.widget.attrs['aria-invalid'] = 'true'
            field.field.widget.attrs['aria-describedby'] = f'{field.auto_id}_errors'

    return render(request, 'main/event_detail.html', {
        'event': event,
        'form': form,
        'registration_count': registration_count,
        'has_spots': has_spots,
        'pending_registration': Registration.objects.filter(
            id=request.session.get('pending_registration_id'),
            event=event,
            status='new',
        ).first(),
    })


def verification(request):
    verified = request.session.get('verification_done', False)

    if request.method == 'POST':
        registration_id = request.session.get('pending_registration_id')
        registration = Registration.objects.filter(id=registration_id).first()

        if registration and registration.status == 'new':
            with transaction.atomic():
                registration = Registration.objects.select_for_update().get(pk=registration.pk)
                if registration.status == 'new':
                    registration.status = 'confirmed'
                    registration.save(update_fields=['status'])
            request.session['verification_done'] = True
            request.session.pop('pending_registration_id', None)
            messages.success(request, 'Ваша заявка одобрена.')
            return redirect('verification')

        messages.error(request, 'Нет новой заявки для подтверждения.')

    return render(request, 'main/verification.html', {'verified': verified})


def page_not_found(request, exception):
    try:
        return render(request, '404.html', status=404)
    except TemplateDoesNotExist:
        return render(request, 'main/404.html', status=404)
