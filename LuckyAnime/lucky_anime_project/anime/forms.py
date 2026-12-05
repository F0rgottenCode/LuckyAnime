from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import Comment, Watchlist


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        label='Электронная почта',
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com', 'class': 'form-input'}),
    )

    class Meta:
        model = User
        fields = ('username', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Логин'
        self.fields['username'].widget.attrs.update({'placeholder': 'Придумайте логин', 'class': 'form-input'})
        self.fields['password1'].label = 'Пароль'
        self.fields['password1'].widget.attrs.update({'placeholder': 'Минимум 8 символов', 'class': 'form-input'})
        self.fields['password2'].label = 'Повторите пароль'
        self.fields['password2'].widget.attrs.update({'placeholder': 'Повторите пароль', 'class': 'form-input'})


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Логин'
        self.fields['username'].widget.attrs.update({'placeholder': 'Ваш логин', 'class': 'form-input'})
        self.fields['password'].label = 'Пароль'
        self.fields['password'].widget.attrs.update({'placeholder': 'Ваш пароль', 'class': 'form-input'})


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(
                attrs={
                    'rows': 3,
                    'placeholder': 'Поделитесь впечатлением о серии или тайтле...',
                    'class': 'form-textarea',
                }
            )
        }


class WatchlistForm(forms.ModelForm):
    class Meta:
        model = Watchlist
        fields = ('status',)
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'})
        }
