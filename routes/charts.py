from datetime import date
from dateutil.relativedelta import relativedelta
from flask import Blueprint, render_template, jsonify, current_app
from extensions import db
from models import Expense, Category, User
from routes.decorators import login_required

charts_bp = Blueprint('charts', __name__)


@charts_bp.route('/charts')
@login_required
def index():
    return render_template('charts.html',
        currency=current_app.config.get('CURRENCY_SYMBOL', '€')
    )


# ── JSON API — consumed by Chart.js on the frontend ──────────────────────────

@charts_bp.route('/api/charts/monthly')
@login_required
def api_monthly():
    """Spending totals for the last 6 months."""
    today = date.today()
    result = []
    for i in range(5, -1, -1):
        d = today - relativedelta(months=i)
        start = d.replace(day=1)
        end = (start + relativedelta(months=1)) - relativedelta(days=1)
        total = db.session.query(db.func.sum(Expense.amount)).filter(
            Expense.date >= start, Expense.date <= end
        ).scalar() or 0
        result.append({'month': start.strftime('%b %Y'), 'total': round(total, 2)})
    return jsonify(result)


@charts_bp.route('/api/charts/categories')
@login_required
def api_categories():
    """Per-category totals for the current month."""
    today = date.today()
    month_start = today.replace(day=1)
    data = []
    for cat in Category.query.all():
        total = db.session.query(db.func.sum(Expense.amount)).filter(
            Expense.category_id == cat.id,
            Expense.date >= month_start,
        ).scalar() or 0
        if total > 0:
            data.append({**cat.to_dict(), 'total': round(total, 2)})
    data.sort(key=lambda x: x['total'], reverse=True)
    return jsonify(data)


@charts_bp.route('/api/charts/by_user')
@login_required
def api_by_user():
    """Per-user totals for the current month."""
    today = date.today()
    month_start = today.replace(day=1)
    data = []
    for user in User.query.all():
        total = db.session.query(db.func.sum(Expense.amount)).filter(
            Expense.user_id == user.id,
            Expense.date >= month_start,
        ).scalar() or 0
        data.append({'name': user.username, 'total': round(total, 2)})
    return jsonify(data)
