from extensions import db


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    icon = db.Column(db.String(10), default='💰')
    color = db.Column(db.String(20), default='#6366f1')

    # Relationships
    expenses = db.relationship('Expense', back_populates='category', lazy='dynamic')

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'icon': self.icon,
            'color': self.color,
        }

    def __repr__(self):
        return f'<Category {self.name}>'
