from django.shortcuts import render, redirect, get_object_or_404
from django.utils.safestring import mark_safe
from django.contrib import messages
from .forms import UserForm, MessageForm
from .models import User, Message

def register(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            user = form.save()
            request.session['user_id'] = user.id
            return redirect('chat')
    else:
        form = UserForm()
    return render(request, 'register.html', {'form': form})

def chat(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('register')

    user = get_object_or_404(User, id=user_id)

    if request.GET.get('undo'):
        msg = get_object_or_404(Message, id=request.GET['undo'])
        if msg.user == user:
            msg.is_deleted = False
            msg.save()
            messages.success(request, "Удаление отменено")
        return redirect('chat')

    message_list = Message.objects.filter(is_deleted=False).order_by('timestamp')

    if request.method == 'POST':
        if 'edit_message_id' in request.POST:
            message_id = request.POST['edit_message_id']
            message = get_object_or_404(Message, id=message_id)
            if message.user == user:
                new_text = request.POST.get('text', '').strip()
                if new_text:
                    message.text = new_text
                    message.save()
                    messages.success(request, f'Вы отредактировали текст: {message.text}')
            return redirect('chat')

        elif 'delete_message_id' in request.POST:
            message_id = request.POST['delete_message_id']
            message = get_object_or_404(Message, id=message_id)
            if message.user == user:
                message.is_deleted = True
                message.save()
                messages.warning(
                    request,
                    mark_safe(f'Сообщение удалено. <a href="?undo={message.id}">Отменить</a>')
                )
            return redirect('chat')

        else:
            form = MessageForm(request.POST)
            if form.is_valid():
                message = form.save(commit=False)
                message.user = user
                message.save()
                return redirect('chat')
    else:
        form = MessageForm()

    return render(request, 'chat.html', {
        'form': form,
        'message_list': message_list,
        'user': user
    })
