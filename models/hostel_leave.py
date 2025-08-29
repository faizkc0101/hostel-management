# -*- coding: utf-8 -*-
from odoo import models, fields, api
from dateutil.relativedelta import relativedelta

class HostelLeave(models.Model):
    _name = 'hostel.leave'
    _inherit = ['mail.thread']
    _description = 'hostel leave'
    _rec_name = 'leave_date'

    student_id = fields.Many2one('hostel.student')
    leave_date = fields.Date()
    arrival_date = fields.Date()
    duration = fields.Char()
    status = fields.Selection([
        ('new', 'New'), ('approved', 'Approved')
    ], default='new')
    room = fields.Many2one('hostel.room', compute='_compute_room')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company.id)


    @api.onchange('arrival_date')
    def onchange_arrival_date(self):
        print('duration')
        if self.leave_date and self.arrival_date:
            d=self.duration = relativedelta( self.arrival_date,self.leave_date).days
            print(d)

    #age caluclation based on date of birth
    # @api.onchange('dob')
    # def _age_calculation(self):
    #     if self.dob:
    #         today = date.today()
    #         self.age = relativedelta(today, self.dob).years
    #     else:
    #         self.age = 0

    # this methods  are using auto full room number based on the student
    @api.depends('student_id')
    def _compute_room(self):
        self.room = self.student_id.room_id.id

    # this action button for using to change status and if in that room all student are in leave auto created a cleaning request
    def action_approve_leave(self):
        self.status = 'approved'

        st_list = self.room.student_id.mapped('id')
        print(st_list)
        leave = self.search([('status','=','approved'),('student_id.id','in',(st_list))])
        approved=leave.mapped('id')

        if len(approved) == len(st_list):
            self.env['hostel.cleaning.service'].create({
                'room_id': self.room.id,
            })
            self.student_id.room_id.state = 'cleaning'
        else:
            print('no record')



