"""
migrations/versions/001_initial_schema.py
=========================================
Initial database migration — creates all five production tables:
  users, loan_applications, credit_scores, model_metrics, audit_logs
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── ENUM types ────────────────────────────────────────────────────
    op.execute("CREATE TYPE user_role AS ENUM ('applicant', 'admin')")
    op.execute("CREATE TYPE app_status AS ENUM ('pending', 'processing', 'approved', 'rejected', 'review')")

    # ── users ─────────────────────────────────────────────────────────
    op.create_table(
        'users',
        sa.Column('id',              postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('email',           sa.String(255), nullable=False, unique=True),
        sa.Column('full_name',       sa.String(255), nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('role',            sa.Enum('applicant', 'admin', name='user_role'), nullable=False, server_default='applicant'),
        sa.Column('is_active',       sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at',      sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at',      sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('ix_users_email', 'users', ['email'], unique=True)

    # ── loan_applications ─────────────────────────────────────────────
    op.create_table(
        'loan_applications',
        sa.Column('id',                   postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id',              postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('status',               sa.Enum('pending','processing','approved','rejected','review', name='app_status'), nullable=False, server_default='pending'),
        sa.Column('age',                  sa.Integer(), nullable=False),
        sa.Column('annual_income',        sa.Float(),   nullable=False),
        sa.Column('employment_years',     sa.Float(),   nullable=False),
        sa.Column('num_credit_lines',     sa.Integer(), nullable=False),
        sa.Column('credit_utilization',   sa.Float(),   nullable=False),
        sa.Column('num_late_payments',    sa.Integer(), nullable=False),
        sa.Column('num_derogatory_marks', sa.Integer(), nullable=False),
        sa.Column('total_debt',           sa.Float(),   nullable=False),
        sa.Column('monthly_expenses',     sa.Float(),   nullable=False),
        sa.Column('savings_balance',      sa.Float(),   nullable=False),
        sa.Column('num_credit_inquiries', sa.Integer(), nullable=False),
        sa.Column('loan_to_income_ratio', sa.Float(),   nullable=False),
        sa.Column('debt_to_income_ratio', sa.Float(),   nullable=False),
        sa.Column('payment_history_score',sa.Float(),   nullable=False),
        sa.Column('credit_age_months',    sa.Integer(), nullable=False),
        sa.Column('num_accounts',         sa.Integer(), nullable=False),
        sa.Column('loan_amount',          sa.Float(),   nullable=False),
        sa.Column('loan_purpose',         sa.String(100), nullable=False),
        sa.Column('created_at',  sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at',  sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('ix_loan_apps_user_id', 'loan_applications', ['user_id'])

    # ── credit_scores ─────────────────────────────────────────────────
    op.create_table(
        'credit_scores',
        sa.Column('id',                       postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('application_id',           postgresql.UUID(as_uuid=True), sa.ForeignKey('loan_applications.id', ondelete='CASCADE'), unique=True, nullable=False),
        sa.Column('score',                    sa.Integer(), nullable=False),
        sa.Column('credit_band',              sa.String(50), nullable=False),
        sa.Column('risk_label',               sa.String(20), nullable=False),
        sa.Column('default_probability',      sa.Float(), nullable=False),
        sa.Column('creditworthy_probability', sa.Float(), nullable=False),
        sa.Column('model_used',               sa.String(50), nullable=False),
        sa.Column('model_version',            sa.String(20), nullable=False, server_default='1.0.0'),
        sa.Column('shap_values',              postgresql.JSONB(), nullable=True),
        sa.Column('top_factors',              postgresql.JSONB(), nullable=True),
        sa.Column('recommendation',           sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # ── model_metrics ─────────────────────────────────────────────────
    op.create_table(
        'model_metrics',
        sa.Column('id',             postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('model_name',     sa.String(50), nullable=False),
        sa.Column('model_version',  sa.String(20), nullable=False),
        sa.Column('train_date',     sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('accuracy',       sa.Float(), nullable=False),
        sa.Column('precision',      sa.Float(), nullable=False),
        sa.Column('recall',         sa.Float(), nullable=False),
        sa.Column('f1_score',       sa.Float(), nullable=False),
        sa.Column('roc_auc',        sa.Float(), nullable=False),
        sa.Column('cv_auc_mean',    sa.Float(), nullable=True),
        sa.Column('cv_auc_std',     sa.Float(), nullable=True),
        sa.Column('confusion_matrix',   postgresql.JSONB(), nullable=True),
        sa.Column('feature_importance', postgresql.JSONB(), nullable=True),
        sa.Column('dataset_stats',      postgresql.JSONB(), nullable=True),
    )

    # ── audit_logs ────────────────────────────────────────────────────
    op.create_table(
        'audit_logs',
        sa.Column('id',          postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id',     postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('event_type',  sa.String(100), nullable=False),
        sa.Column('entity_type', sa.String(50),  nullable=True),
        sa.Column('entity_id',   sa.String(255), nullable=True),
        sa.Column('description', sa.Text(),      nullable=True),
        sa.Column('ip_address',  sa.String(45),  nullable=True),
        sa.Column('extra',       postgresql.JSONB(), nullable=True),
        sa.Column('created_at',  sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_audit_logs_user_id',    'audit_logs', ['user_id'])
    op.create_index('ix_audit_logs_event_type', 'audit_logs', ['event_type'])
    op.create_index('ix_audit_logs_created_at', 'audit_logs', ['created_at'])


def downgrade() -> None:
    op.drop_table('audit_logs')
    op.drop_table('model_metrics')
    op.drop_table('credit_scores')
    op.drop_table('loan_applications')
    op.drop_table('users')
    op.execute("DROP TYPE IF EXISTS app_status")
    op.execute("DROP TYPE IF EXISTS user_role")
