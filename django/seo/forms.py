from django import forms
from .models import MainPages
from tinymce.widgets import TinyMCE


class MainPageAdminForm(forms.ModelForm):
  class Meta:
    model = MainPages
    widgets = {
      'main_text': TinyMCE(mce_attrs={'width': 1000, 'height': 800}),
    }
    fields = '__all__'
