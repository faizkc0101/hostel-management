from odoo import models,fields

class HostelCleaningService(models.Model):
    _name = 'hostel.cleaning.service'
    _inherit = ['mail.thread']
    _description = 'hostel cleaning service model'
    _rec_name = 'room_id'

    room_id = fields.Many2one('hostel.room',required=True)
    start_time = fields.Datetime(tracking=True)
    state = fields.Selection([
        ('new','New'),('assigned','Assigned'),('done','Done')
    ],default='new',tracking=True)
    company_id = fields.Many2one('res.company',default= lambda self: self.env.company.id)
    staff = fields.Many2one('res.users',tracking=True)

    #this button using for assign a user to this cleaning staff and change state
    def action_assign_room_cleaning(self):
        self.staff = self.env.user.id
        self.state = 'assigned'

    #action button to change state to done
    def action_cleaning_complete(self):
        self.state = 'done'
        if self.room_id.counts == 0:
          self.room_id.state = 'empty'
        else:
            self.room_id.state = 'partial'




