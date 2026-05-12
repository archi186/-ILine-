from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()

class Employee(db.Model):
    __tablename__ = 'employees'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(255), nullable=False)
    position = db.Column(db.String(100), nullable=False)
    hire_date = db.Column(db.Date, nullable=False, default=date.today)
    salary = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        db.CheckConstraint('salary >= 0', name='check_salary_positive'),
    )

    manager_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=True)

    manager = db.relationship('Employee', remote_side=[id], backref='subordinates')

    def __repr__(self):
        return f'<Employee {self.full_name}>'