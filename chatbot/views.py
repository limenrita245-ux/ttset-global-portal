import json
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .chatbot_engine import find_response, get_fallback_message, get_welcome_message
from .forms import BotSettingsUpdateForm, ChatRuleForm
from .models import BotSetting, ChatLog, ChatRule


def home(request):
    context = {
        'welcome_message': get_welcome_message(),
        'fallback_message': get_fallback_message(),
        'suggestions': [
            'Tell me about your services',
            'What training do you offer?',
            'Where are you located?',
            'How can I contact you?',
        ],
    }
    return render(request, 'chatbot/index.html', context)


from django.views.decorators.csrf import csrf_exempt
@require_POST
@csrf_exempt
def chat_api(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON payload.'}, status=400)

    user_message = payload.get('message', '')
    bot_response, matched_keyword = find_response(user_message)
    ChatLog.objects.create(
        user_message=user_message,
        bot_response=bot_response,
        matched_keyword=matched_keyword,
    )
    return JsonResponse({'reply': bot_response, 'matched_keyword': matched_keyword})


@login_required
def dashboard(request):
    context = {
        'rule_count': ChatRule.objects.count(),
        'active_rule_count': ChatRule.objects.filter(is_active=True).count(),
        'log_count': ChatLog.objects.count(),
        'recent_logs': ChatLog.objects.all()[:5],
    }
    return render(request, 'chatbot/admin_dashboard.html', context)


@login_required
def rule_list(request):
    return render(request, 'chatbot/rule_list.html', {'rules': ChatRule.objects.all()})


@login_required
def rule_create(request):
    if request.method == 'POST':
        form = ChatRuleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Chat rule created successfully.')
            return redirect('rule_list')
    else:
        form = ChatRuleForm()
    return render(request, 'chatbot/rule_form.html', {'form': form, 'title': 'Add Rule'})


@login_required
def rule_edit(request, pk):
    rule = get_object_or_404(ChatRule, pk=pk)
    if request.method == 'POST':
        form = ChatRuleForm(request.POST, instance=rule)
        if form.is_valid():
            form.save()
            messages.success(request, 'Chat rule updated successfully.')
            return redirect('rule_list')
    else:
        form = ChatRuleForm(instance=rule)
    return render(request, 'chatbot/rule_form.html', {'form': form, 'title': 'Edit Rule'})


@login_required
def rule_delete(request, pk):
    rule = get_object_or_404(ChatRule, pk=pk)
    if request.method == 'POST':
        rule.delete()
        messages.success(request, 'Chat rule deleted successfully.')
        return redirect('rule_list')
    return render(request, 'chatbot/rule_delete_confirm.html', {'rule': rule})


@login_required
def chat_logs(request):
    return render(request, 'chatbot/chat_logs.html', {'logs': ChatLog.objects.all()[:100]})


@login_required
def bot_settings(request):
    initial = {
        'welcome_message': BotSetting.get_value(
            'welcome_message',
            default='Hello, welcome to TTSET GLOBAL LTD. How can I help you today?'
        ),
        'fallback_message': BotSetting.get_value(
            'fallback_message',
            default='Sorry, I do not understand that yet. Please contact TTSET GLOBAL LTD for more help.'
        ),
    }

    if request.method == 'POST':
        form = BotSettingsUpdateForm(request.POST)
        if form.is_valid():
            BotSetting.objects.update_or_create(
                name='welcome_message',
                defaults={'value': form.cleaned_data['welcome_message']},
            )
            BotSetting.objects.update_or_create(
                name='fallback_message',
                defaults={'value': form.cleaned_data['fallback_message']},
            )
            messages.success(request, 'Bot settings updated successfully.')
            return redirect('bot_settings')
    else:
        form = BotSettingsUpdateForm(initial=initial)

    return render(request, 'chatbot/bot_settings.html', {'form': form})
