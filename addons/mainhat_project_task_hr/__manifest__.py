{
    "name": "Mai Nhat - Project Task HR",
    "version": "15.0.1.0.0",
    "summary": "Quản lý dự án và công việc tích hợp nhân sự",
    "description": """
        Module quản lý dự án và công việc cho đề tài số 3.
        Hệ thống tích hợp với module Nhân sự của Odoo,
        sử dụng nhân viên HRM làm dữ liệu gốc để phân công dự án và công việc.
    """,
    "category": "Project",
    "author": "Mai Pham Nhat",
    "depends": [
        "base",
        "mail",
        "hr"
    ],
    "data": [
        "security/ir.model.access.csv",
        "data/sequence.xml",
        "views/nhat_project_views.xml",
        "views/nhat_task_views.xml",
        "views/menu.xml"
    ],
    "installable": True,
    "application": True,
    "auto_install": False
}