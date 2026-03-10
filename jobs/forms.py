from django import forms
from .models import Job, Application, Category


class JobPostForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'category', 'location', 'job_type', 'experience_level',
                  'salary_min', 'salary_max', 'salary_currency', 'description', 'requirements',
                  'benefits', 'skills_required', 'application_deadline', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 6}),
            'requirements': forms.Textarea(attrs={'rows': 4}),
            'benefits': forms.Textarea(attrs={'rows': 3}),
            'application_deadline': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        salary_min = cleaned_data.get('salary_min')
        salary_max = cleaned_data.get('salary_max')
        if salary_min is not None and salary_max is not None:
            if salary_max <= salary_min:
                raise forms.ValidationError(
                    'Maximum salary must be greater than minimum salary.'
                )
        return cleaned_data


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['resume', 'cover_letter']
        widgets = {
            'cover_letter': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Tell the employer why you are the best fit for this role...'}),
        }


class JobSearchForm(forms.Form):
    keyword = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Job title, skills, or company...'}))
    location = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'City, state, or remote'}))
    category = forms.ModelChoiceField(queryset=Category.objects.all(), required=False, empty_label='All Categories')
    job_type = forms.ChoiceField(choices=[('', 'All Types')] + list(Job.JOB_TYPE_CHOICES), required=False)
    experience_level = forms.ChoiceField(choices=[('', 'All Levels')] + list(Job.EXPERIENCE_CHOICES), required=False)


class ApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['status']
