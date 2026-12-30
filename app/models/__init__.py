# Models package for GK Construction CRM
# This module exports all database models for the application

from app.models.user import User
from app.models.role import Role, Permission
from app.models.company_setting import CompanySetting
from app.models.site import Site
from app.models.user_site_assignment import UserSiteAssignment
from app.models.attendance import Attendance
from app.models.labour import Labour
from app.models.labour_attendance import LabourAttendance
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

# Export all models for easy import
__all__ = [
    "User",
    "Role",
    "Permission",
    "CompanySetting",
    "Site",
    "UserSiteAssignment",
    "Attendance",
    "Labour",
    "LabourAttendance",
    "LabourSalaryRateHistory",
    "SalaryPayment",
    "Voucher",
    "Payment",
    "Expense",
    "Travel",
    "MaterialRequest",
    "Inventory",
    "StockMovement",
    "DPR",
    "Challan",
    "Task",
    "LeaveApplication",
    "LeaveType",
    "Notification",
    "UploadedFile",
    "AuditLog",
]