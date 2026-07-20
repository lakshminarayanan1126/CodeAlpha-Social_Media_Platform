from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import Profile, Post, Comment

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-input',
        'placeholder': 'Username',
        'id': 'login-username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-input',
        'placeholder': 'Password',
        'id': 'login-password'
    }))


class SignUpForm(forms.ModelForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-input',
        'placeholder': 'Email Address',
        'id': 'signup-email'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-input',
        'placeholder': 'Password',
        'id': 'signup-password'
    }))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-input',
        'placeholder': 'Confirm Password',
        'id': 'signup-confirm-password'
    }))

    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Username',
                'id': 'signup-username'
            })
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email address already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={
        'class': 'form-input',
        'placeholder': 'First Name'
    }))
    last_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={
        'class': 'form-input',
        'placeholder': 'Last Name'
    }))

    class Meta:
        model = Profile
        fields = ['bio', 'avatar', 'cover_image']
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-input textarea-input',
                'placeholder': 'Write something about yourself...',
                'rows': 3
            }),
            'avatar': forms.FileInput(attrs={'class': 'file-input', 'accept': 'image/*'}),
            'cover_image': forms.FileInput(attrs={'class': 'file-input', 'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name

    def save(self, commit=True):
        profile = super().save(commit=False)
        if commit:
            profile.save()
            user = profile.user
            user.first_name = self.cleaned_data['first_name']
            user.last_name = self.cleaned_data['last_name']
            user.save()
        return profile


class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True

class PostForm(forms.ModelForm):
    caption = forms.CharField(required=False, widget=forms.Textarea(attrs={
        'class': 'feed-create-textarea',
        'placeholder': "What's on your mind? Use #hashtags to categorize...",
        'rows': 3,
        'id': 'post-caption-input'
    }))
    images = forms.FileField(required=False, widget=MultipleFileInput(attrs={
        'multiple': True,
        'class': 'hidden-file-input',
        'accept': 'image/*',
        'id': 'post-image-input'
    }))

    class Meta:
        model = Post
        fields = ['caption']


class CommentForm(forms.ModelForm):
    text = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'comment-input-field',
        'placeholder': 'Add a comment...',
        'autocomplete': 'off'
    }))

    class Meta:
        model = Comment
        fields = ['text']
