from django import forms


class ManualAuthForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    type = forms.ChoiceField(choices=[('IN', 'Entrada'), ('OUT', 'Saída')])
