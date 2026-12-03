"""Student-only smart allowance forecast, using existing authentication and balances."""
from flask import Blueprint, abort, g, redirect, render_template, request, url_for
from .auth import login_required
from .services import snapshot
from .smartbudget_engine import forecast

smartbudget = Blueprint('smartbudget', __name__)
from .academic import register_academic
register_academic(smartbudget)

@smartbudget.route('/user/smartbudget', methods=['GET', 'POST'])
@login_required
def planner():
    if g.user.role != 'student':
        abort(403)
    if not g.user.onboarded_at:
        return redirect(url_for('web.onboarding'))
    finance = snapshot(g.user.id)
    defaults = {
        'days': '3', 'transport': '40', 'meals': '70',
        'academic': '80', 'purchase': '0',
    }
    submitted = request.form if request.method == 'POST' else {}
    values = {key: submitted.get(key, default) for key, default in defaults.items()}
    error = None
    prediction = None
    try:
        prediction = forecast(
            finance['balance'], values['days'], values['transport'],
            values['meals'], values['academic'], values['purchase']
        )
    except ValueError as exc:
        error = str(exc)
    return render_template('smartbudget.html', title='Smart Allowance Planner',
                           s=finance, prediction=prediction, values=values,
                           error=error)
