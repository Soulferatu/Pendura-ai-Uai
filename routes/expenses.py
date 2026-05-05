from datetime import date, datetime
from calendar import monthrange
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from extensions import db
from models import Expense, Category, User
from routes.decorators import login_required

expenses_bp = Blueprint('expenses', __name__)


@expenses_bp.route('/expenses')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    cat_filter = request.args.get('category', '')
    month_filter = request.args.get('month', '')
    per_page = current_app.config.get('ITEMS_PER_PAGE', 20)

    query = Expense.query

    if search:
        query = query.filter(Expense.description.ilike(f'%{search}%'))
    if cat_filter:
        query = query.filter(Expense.category_id == cat_filter)
    if month_filter:
        try:
            y, m = month_filter.split('-')
            start = date(int(y), int(m), 1)
            end = date(int(y), int(m), monthrange(int(y), int(m))[1])
            query = query.filter(Expense.date >= start, Expense.date <= end)
        except (ValueError, AttributeError):
            pass

    expenses_page = query.order_by(Expense.date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template('expenses.html',
        expenses=expenses_page,
        categories=Category.query.order_by(Category.name).all(),
        search=search,
        cat_filter=cat_filter,
        month_filter=month_filter,
        currency=current_app.config.get('CURRENCY_SYMBOL', '€'),
    )


@expenses_bp.route('/expenses/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        is_recurring = 'is_recurring' in request.form
        expense = Expense(
            amount=float(request.form['amount']),
            description=request.form['description'].strip(),
            date=datetime.strptime(request.form['date'], '%Y-%m-%d').date(),
            user_id=session['user_id'],
            category_id=request.form.get('category_id') or None,
            is_recurring=is_recurring,
            recurrence=request.form.get('recurrence') if is_recurring else None,
        )
        db.session.add(expense)
        db.session.commit()
        flash('Expense added!', 'success')
        return redirect(url_for('expenses.index'))

    return render_template('add_expense.html',
        categories=Category.query.order_by(Category.name).all(),
        today=date.today().isoformat(),
        currency=current_app.config.get('CURRENCY_SYMBOL', '€'),
    )


@expenses_bp.route('/expenses/edit/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit(expense_id):
    expense = Expense.query.get_or_404(expense_id)

    if request.method == 'POST':
        is_recurring = 'is_recurring' in request.form
        expense.amount = float(request.form['amount'])
        expense.description = request.form['description'].strip()
        expense.date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        expense.category_id = request.form.get('category_id') or None
        expense.is_recurring = is_recurring
        expense.recurrence = request.form.get('recurrence') if is_recurring else None
        db.session.commit()
        flash('Expense updated!', 'success')
        return redirect(url_for('expenses.index'))

    return render_template('edit_expense.html',
        expense=expense,
        categories=Category.query.order_by(Category.name).all(),
        currency=current_app.config.get('CURRENCY_SYMBOL', '€'),
    )


@expenses_bp.route('/expenses/delete/<int:expense_id>', methods=['POST'])
@login_required
def delete(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted.', 'success')
    return redirect(url_for('expenses.index'))
