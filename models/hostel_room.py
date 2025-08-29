# -*- coding: utf-8 -*-
from odoo.exceptions import UserError
from odoo import models, fields, api
from datetime import date
from odoo import  Command


class HostelRoom(models.Model):

    _name = 'hostel.room'
    _inherit = ['mail.thread']
    _description = 'hostel management rooms '
    _rec_name = 'number'

    number = fields.Char("Reference", default='/',
                         copy=False, readonly=True, tracking=True, store=True)
    company_id = fields.Many2one('res.company', string='Company', required=True, default=lambda self: self.env.company.id)
    currency_id = fields.Many2one('res.currency', string="Currency", related='company_id.currency_id')
    fee = fields.Monetary(string="Room Rent", required=True)
    room_rent = fields.Monetary(compute='_compute_toatal',string='Total Amount')

    room_type = fields.Selection([
        ('small', 'small'), ('big', 'big')
    ], string='Room Type', required=True)

    number_of_bed = fields.Integer(string='Number Of Bed', default=2)
    state = fields.Selection([
        ('empty', 'Empty'), ('partial', 'Partial'),('cleaning','Cleaning'), ('fully', 'Full')
    ], string='State', default='empty',tracking=True)

    student_id = fields.One2many('hostel.student', 'room_id')
    counts = fields.Integer(string='Alot', compute='_compute_count', store=True,tracking=True)
    facilities_ids = fields.Many2many('hostel.facilities',string='Facilities',tracking=True)
    pending_amount = fields.Float(compute='_compute_pending_amount',string='Pending amount',tracking=True)
    image = fields.Image(string='Image')




    #compute pending field to total pending amount means unpaid invoices
    def _compute_pending_amount(self):
        students = self.student_id
        mapped = students.mapped('id')
        invoice  = self.env['account.move'].search([('student_ids','in',mapped),('payment_state','!=','paid')])
        invoice_total_amount_list = invoice.mapped('amount_total')
        total = sum(invoice_total_amount_list)
        self.pending_amount = total



    # calculation of total room rent bases on fee + total facilities total
    @api.depends('facilities_ids', 'fee')
    def _compute_toatal(self):
        for record in self:
            lists = record.facilities_ids.mapped('charge')
            record.room_rent = record.fee + sum(lists)

    #thid got count how many student in room, and change  room stage  empty count is 0 else stage is partial
    @api.depends('student_id')
    def _compute_count(self):
        for record in self:
            record.counts = len(self.student_id)
            if record.counts ==  0:
                record.state = 'empty'
            elif record.counts != record.number_of_bed:
                record.state = 'partial'

    # checking field constrains fee field not 0 or less
    @api.constrains('fee')
    def charge_create(self):
        if self.fee <= 0:
            raise UserError('please check again chargess!')

    #override create method and adding sequence
    @api.model_create_multi
    def create(self, vals):
        for val in vals:
            if val.get('number', '/') == '/':
                val['number'] = self.env['ir.sequence'].next_by_code('hostel.room')
            return super().create(vals)



    # this just function its use multiple time for creating invoice
    def invoice_creation(self,partner_id,student_id):
        invoice = self.env['account.move'].create({
           'move_type':'out_invoice',
            'partner_id': partner_id,
            'student_ids':student_id,
            'invoice_date': date.today(),
            'invoice_line_ids':[Command.create({
                'name':'rent home',
                'price_unit': self.room_rent,
                'quantity': 1,
                'product_id': self.env.ref('hostel_management.hostel_data_product_dat_record').id
            })]
        })
        return invoice

    #this is actual invoie creation based on one invoice per month per person
    def create_invoice(self):
        today = date.today()
        students = self.student_id
        invoice_ids =[]

        for student  in students:
            st_invoices = self.env['account.move'].search([('partner_id.name','=',student.name)],limit=1)

            if st_invoices and today.month != st_invoices.invoice_date.month and today.year != st_invoices.invoice_date.year:
                    invo = self.invoice_creation(student.partner_id.id,student.id)
                    invoice_ids.append(invo.id)
                    template = self.env.ref('hostel_management.invoice_mail_template')
                    template.send_mail(student.id, force_send=True)

            elif not st_invoices:
                invo = self.invoice_creation(student.partner_id.id,student.id)
                invoice_ids.append(invo.id)
                template = self.env.ref('hostel_management.invoice_mail_template')
                template.send_mail(student.id, force_send=True)

        if len(invoice_ids) == 1:
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'account.move',
                'view_mode': 'form',
                'res_id': invoice_ids[0],
            }
        else:
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'account.move',
                'view_mode': 'list',
                'domain': [('id', 'in', invoice_ids)],
            }

    # monthly automatic invoice  every month 1st create a invoice and send mail its working with sheduler
    def monthly_invoice_auto(self):
        today = date.today()
        students = self.env['hostel.student'].search([])
        for student in students:

            st_invoices = self.env['account.move'].search([('partner_id.name', '=', student.name)], limit=1)

            if st_invoices and today.month != st_invoices.invoice_date.month and today.year != st_invoices.invoice_date.year:
                self.invoice_creation(student.partner_id.id)
                mail_pool = self.env['mail.mail']
                values = {
                    'subject': 'Your Custom Subject',
                    'email_to': student.email,
                    'body_html': f'<p> hi {student.name}  <b>email body</b>. your monthly rent {student.monthly_amount}</p>',
                    'email_from': 'faizodoo@gmail.com',
                }
                mail_id = mail_pool.create(values)
                mail_id.send()

            elif not st_invoices:
                self.invoice_creation(student.partner_id.id)
                mail_pool = self.env['mail.mail']
                values = {
                    'subject': 'Your Custom Subject',
                    'email_to': student.email,
                    'body_html': f'<p> hi {student.name}  <b>email body</b>. your monthly rent {student.monthly_amount}</p>',
                    'email_from': 'faizodoo@gmail.com',
                }
                mail_id = mail_pool.create(values)
                mail_id.send()






