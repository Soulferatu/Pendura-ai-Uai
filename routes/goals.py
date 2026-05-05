from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from extensions import db
from models import Goal, GoalContribution
from routes.decorators import login_required

goals_bp = Blueprint('goals', __name__)

GOAL_ICONS = ['🎯', '🏖️', '🚗', '🏠', '📱', '✈️', '🎓', '💍', '🎸', '🐕', '💻', '🏋️', '📚', '🌍', '💰']


@goals_bp.route('/goals')
@login_required
def index():
    active_goals = Goal.query.filter_by(is_completed=False).order_by(Goal.created_at.desc()).all()
    completed_goals = Goal.query.filter_by(is_completed=True).order_by(Goal.completed_at.desc()).all()
    currency = current_app.config.get('CURRENCY_SYMBOL', '€')
    return render_template('goals.html',
        active_goals=active_goals,
        completed_goals=completed_goals,
        currency=currency,
    )


@goals_bp.route('/goals/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        goal = Goal(
            name=request.form['name'].strip(),
            description=request.form.get('description', '').strip() or None,
            target_amount=float(request.form['target_amount']),
            icon=request.form.get('icon', '🎯'),
        )
        db.session.add(goal)
        db.session.commit()
        flash(f'Goal "{goal.name}" created!', 'success')
        return redirect(url_for('goals.index'))

    return render_template('add_goal.html',
        icons=GOAL_ICONS,
        currency=current_app.config.get('CURRENCY_SYMBOL', '€'),
    )


@goals_bp.route('/goals/edit/<int:goal_id>', methods=['GET', 'POST'])
@login_required
def edit(goal_id):
    goal = Goal.query.get_or_404(goal_id)
    if request.method == 'POST':
        goal.name = request.form['name'].strip()
        goal.description = request.form.get('description', '').strip() or None
        goal.target_amount = float(request.form['target_amount'])
        goal.icon = request.form.get('icon', '🎯')
        db.session.commit()
        flash('Goal updated!', 'success')
        return redirect(url_for('goals.index'))

    return render_template('edit_goal.html',
        goal=goal,
        icons=GOAL_ICONS,
        currency=current_app.config.get('CURRENCY_SYMBOL', '€'),
    )


@goals_bp.route('/goals/contribute/<int:goal_id>', methods=['POST'])
@login_required
def contribute(goal_id):
    goal = Goal.query.get_or_404(goal_id)
    amount = float(request.form['amount'])
    note = request.form.get('note', '').strip() or None

    contribution = GoalContribution(
        goal_id=goal.id,
        amount=amount,
        note=note,
        user_id=session['user_id'],
    )
    db.session.add(contribution)

    goal.current_amount += amount
    if goal.current_amount >= goal.target_amount:
        goal.current_amount = goal.target_amount
        flash(f'🎉 Goal "{goal.name}" reached! Don\'t forget to mark it complete.', 'success')
    else:
        flash(f'€{amount:.2f} added to "{goal.name}". {goal.progress_pct}% complete!', 'success')

    db.session.commit()
    return redirect(url_for('goals.index'))


@goals_bp.route('/goals/complete/<int:goal_id>', methods=['POST'])
@login_required
def complete(goal_id):
    goal = Goal.query.get_or_404(goal_id)
    goal.mark_completed()
    db.session.commit()
    flash(f'🎉 "{goal.name}" marked as completed! Parabéns!', 'success')
    return redirect(url_for('goals.index'))


@goals_bp.route('/goals/delete/<int:goal_id>', methods=['POST'])
@login_required
def delete(goal_id):
    goal = Goal.query.get_or_404(goal_id)
    db.session.delete(goal)
    db.session.commit()
    flash('Goal deleted.', 'success')
    return redirect(url_for('goals.index'))
