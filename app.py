from flask import Flask, render_template, request, redirect, url_for, jsonify
from models import db, Employee

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///employees.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


@app.route('/')
def index():
    mode = request.args.get('mode', 'all')
    query = request.args.get('q', '').strip()
    position_filter = request.args.get('position', '').strip()

    if mode == 'search':
        employees_query = Employee.query
        filters_applied = False

        if query:
            employees_query = employees_query.filter(
                Employee.full_name.ilike(f'%{query}%')
            )
            filters_applied = True

        if position_filter:
            employees_query = employees_query.filter(
                Employee.position.ilike(f'%{position_filter}%')
            )
            filters_applied = True

        employees = employees_query.all()

        if filters_applied and not employees:
            message = f"Сотрудники не найдены по запросу: '{query}' и должности: '{position_filter}'"
        elif filters_applied:
            message = f"Режим поиска: найдено {len(employees)} сотрудников"
        else:
            message = "Введите критерии поиска"
    else:
        employees = Employee.query.all()
        message = f"Режим просмотра: список всех сотрудников (всего: {len(employees)})"

    return render_template(
        'index.html',
        employees=employees,
        message=message,
        mode=mode,
        query=query,
        position_filter=position_filter
    )

@app.route('/employee/<int:employee_id>')
def employee_detail(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    all_employees = Employee.query.all()
    return render_template('employee_detail.html', employee=employee, all_employees=all_employees)

@app.route('/update_manager/<int:employee_id>', methods=['POST'])
def update_manager(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    new_manager_id = request.form.get('manager_id')

    if new_manager_id:
        employee.manager_id = int(new_manager_id)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Начальник успешно обновлён'})
    else:
        return jsonify({'success': False, 'message': 'Не указан ID начальника'})

from data_generator import seed_db, check_total_count, list_employees, print_tree

@app.cli.command("seed-db")
def seed_db_command():
    seed_db(n=100, app=app, db=db, Employee=Employee)

@app.cli.command("check-data")
def check_data_command():
    check_total_count(app=app, Employee=Employee)
    list_employees(limit=15, app=app, Employee=Employee)
    print_tree(app=app, Employee=Employee)

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)