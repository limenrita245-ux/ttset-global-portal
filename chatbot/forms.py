from django import forms
from .models import ChatRule


class ChatRuleForm(forms.ModelForm):
    class Meta:
        model = ChatRule
        fields = ['keyword', 'response', 'category', 'is_active']
        widgets = {
            'keyword': forms.TextInput(attrs={'class': 'form-control'}),
            'response': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'category': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class BotSettingsUpdateForm(forms.Form):
    welcome_message = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4})
    )
    fallback_message = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4})
    )
