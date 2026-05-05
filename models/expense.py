from datetime import date, datetime
from extensions import db


class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    is_recurring = db.Column(db.Boolean, default=False, nullable=False)
    recurrence = db.Column(db.String(20), nullable=True)  # 'monthly' | 'weekly' | 'yearly'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)

    # Relationships
    user = db.relationship('User', back_populates='expenses')
    category = db.relationship('Category', back_populates='expenses')

    # ── Helpers ───────────────────────────────────────────────────────────────

    @property
    def monthly_equivalent(self) -> float:
        """Normalize any recurring expense to its monthly cost."""
        if not self.is_recurring:
            return 0.0
        if self.recurrence == 'monthly':
            return self.amount
        if self.recurrence == 'weekly':
            return self.amount * 4.33
        if self.recurrence == 'yearly':
            return self.amount / 12
        return 0.0

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'amount': self.amount,
            'description': self.description,
            'date': self.date.isoformat(),
            'is_recurring': self.is_recurring,
            'recurrence': self.recurrence,
            'user': self.user.username,
            'category': self.category.name if self.category else None,
        }

    def __repr__(self):
        return f'<Expense {self.description} €{self.amount}>'
