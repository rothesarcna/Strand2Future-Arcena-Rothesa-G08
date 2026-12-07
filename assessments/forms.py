
import random

from django import forms

from .models import QuestionOption


class AssessmentForm(forms.Form):

    def __init__(
        self,
        *args,
        questions,
        attempt=None,
        require_all=False,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        existing_answers = {}

        if attempt:
            existing_answers = dict(
                attempt.answers.values_list(
                    'question_id',
                    'selected_option_id'
                )
            )

        for question in questions:

            self.fields[f'question_{question.id}'] = (
                forms.ModelChoiceField(
                    queryset=QuestionOption.objects.filter(
                        question=question
                    ).order_by('id'),
                    label=question.question_text,
                    required=require_all,
                    empty_label=None,
                    widget=forms.RadioSelect,
                    initial=existing_answers.get(question.id),
                    help_text=question.category
                )
            )

            field = self.fields[f'question_{question.id}']
            choices = list(field.choices)
            random.Random(f"strand2future:{getattr(attempt, 'pk', None)}:{question.pk}").shuffle(choices)
            field.choices = choices
