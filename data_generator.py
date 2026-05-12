from mimesis import Person
from mimesis.locales import Locale
from datetime import date, timedelta
import random

def generate_employees(n=100, db=None, Employee=None):
    person = Person(Locale.EN)
    positions = ["CEO", "Manager", "Team Lead", "Senior Developer", "Developer"]
    employees = []
    id_mapping = {}


    ceo = Employee(
        full_name=person.full_name(),
        position="CEO",
        hire_date=date.today() - timedelta(days=365 * 10),
        salary=500000,
        manager_id=None
    )
    db.session.add(ceo)
    db.session.flush()
    employees.append(ceo)
    id_mapping[0] = ceo.id

    levels = [1, 2, 5, 15, n - 23]
    manager_indices = [0]

    for level_idx, level_count in enumerate(levels[1:], start=1):
        current_position = positions[level_idx]
        prev_managers = manager_indices[:]
        manager_indices.clear()

        for _ in range(level_count):
            manager_index = random.choice(prev_managers)
            real_manager_id = id_mapping[manager_index]
            hire_date = date.today() - timedelta(days=random.randint(365, 365 * 8))
            salary_dict = {
                "Manager": 250000,
                "Team Lead": 180000,
                "Senior Developer": 120000,
                "Developer": 80000
            }
            salary = salary_dict[current_position]

            emp = Employee(
                full_name=person.full_name(),
                position=current_position,
                hire_date=hire_date,
                salary=salary,
                manager_id=real_manager_id
            )
            db.session.add(emp)
            db.session.flush()
            employees.append(emp)
            current_index = len(employees) - 1
            id_mapping[current_index] = emp.id
            manager_indices.append(current_index)

    return employees

def seed_db(n=100, app=None, db=None, Employee=None):
    with app.app_context():
        Employee.query.delete()
        db.session.commit()

        employees = generate_employees(n, db, Employee)

        db.session.commit()
    print(f"Сгенерировано и загружено {n} сотрудников")

def check_total_count(app=None, Employee=None):
    with app.app_context():
        total = Employee.query.count()
    print(f"Кол-во сотрудников в БД: {total}")
    return total

def list_employees(sort_field="id", position=None, min_salary=None, max_salary=None, limit=20, app=None, Employee=None):
    with app.app_context():
        query = Employee.query

        if position:
            query = query.filter(Employee.position == position)
        if min_salary is not None:
            query = query.filter(Employee.salary >= min_salary)
        if max_salary is not None:
            query = query.filter(Employee.salary <= max_salary)

        employees = query.order_by(getattr(Employee, sort_field)).limit(limit).all()

        print("\nСписок первых {} сотрудников:".format(limit))
        for emp in employees:
            manager_name = emp.manager.full_name if emp.manager else "Нет начальника"
            print(f"ID: {emp.id} | {emp.full_name} - {emp.position} | Зарплата: {emp.salary} | Начальник: {manager_name}")

def print_tree(app=None, Employee=None):
    with app.app_context():
        ceo = Employee.query.filter_by(manager_id=None).first()
        if ceo:
            print("\nИерархия компании:")
            print_employee_hierarchy(ceo, level=1, Employee=Employee)

def print_employee_hierarchy(employee, level, Employee):
    indent = "  " * (level - 1)
    print(f"{indent}ID: {employee.id} | {employee.full_name} - {employee.position} (Level {level})")


    for subordinate in employee.subordinates:
        print_employee_hierarchy(subordinate, level + 1, Employee)