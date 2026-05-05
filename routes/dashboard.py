from datetime import date
from flask import Blueprint, render_template, current_app, session
from models import Expense, Category
from routes.decorators import login_required

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard')
@login_required
def index():
    today = date.today()
    month_start = today.replace(day=1)
    currency = current_app.config.get('CURRENCY_SYMBOL', '€')

    all_expenses = Expense.query.order_by(Expense.date.desc()).all()
    month_expenses = [e for e in all_expenses if e.date >= month_start]

    total_month = sum(e.amount for e in month_expenses)
    total_all = sum(e.amount for e in all_expenses)

    # Per-category totals for this month
    categories = Category.query.all()
    cat_totals = {}
    for cat in categories:
        total = sum(e.amount for e in month_expenses if e.category_id == cat.id)
        if total > 0:
            cat_totals[cat.name] = {
                'total': total,
                'icon': cat.icon,
                'color': cat.color,
            }

    # Monthly equivalent of all recurring expenses
    recurring = Expense.query.filter_by(is_recurring=True).all()
    recurring_monthly = sum(e.monthly_equivalent for e in recurring)

    return render_template('dashboard.html',
        total_month=total_month,
        total_all=total_all,
        cat_totals=cat_totals,
        recent=all_expenses[:10],
        recurring_monthly=recurring_monthly,
        month_name=today.strftime('%B %Y'),
        currency=currency,
    )
