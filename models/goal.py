from datetime import datetime
from extensions import db


class Goal(db.Model):
    __tablename__ = 'goals'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, default=0.0, nullable=False)
    icon = db.Column(db.String(10), default='🎯')
    is_completed = db.Column(db.Boolean, default=False, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Contributions to this goal
    contributions = db.relationship('GoalContribution', back_populates='goal',
                                    cascade='all, delete-orphan', lazy='dynamic')

    @property
    def progress_pct(self) -> float:
        if self.target_amount <= 0:
            return 0.0
        return min(round(self.current_amount / self.target_amount * 100, 1), 100.0)

    @property
    def remaining(self) -> float:
        return max(self.target_amount - self.current_amount, 0.0)

    def mark_completed(self):
        self.is_completed = True
        self.completed_at = datetime.utcnow()

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'target_amount': self.target_amount,
            'current_amount': self.current_amount,
            'progress_pct': self.progress_pct,
            'is_completed': self.is_completed,
        }

    def __repr__(self):
        return f'<Goal {self.name} {self.progress_pct}%>'


class GoalContribution(db.Model):
    __tablename__ = 'goal_contributions'

    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey('goals.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    note = db.Column(db.String(200), nullable=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    goal = db.relationship('Goal', back_populates='contributions')
    user = db.relationship('User', backref='contributions')

    def __repr__(self):
        return f'<GoalContribution €{self.amount} → {self.goal.name}>'
