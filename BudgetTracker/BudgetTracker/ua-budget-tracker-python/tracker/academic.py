from datetime import date, datetime
from zoneinfo import ZoneInfo
from flask import abort, g, redirect, render_template, request, url_for
from sqlalchemy import select
from .auth import login_required
from .models import db, AcademicPlan, AcademicExpense
from .services import snapshot
from .academic_engine import next_allowance, academic_forecast
from .smartbudget_engine import nonnegative_money


def register_academic(bp):
    @bp.route('/user/academic', methods=['GET','POST'])
    @login_required
    def academic():
        if g.user.role != 'student': abort(403)
        if not g.user.onboarded_at: return redirect(url_for('web.onboarding'))
        uid=g.user.id
        today=datetime.now(ZoneInfo('Asia/Manila')).date()
        plan=db.session.get(AcademicPlan,uid)
        error=None
        if request.method=='POST':
            try:
                action=request.form.get('action')
                if action=='save':
                    days={int(v) for v in request.form.getlist('days')}
                    if not days.issubset(set(range(7))): raise ValueError('Invalid class days')
                    anchor=date.fromisoformat(request.form['anchor'])
                    interval=int(request.form['interval'])
                    if not 0 <= (anchor-today).days <= 366: raise ValueError('Choose an allowance date within one year, today or later.')
                    next_allowance(today,anchor,interval)
                    transport=nonnegative_money(request.form['transport']); meals=nonnegative_money(request.form['meals'])
                    if plan is None: plan=AcademicPlan(user_id=uid); db.session.add(plan)
                    plan.weekdays=''.join(map(str,sorted(days))); plan.anchor=anchor; plan.interval=interval; plan.transport=transport; plan.meals=meals
                elif action=='add':
                    title=request.form['title'].strip(); amount=nonnegative_money(request.form['amount']); due=date.fromisoformat(request.form['due'])
                    if not title or len(title)>150 or amount<=0: raise ValueError('Enter a title and positive amount.')
                    db.session.add(AcademicExpense(user_id=uid,title=title,amount=amount,due=due))
                elif action=='remove':
                    item=db.session.scalar(select(AcademicExpense).where(AcademicExpense.id==int(request.form['id']),AcademicExpense.user_id==uid))
                    if item is None: abort(404)
                    db.session.delete(item)
                else: abort(400)
                db.session.commit()
                return redirect(url_for('smartbudget.academic'))
            except (ValueError, KeyError, OverflowError) as exc:
                db.session.rollback(); error=str(exc); plan=db.session.get(AcademicPlan,uid)
        expenses=list(db.session.scalars(select(AcademicExpense).where(AcademicExpense.user_id==uid).order_by(AcademicExpense.due)))
        result=end=None
        if plan:
            end=next_allowance(today,plan.anchor,plan.interval)
            result=academic_forecast(today,end,{int(x) for x in plan.weekdays},snapshot(uid)['balance'],plan.transport,plan.meals,[(x.due,x.amount) for x in expenses])
        return render_template('academic.html',title='Academic Planner',plan=plan,expenses=expenses,result=result,end=end,today=today,error=error)
