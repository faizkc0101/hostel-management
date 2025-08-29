# -*- coding: utf-8 -*-
from odoo import  models,fields,api
from odoo.exceptions import  UserError

class HostelFacilities(models.Model):
    _name = 'hostel.facilities'
    _description = 'hostel facilities'
    _rec_name = 'name'

    name = fields.Char(required=True)
    company_id = fields.Many2one('res.company', store=True, copy=False,
                                 string="Company",
                                 default=lambda self: self.env.company.id)
    currency_id = fields.Many2one('res.currency', string="Currency",
                                  related='company_id.currency_id',
                                  default=lambda self: self.env.user.company_id.currency_id.id)
    charge = fields.Monetary(default=10)

    #this constrains are checking  field .here checking  charge is not 0 or less
    @api.constrains('charge')
    def check_charge(self):
        if self.charge <= 0:
            raise  UserError('please check again charges!')


