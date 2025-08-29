# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date
from dateutil.relativedelta import relativedelta
import io
import xlsxwriter
import json



class HostelStudent(models.Model):
    _name = 'hostel.student'
    _inherit = ['mail.thread']
    _description = 'Hostel management students table'
    _order = 'name '

    name = fields.Char(string='Name', required=True, help='enter your name ')
    number = fields.Char("Reference", default='/', copy=False, readonly=True, tracking=True)
    dob = fields.Date(string='Date OF Birth')
    room_id = fields.Many2one('hostel.room', string='Room')
    email = fields.Char(string='Email')
    image = fields.Image(string='Image')
    receive_email = fields.Boolean(string='Receive Email')
    country_id = fields.Many2one('res.country', string='Country', help='Select Country', ondelete='restrict')
    state_id = fields.Many2one("res.country.state", string='State', help='Enter State', ondelete='restrict',
                               domain="[('country_id', '=', country_id)]")
    city = fields.Char('City', help='Enter City')
    street_1 = fields.Char(string='street 1')
    street_2 = fields.Char(string='street 2')
    zip_code = fields.Char(string='zip code')
    age = fields.Integer(default=1)
    company_id = fields.Many2one('res.company', string="Company",
                                 default=lambda self: self.env.company.id)
    partner_id = fields.Many2one('res.partner')
    invoice_count = fields.Integer(compute='_compute_partner_invoice_count',default=0)
    active = fields.Boolean(default=True)
    monthly_amount = fields.Float(compute='_compute_monthly_invoice_amount')
    invoice_status = fields.Selection([
        ('pending','Pending'),('done','Done')
    ],compute='_compute_invoice_statuss')
    invoices = fields.One2many('account.move','student_ids')

    @api.model
    def latest_room(self):
        rooms = self.env['hostel.room'].search([],order='id desc')
        room_number = rooms.mapped('number')
        image = rooms.mapped('image')
        print(room_number)
        print(image)

        sa =[2,4,5]
        data ={'rooms':rooms,'image':image}

        list_of_records_data = []
        for rec in rooms:
            rec_data = {
                'id': rec.id,
                'name': rec.number,
                'image': rec.image,
            }
            list_of_records_data.append(rec_data)


        return list_of_records_data


    @api.model
    def my_python_method(self,country):
        country_id = int(country)
        state_id = self.env['res.country.state'].search([('country_id', '=', 1)]).mapped('name')
        print(state_id)
        return state_id


    #this compute for using total invoice this student  the field using a smart tab
    @api.depends('partner_id')
    def _compute_partner_invoice_count(self):
        for partner in self:
            partner_invoice_count = self.env["account.move"].search_count([
                ("partner_id", "=", partner.partner_id.id)
            ])
            partner.invoice_count = partner_invoice_count


    #age caluclation based on date of birth
    @api.onchange('dob')
    def _age_calculation(self):
        if self.dob:
            today = date.today()
            self.age = relativedelta(today, self.dob).years
        else:
            self.age = 0


    #alot button room  first alot partial room then empty and if all room is full rise a warring and changing statge based on assinging
    def alot_room(self):
        print('alot is working')

        for record in self:

            rooms = self.env['hostel.room'].search(['|', ('state', '=', 'empty'), ('state', '=', 'partial')], limit=1)
            if rooms:
                if rooms.state == 'partial':
                    record.room_id = rooms
                    if rooms.counts == rooms.number_of_bed:
                        rooms.state = 'fully'
                else:
                    record.room_id = rooms
                    rooms.state = 'partial'
            else:
                raise ValidationError('no room available"')


    #vacate  button  vacate room and room is empty create cleaing record by clicking this button ,change room stage to cleaning
    def vacate_room(self):
        print('vacate button working perfectly')
        room_number = self.room_id.id
        print('room number',room_number)
        self.active = False
        self.room_id = False
        room = self.env['hostel.room'].search([('id','=',room_number)])

        if room.counts == 0:
            self.env['hostel.cleaning.service'].create({
                'room_id':room_number,
            })
            room.state = 'cleaning'
        else:
            print('room is not empty')


    #this smart tab butoon for invoice specific user
    def action_view_student_invoices(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Student Invoices',
            'res_model': 'account.move',
            'view_mode': 'list,form',
            'domain': [('partner_id', '=', self.partner_id.id)],
        }


    #override create  for sequence number
    @api.model_create_multi
    def create(self, vals):
        for val in vals:
            if val.get('number', '/') == '/':
                val['number'] = self.env['ir.sequence'].next_by_code('hostel.student')

        record = super().create(vals)

        partner = self.env['res.partner'].create({
            'name': record.name,
            'email': record.email,
            'street': record.street_1,
            'street2': record.street_2,
            'zip': record.zip_code,
            'city': record.city,
        })
        users = self.env['res.users'].create({
            'partner_id':partner.id,
            'login':record.name,
            'active':True

        })

        record.partner_id = partner.id
        return record

    #unlink delete student that same time delete all leave specific user
    def unlink(self):
        for record in self:


            leave = self.env['hostel.leave'].search([('student_id', '=', record.id)])
            leave.unlink()

            partner = self.env['res.partner'].search([('name', '=', record.name)], limit=1)
            partner.unlink()

            user = self.env['res.users'].search([('login', '=', record.name)], limit=1)
            user.active = False
            user.unlink()



        return super(HostelStudent, self).unlink()


    #student table have  two
    @api.depends('invoices','invoice_status')
    def _compute_invoice_statuss(self):

        for record in self:
            invoices =self.env['account.move'].search([('student_ids.id','=',record.id)])

            if invoices:
                for invo in invoices:
                    if invo.payment_state == 'paid':
                        record.invoice_status = 'done'
                    else:
                        record.invoice_status = 'pending'
            else:
                record.invoice_status = False

    def _compute_monthly_invoice_amount(self):
        self.monthly_amount = self.room_id.room_rent

    # def get_xlsx_report(self, data, response):
        # print(data['student_id'])
        # # hs.invoice_status as status,
        #
        # query = """
        #
        #                                   SELECT
        #                                           hs.id as id,
        #                                           hs.name as name,
        #                                           hr.number as number,
        #                                           hs.monthly_amount as amount,
        #                                           ss.total as total,
        #                                           ss.payment_state as status
        #                                   FROM hostel_student hs
        #                                   JOIN hostel_room hr ON hs.room_id = hr.id
        #                                   LEFT JOIN (
        #                                           SELECT
        #                                               student_ids,payment_state,
        #                                               SUM(amount_total) AS total
        #                                           FROM
        #                                               account_move
        #                                           where payment_state ='not_paid'
        #
        #                                            GROUP BY
        #                                               student_ids,
        #                                               payment_state
        #                                       ) ss ON hs.id = ss.student_ids
        #                                    WHERE hs.id = ANY(%s)
        #                                   """
        # self.env.cr.execute(query, (data['student_id'],))
        # result = self.env.cr.dictfetchall()
        # print('result', result)
        #
        # output = io.BytesIO()
        # workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        # sheet = workbook.add_worksheet()
        # cell_format = workbook.add_format(
        #     {'font_size': '12px', 'align': 'center'})
        # head = workbook.add_format(
        #     {'align': 'center', 'bold': True, 'font_size': '20px'})
        # txt = workbook.add_format({'font_size': '10px', 'align': 'center'})
        # sheet.merge_range('B2:I3', 'EXCEL REPORT', head)
        #
        #
        #
        #
        # sheet.merge_range('A4:B4', 'SL NO:', cell_format)
        # sheet.merge_range('C4:D4', 'Name', cell_format)
        # sheet.merge_range('F4:G4', 'Pending Amount', cell_format)
        # sheet.merge_range('H4:I4', 'Room', cell_format)
        # sheet.merge_range('J4:K4', 'Invoice status', cell_format)
        # # for i  in result:
        # #     sheet.merge_range('A6:B6',i['id'])
        # num =1
        # for i, data in enumerate(result,start=5):  # Start at row 6 for products
        #     sheet.merge_range(f'A{i}:B{i}', num)
        #     sheet.merge_range(f'C{i}:D{i}', data['name'], txt)
        #     sheet.merge_range(f'F{i}:G{i}', data['amount'], txt)
        #     sheet.merge_range(f'H{i}:I{i}', data['number'], txt)
        #     sheet.merge_range(f'J{i}:K{i}', data['status'], txt)
        #     num +=1
        #
        # workbook.close()
        # output.seek(0)
        # response.stream.write(output.read())

