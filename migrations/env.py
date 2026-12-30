import os
import sqlalchemy
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
from app.models.user import User
from app.models.role import Role, Permission
from app.models.company_setting import CompanySetting
from app.models.site import Site
from app.models.user_site_assignment import UserSiteAssignment
from app.models.attendance import Attendance
from app.models.labour import Labour
from app.models.salary_rate_history import LabourSalaryRateHistory
from app.models.salary_payment import SalaryPayment
from app.models.voucher import Voucher
from app.models.payment import Payment
from app.models.expense import Expense
from app.models.travel import Travel
from app.models.material_request import MaterialRequest
from app.models.inventory import Inventory
from app.models.stock_movement import StockMovement
from app.models.dpr import DPR
from app.models.challan import Challan
from app.models.task import Task
from app.models.leave_application import LeaveApplication
from app.models.leave_type import LeaveType
from app.models.notification import Notification
from app.models.uploaded_file import UploadedFile
from app.models.audit_log import AuditLog

target_metadata = sqlalchemy.MetaData()
target_metadata.add_tables(
    [
        User.__table__,
        Role.__table__,
        Permission.__table__,
        CompanySetting.__table__,
        Site.__table__,
        UserSiteAssignment.__table__,
        Attendance.__table__,
        Labour.__table__,
        LabourSalaryRateHistory.__table__,
        SalaryPayment.__table__,
        Voucher.__table__,
        Payment.__table__,
        Expense.__table__,
        Travel.__table__,
        MaterialRequest.__table__,
        Inventory.__table__,
        StockMovement.__table__,
        DPR.__table__,
        Challan.__table__,
        Task.__table__,
        LeaveApplication.__table__,
        LeaveType.__table__,
        Notification.__table__,
        UploadedFile.__table__,
        AuditLog.__table__,
    ]
)

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()