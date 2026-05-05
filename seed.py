from extensions import db


def seed_categories():
    """Insert default categories if they don't exist yet.
    Safe to call on every startup — skips existing rows.
    To add a new default category, just append to this list.
    """
    from models import Category

    defaults = [
        ('Housing',           '🏠', '#ef4444'),
        ('Food & Groceries',  '🛒', '#f97316'),
        ('Transport',         '🚗', '#eab308'),
        ('Utilities',         '💡', '#84cc16'),
        ('Health',            '❤️',  '#ec4899'),
        ('Entertainment',     '🎬', '#8b5cf6'),
        ('Clothing',          '👕', '#06b6d4'),
        ('Subscriptions',     '📱', '#6366f1'),
        ('Education',         '📚', '#14b8a6'),
        ('Other',             '📦', '#94a3b8'),
    ]

    changed = False
    for name, icon, color in defaults:
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name, icon=icon, color=color))
            changed = True

    if changed:
        db.session.commit()
