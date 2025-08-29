# -*- coding: utf-8 -*-

from odoo import models, fields,api

class HostelInvoice(models.Model):
    _inherit = 'account.move'

    student_ids = fields.Many2one('hostel.student')

    # inherite invoice post action when our invoice is posted  the mail template will work
    def action_post(self):
        data = super().action_post()
        template = self.env.ref('hostel_management.invoice_mail_template')
        template.send_mail(self.id, force_send=True)
        return data




