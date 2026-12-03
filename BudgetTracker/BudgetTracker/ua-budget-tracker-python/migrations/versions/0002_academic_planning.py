from alembic import op
from tracker.models import AcademicPlan, AcademicExpense
revision='0002_academic'
down_revision='0001_python'
branch_labels=None
depends_on=None

def upgrade():
    for model in (AcademicPlan, AcademicExpense):
        model.__table__.create(bind=op.get_bind(),checkfirst=True)

def downgrade():
    raise RuntimeError('Restore a verified backup instead of destructive downgrade.')
