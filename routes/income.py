from datetime import date, datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from extensions import db
from models import Income, Expense
from routes.decorators import login_required

income_bp = Blueprint('income', __name__)


def _get_balance_summary():
    """Shared household balance summary."""
    total_income = db.session.query(db.func.sum(Income.amount)).scalar() or 0
    total_expenses = db.session.query(db.func.sum(Expense.amount)).scalar() or 0
    return {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': total_income - total_expenses,
    }


def _get_month_summary(target_date=None):
    if target_date is None:
        target_date = date.today()
    month_start = target_date.replace(day=1)
    from dateutil.relativedelta import relativedelta
    month_end = (month_start + relativedelta(months=1)) - relativedelta(days=1)

    month_income = db.session.query(db.func.sum(Income.amount)).filter(
        Income.date >= month_start, Income.date <= month_end
    ).scalar() or 0

    month_expenses = db.session.query(db.func.sum(Expense.amount)).filter(
        Expense.date >= month_start, Expense.date <= month_end
    ).scalar() or 0

    return {
        'month_income': month_income,
        'month_expenses': month_expenses,
        'month_surplus': month_income - month_expenses,
        'month_name': target_date.strftime('%B %Y'),
    }


@income_bp.route('/income')
@login_required
def index():
    currency = current_app.config.get('CURRENCY_SYMBOL', '€')
    balance = _get_balance_summary()
    month = _get_month_summary()
    entries = Income.query.order_by(Income.date.desc()).all()
    return render_template('income.html',
        balance=balance,
        month=month,
        entries=entries,
        currency=currency,
    )


@income_bp.route('/income/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        income = Income(
            amount=float(request.form['amount']),
            description=request.form['description'].strip(),
            date=datetime.strptime(request.form['date'], '%Y-%m-%d').date(),
            user_id=session['user_id'],
        )
        db.session.add(income)
        db.session.commit()
        flash('Income added!', 'success')
        return redirect(url_for('income.index'))

    return render_template('add_income.html',
        today=date.today().isoformat(),
        currency=current_app.config.get('CURRENCY_SYMBOL', '€'),
    )


@income_bp.route('/income/delete/<int:income_id>', methods=['POST'])
@login_required
def delete(income_id):
    entry = Income.query.get_or_404(income_id)
    db.session.delete(entry)
    db.session.commit()
    flash('Income entry deleted.', 'success')
    return redirect(url_for('income.index'))


@income_bp.route('/api/balance')
@login_required
def api_balance():
    from flask import jsonify
    return jsonify({**_get_balance_summary(), **_get_month_summary()})
