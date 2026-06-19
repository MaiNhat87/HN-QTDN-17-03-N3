from odoo import models, fields, api
from odoo.exceptions import ValidationError


class NhatTask(models.Model):
    _name = "nhat.task"
    _description = "Quản lý công việc"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "deadline asc, id desc"

    name = fields.Char(
        string="Tên công việc",
        required=True,
        tracking=True
    )

    project_id = fields.Many2one(
        "nhat.project",
        string="Dự án",
        required=True,
        ondelete="cascade",
        tracking=True
    )

    employee_id = fields.Many2one(
        "hr.employee",
        string="Nhân viên thực hiện",
        required=True,
        tracking=True
    )

    deadline = fields.Date(
        string="Hạn hoàn thành"
    )

    state = fields.Selection(
        [
            ("new", "Mới tạo"),
            ("doing", "Đang thực hiện"),
            ("review", "Chờ kiểm tra"),
            ("done", "Hoàn thành"),
            ("cancel", "Hủy")
        ],
        string="Trạng thái công việc",
        default="new",
        tracking=True
    )

    progress = fields.Float(
        string="Tiến độ công việc (%)",
        default=0,
        tracking=True
    )

    priority = fields.Selection(
        [
            ("low", "Thấp"),
            ("medium", "Trung bình"),
            ("high", "Cao")
        ],
        string="Mức độ ưu tiên",
        default="medium"
    )

    work_log = fields.Text(
        string="Nhật ký công việc"
    )

    description = fields.Text(
        string="Mô tả công việc"
    )

    @api.constrains("progress")
    def _check_progress(self):
        for task in self:
            if task.progress < 0 or task.progress > 100:
                raise ValidationError("Tiến độ công việc phải nằm trong khoảng 0 đến 100%.")

    @api.constrains("employee_id", "project_id")
    def _check_employee_in_project(self):
        for task in self:
            if task.project_id and task.employee_id:
                if task.project_id.member_ids and task.employee_id not in task.project_id.member_ids:
                    raise ValidationError("Nhân viên thực hiện phải thuộc danh sách thành viên của dự án.")

    @api.onchange("state")
    def _onchange_state(self):
        for task in self:
            if task.state == "done":
                task.progress = 100

    @api.onchange("progress")
    def _onchange_progress(self):
        for task in self:
            if task.progress == 100:
                task.state = "done"

    @api.model
    def create(self, vals):
        if vals.get("state") == "done":
            vals["progress"] = 100

        if vals.get("progress") == 100:
            vals["state"] = "done"

        return super(NhatTask, self).create(vals)

    def write(self, vals):
        if vals.get("state") == "done":
            vals["progress"] = 100

        if vals.get("progress") == 100:
            vals["state"] = "done"

        return super(NhatTask, self).write(vals)

    def action_start_task(self):
        for task in self:
            task.state = "doing"

    def action_review_task(self):
        for task in self:
            task.state = "review"

    def action_done_task(self):
        for task in self:
            task.state = "done"
            task.progress = 100

    def action_cancel_task(self):
        for task in self:
            task.state = "cancel"

    def action_reset_task(self):
        for task in self:
            task.state = "new"
            task.progress = 0