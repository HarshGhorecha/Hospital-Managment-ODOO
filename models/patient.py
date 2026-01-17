# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from datetime import date
from odoo.exceptions import ValidationError
from dateutil import relativedelta

class HospitalPatient(models.Model):
    _name = 'hospital.patient'
    _description = 'Hospital Patient'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Name', tracking=True)#tracking USE FOR TRACK THE CHANGES AND SAVE IN CHATTER
    # age = fields.Integer(string='Age', tracking=True)
    gender = fields.Selection([('male','Male'),('female','Female')], string='Gender', tracking=True)
    dob = fields.Date(string="Date Of Birth", tracking=True)
    ref = fields.Char(string="Reference",tracking=True, readonly=True)
    age = fields.Integer(string="Age", compute="_compute_age",inverse="_inverse_compute_age",tracking=True,store=True)
    active = fields.Boolean(string="Active", default=True)
    appointment_id = fields.Many2one(string="Appointment ID",comodel_name="hospital.appointment")
    image = fields.Image(string="Image")
    tag_ids = fields.Many2many('patient.tag',string="Patient Condition")
    appointment_count = fields.Integer(string="Appointment Count", compute="_compute_appointment_count", store=True)
    appointment_ids = fields.One2many('hospital.appointment','patient_id',string="Appointments")
    parent = fields.Char(string="Parent Name")
    marital_status = fields.Selection([('married','Married'),('singel','Single')], string="Marital Status", default='singel',tracking=True)
    partner_name = fields.Char(string="Partner Name")
    is_birthday = fields.Boolean(string="Is Birthday ?", compute="_compute_is_birthday")
    phone = fields.Char(string="Phone", tracking=True)
    gmail = fields.Char(string="Gmail", tracking=True)
    website = fields.Char(string="Website", tracking= True)



    @api.ondelete(at_uninstall=False)
    def _check_appointments(self):
        for rec in self:
            if rec.appointment_ids:
                raise ValidationError(_("You cannot delete a patient with appointments...!!!"))


    @api.depends('appointment_ids')
    def _compute_appointment_count(self):
        appointment_group = self.env['hospital.appointment'].read_group(domain=[],fields=['patient_id'], groupby=['patient_id'])
        for rec in self:
            rec.appointment_count = self.env['hospital.appointment'].search_count([('patient_id', '=', rec.id)])

    _sql_constraints = [
        ('unique_patient_name','unique (name,gender)','Name must be unique...!!!')
    ]

    @api.constrains('dob')
    def _check_dob(self):
        for rec in self:
            if rec.dob and rec.dob > fields.Date.today():
                raise ValidationError(_('The entered date of birth is not acceptable...!!!'))

    
    @api.model
    def create(self,vals):
        vals['ref'] = self.env['ir.sequence'].next_by_code('hospital.patient')
        # print("HG HOSPITAL : ",vals)
        return super(HospitalPatient,self).create(vals)
    

    def write(self,vals):
        # print("WIRTE METHOD TRIGGERED : ",vals)
        if not self.ref and not vals.get('ref'):
            vals['ref'] = self.env['ir.sequence'].next_by_code('hospital.patient')
        return super(HospitalPatient,self).write(vals)

    
    @api.depends('dob')
    def _compute_age(self):
        for data in self:
            today = date.today()
            if data.dob:
                data.age = today.year - data.dob.year
            else:
                data.age = 0


    @api.depends('age')
    def _inverse_compute_age(self):
        today = date.today()
        for rec in self:
            rec.dob = today - relativedelta.relativedelta(years=rec.age)

    # if age enter in negative number 
    # @api.onchange('age')
    # def _onchange_age(self):
    #     if self.age < 0:
    #         return {
    #             'warning': {
    #                 'title': "Invalid Age",
    #                 'message': "Age cannot be negative"
    #             }
    #         }
        
        
    def name_get(self):
        return [(rec.id, "[%s] - %s" % (rec.ref, rec.name)) for rec in self]


    def action_test(self):
        print(">>>>GROUP BY BUTTON CLICKED<<<<")
        return {
                'effect': {
                    'fadeout': 'slow',
                    'message': 'GROUP BY BUTTON CLICKED',
                    'type': 'rainbow_man',
                }
            }
    
    @api.depends('dob')
    def _compute_is_birthday(self):
        for rec in self:
            is_birthday = False
            if rec.dob:
                today = date.today()
                if today.day == rec.dob.day and today.month == rec.dob.month:
                    is_birthday = True
            rec.is_birthday = is_birthday 

    
    def action_view_appointments(self):
        return{
            'name' : _('Appointments'),
            'res_model' : 'hospital.appointment',
            'view_mode' : 'list,form,calendar,activity',
            'context' : {'default_patient_id':self.id},
            'domain' : [('patient_id', '=', self.id)],
            'target' : 'current',
            'type' : 'ir.actions.act_window'
        }
