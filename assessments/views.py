
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods

from .forms import AssessmentForm
from .models import (
    AssessmentQuestion,
    AssessmentAttempt,
    AttemptAnswer
)


def check_student(user):
    if user.is_staff:
        raise PermissionDenied(
            'This feature is available to students only.'
        )


def get_active_questions():
    return AssessmentQuestion.objects.filter(
        is_active=True
    ).order_by('order', 'id')


@login_required(login_url='/accounts/login/')
@require_http_methods(['GET', 'POST'])
def assessment_start(request):

    check_student(request.user)

    questions = get_active_questions()

    existing_attempt = AssessmentAttempt.objects.filter(
        student=request.user,
        is_completed=False
    ).order_by('-started_at').first()

    if request.method == 'POST':

        if existing_attempt:
            return redirect(
                'assessment_take',
                attempt_id=existing_attempt.id
            )

        if not questions.exists():
            messages.error(
                request,
                'No assessment questions are available yet.'
            )
            return redirect('assessment_start')

        if any(
            question.options.count() < 2
            for question in questions
        ):
            messages.error(
                request,
                'The assessment is not ready. '
                'Please contact the administrator.'
            )
            return redirect('assessment_start')

        attempt = AssessmentAttempt.objects.create(
            student=request.user
        )

        messages.success(
            request,
            'Your assessment has been started.'
        )

        return redirect(
            'assessment_take',
            attempt_id=attempt.id
        )

    return render(
        request,
        'assessment/start.html',
        {
            'question_count': questions.count(),
            'existing_attempt': existing_attempt
        }
    )


@login_required(login_url='/accounts/login/')
@require_http_methods(['GET', 'POST'])
def assessment_take(request, attempt_id):

    check_student(request.user)

    attempt = get_object_or_404(
        AssessmentAttempt,
        id=attempt_id,
        student=request.user
    )

    if attempt.is_completed:
        messages.info(
            request,
            'This assessment has already been completed.'
        )
        return redirect('assessment_start')

    questions = list(get_active_questions())

    if request.method == 'POST':

        form = AssessmentForm(
            request.POST,
            questions=questions,
            attempt=attempt
        )

        if form.is_valid():

            with transaction.atomic():

                locked_attempt = (
                    AssessmentAttempt.objects
                    .select_for_update()
                    .get(
                        id=attempt.id,
                        student=request.user
                    )
                )

                if locked_attempt.is_completed:
                    messages.error(
                        request,
                        'Completed assessments cannot be edited.'
                    )
                    return redirect('assessment_start')

                for question in questions:

                    option = form.cleaned_data.get(
                        f'question_{question.id}'
                    )

                    if option:

                        AttemptAnswer.objects.update_or_create(
                            attempt=locked_attempt,
                            question=question,
                            defaults={
                                'selected_option': option
                            }
                        )

                    else:

                        AttemptAnswer.objects.filter(
                            attempt=locked_attempt,
                            question=question
                        ).delete()

            messages.success(
                request,
                'Your assessment progress has been saved.'
            )

            return redirect(
                'assessment_take',
                attempt_id=attempt.id
            )

    else:

        form = AssessmentForm(
            questions=questions,
            attempt=attempt
        )

    question_ids = [question.id for question in questions]

    answered_count = attempt.answers.filter(
        question_id__in=question_ids
    ).count()

    total_questions = len(questions)

    progress = (
        round(answered_count / total_questions * 100)
        if total_questions else 0
    )

    context = {
        'attempt': attempt,
        'form': form,
        'answered_count': answered_count,
        'total_questions': total_questions,
        'progress': progress
    }

    return render(
        request,
        'assessment/assessment.html',
        context
    )
