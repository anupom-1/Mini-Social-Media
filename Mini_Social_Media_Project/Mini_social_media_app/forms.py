from django import forms

class LogInForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(max_length=100)