from odoo import models, fields, api
from odoo.exceptions import ValidationError


class NhatProject(models.Model):
    _name = "nhat.project"
    _description = "Quản lý dự án"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "start_date desc, id desc"

    name = fields.Char(
        string="Tên dự án",
        required=True,
        tracking=True
    )

    code = fields.Char(
        string="Mã dự án",
        required=True,
        copy=False,
        readonly=True,
        default="New"
    )

    description = fields.Text(
        string="Mô tả dự án"
    )

    manager_id = fields.Many2one(
        "hr.employee",
        string="Trưởng dự án",
        required=True,
        tracking=True
    )

    member_ids = fields.Many2many(
        "hr.employee",
        "nhat_project_employee_rel",
        "project_id",
        "employee_id",
        string="Thành viên dự án"
    )

    task_ids = fields.One2many(
        "nhat.task",
        "project_id",
        string="Danh sách công việc"
    )

    start_date = fields.Date(
        string="Ngày bắt đầu",
        required=True
    )

    end_date = fields.Date(
        string="Ngày kết thúc"
    )

    state = fields.Selection(
        [
            ("draft", "Nháp"),
            ("running", "Đang thực hiện"),
            ("done", "Hoàn thành"),
            ("cancel", "Hủy")
        ],
        string="Trạng thái dự án",
        default="draft",
        tracking=True
    )

    task_total = fields.Integer(
        string="Tổng số công việc",
        compute="_compute_project_progress",
        store=True
    )

    task_done = fields.Integer(
        string="Công việc hoàn thành",
        compute="_compute_project_progress",
        store=True
    )

    progress = fields.Float(
        string="Tiến độ dự án (%)",
        compute="_compute_project_progress",
        store=True
    )

    @api.model
    def create(self, vals):
        if vals.get("code", "New") == "New":
            vals["code"] = self.env["ir.sequence"].next_by_code("nhat.project.sequence") or "New"

        project = super(NhatProject, self).create(vals)

        if project.manager_id and project.manager_id not in project.member_ids:
            project.member_ids = [(4, project.manager_id.id)]

        return project

    def write(self, vals):
        result = super(NhatProject, self).write(vals)

        for project in self:
            if project.manager_id and project.manager_id not in project.member_ids:
                project.member_ids = [(4, project.manager_id.id)]

        return result

    @api.depends("task_ids.state", "task_ids.progress")
    def _compute_project_progress(self):
        for project in self:
            tasks = project.task_ids
            total = len(tasks)
            done = len(tasks.filtered(lambda task: task.state == "done"))

            project.task_total = total
            project.task_done = done
            project.progress = (done / total * 100) if total else 0

    @api.constrains("start_date", "end_date")
    def _check_project_dates(self):
        for project in self:
            if project.start_date and project.end_date:
                if project.end_date < project.start_date:
                    raise ValidationError("Ngày kết thúc không được nhỏ hơn ngày bắt đầu.")

    @api.constrains("manager_id", "member_ids")
    def _check_manager_in_members(self):
        for project in self:
            if project.manager_id and project.member_ids:
                if project.manager_id not in project.member_ids:
                    raise ValidationError("Trưởng dự án phải nằm trong danh sách thành viên dự án.")

    def action_start_project(self):
        for project in self:
            project.state = "running"

    def action_done_project(self):
        for project in self:
            project.state = "done"

    def action_cancel_project(self):
        for project in self:
            project.state = "cancel"

    def action_reset_to_draft(self):
        for project in self:
            project.state = "draft"

    def action_create_default_tasks(self):
        for project in self:
            default_tasks = [
                "Khởi động dự án",
                "Phân tích yêu cầu",
                "Thiết kế hệ thống",
                "Lập trình chức năng",
                "Kiểm thử và nghiệm thu"
            ]

            for task_name in default_tasks:
                existed_task = self.env["nhat.task"].search([
                    ("project_id", "=", project.id),
                    ("name", "=", task_name)
                ], limit=1)

                if not existed_task:
                    self.env["nhat.task"].create({
                        "name": task_name,
                        "project_id": project.id,
                        "employee_id": project.manager_id.id,
                        "state": "new",
                        "progress": 0
                    })