from datetime import date
from dateutil.relativedelta import relativedelta
from flask import Blueprint, render_template, current_app
from extensions import db
from models import Expense
from routes.decorators import login_required

forecast_bp = Blueprint('forecast', __name__)


def _avg_variable_last_n_months(n: int = 3) -> float:
    """Average non-recurring monthly spend over the last n months."""
    today = date.today()
    totals = []
    for i in range(1, n + 1):
        d = today - relativedelta(months=i)
        start = d.replace(day=1)
        end = (start + relativedelta(months=1)) - relativedelta(days=1)
        total = db.session.query(db.func.sum(Expense.amount)).filter(
            Expense.date >= start,
            Expense.date <= end,
            Expense.is_recurring == False,
        ).scalar() or 0
        totals.append(total)
    return sum(totals) / len(totals) if totals else 0.0


@forecast_bp.route('/forecast')
@login_required
def index():
    today = date.today()
    recurring = Expense.query.filter_by(is_recurring=True).all()
    recurring_monthly = sum(e.monthly_equivalent for e in recurring)
    avg_variable = _avg_variable_last_n_months(3)

    forecast_months = []
    for i in range(1, 7):
        future = today + relativedelta(months=i)
        forecast_months.append({
            'month': future.strftime('%B %Y'),
            'fixed': round(recurring_monthly, 2),
            'variable': round(avg_variable, 2),
            'total': round(recurring_monthly + avg_variable, 2),
        })

    return render_template('forecast.html',
        forecast_months=forecast_months,
        recurring=recurring,
        currency=current_app.config.get('CURRENCY_SYMBOL', '€'),
    )
