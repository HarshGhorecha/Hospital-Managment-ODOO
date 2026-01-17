# -*- coding: utf-8 -*-
from odoo import api, fields, models,_
import logging
from odoo.exceptions import ValidationError


_logger = logging.getLogger(__name__)

class HospitalAppointment(models.Model):
    _name = 'hospital.appointment'
    _description = 'Hospital Appointment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    # _rec_name = 'sequence'
    _order = "id desc"

    patient_id = fields.Many2one(comodel_name="hospital.patient", string="Patient", ondelete='restrict')
    #ondelete='casacade' = DELETE EVERYTHING LINKED AUTOMATICALLY
    #ondelete ='restrict' = you are NOT allowed  to delete  the parent if it has related records
    #[comodel_name --> IF U DONT SPECIFY IT WILL TAKE VALUE FROM THE 1ST POSSITION ]
    gender = fields.Selection(related='patient_id.gender',readonly=False)
    appointment_time = fields.Datetime(string="Appointment Time", default=fields.Datetime.now)
    booking_date = fields.Date(string="Booking Date", default=fields.Date.context_today)
    ref = fields.Char(string="Reference",tracking=True, help="Reference_No. from the patient records")
    name = fields.Char(string="Sequence",readonly=True)#Sequence
    prescription = fields.Html(string="Prescription")
    doctor_id = fields.Many2one('res.users', string="Doctor")
    pharmacy_line_ids = fields.One2many('appointment.pharmacy.lines','appointment_id',string="Pharmacy Lines")
    hide_sales_price = fields.Boolean(string="Hide Sales Price")
    operation_id = fields.Many2one('hospital.operation', string="Operation")
    priority = fields.Selection([
        ('0','Normal'),
        ('1','Low'),
        ('2','High'),
        ('3','Very High')],default='0',string="Priority")
    state = fields.Selection([
        ('draft','Draft'),
        ('in_consultation','In Consultation'),
        ('done','Done'),
        ('cancel','Cancel')],default='draft',string="state", required=True, tracking=True)
    progress = fields.Integer(string="Progress", compute="_compute_progress")
    duration = fields.Float(string="Duration")
    company_id = fields.Many2one('res.company', string="Company", default=lambda self : self.env.company)
    currency_id = fields.Many2one('res.currency', related='company_id.currency_id')

    @api.model
    def create(self,vals):
        vals['name'] = self.env['ir.sequence'].next_by_code('hospital.appointment')
        return super(HospitalAppointment,self).create(vals)
    

    def unlink(self):
        # print("Test===================================")
        for rec in self:
            if rec.state != 'draft':
                raise ValidationError(_("You can delete appointment only in  DRAFT status...!!!"))
        return super().unlink()


    # def write(self,vals):
    #     if not self.sequence and not vals.get('sequence'):
    #         vals['name'] = self.env['ir.sequence'].next_by_code('hospital.appointment')
    #     return super(HospitalAppointment,self).write(vals)

    


    #this fuction get the id of patient reference
    @api.onchange('patient_id')
    def onchange_patient_id(self):
        self.ref = self.patient_id.ref

    def object_type(self):
        _.info("Button clicked!!!!!!!!!!")
        return {
            'type' : 'ir.actions.act_url',
            'target' : 'new',#'self', = it will open url in current page and 'NEW; will open in new page
            'url' : 'http://www.odoo.com'
        }
        
    
    def action_in_consultation(self):
        for rec in self:
            if rec.state == 'draft':
                rec.state = "in_consultation"

    def action_done(self):
        for rec in self:
            rec.state = "done"

    def action_cancel_appointment(self):
        for rec in self:
            rec.state = "cancel"

    # == WIZARD CANCEL ==
    def action_cancel(self):
        action = self.env.ref('hg_hospital.action_cancel_appointment_wizard').read()[0]
        return action

    def action_draft(self):
        for rec in self:
            rec.state = "draft"

    @api.depends('state')
    def _compute_progress(self):
        for rec in self:
            if rec.state == 'draft':
                progress = 25
            elif rec.state == 'in_consultation':
                progress = 50
            elif rec.state == 'done':
                progress = 100
            else:
                progress = 0
            rec.progress = progress



    # def action_send_mail(self):
    #     template = self.env.ref('hg_hospital.appointment_mail_template')
    #     for rec in self:
    #         if rec.patient_id.gmail:
    #             email_values = {
    #                 'email_cc': True,
    #                 'auto_delete': True,
    #                 'recipient_ids': [],
    #                 'partner_ids': [],
    #                 'scheduled_date': True,
    #             }
    #             template.send_mail(rec.id, force_send=True)

    def action_send_mail(self):
        template = self.env.ref('hg_hospital.appointment_mail_template')

        for rec in self:
            if rec.patient_id.gmail:
                rec.message_post_with_template(
                    template_id=template.id,
                    email_layout_xmlid='mail.mail_notification_light'
                )

                
            
  



class AppointmentPharmacyLines(models.Model):
    _name = 'appointment.pharmacy.lines'
    _description = 'Appointment Pharmacy Lines'

    product_id = fields.Many2one('product.product', required=True)
    price_unit = fields.Float(related='product_id.list_price')
    qty = fields.Integer(string="Quantity",default = 1)
    appointment_id = fields.Many2one('hospital.appointment', string="Appointment")
    currency_id = fields.Many2one('res.currency', related='appointment_id.currency_id')
    price_subtotal = fields.Monetary(string='Subtotal', compute="_compute_price_subtotal")


    @api.depends('price_unit','qty')
    def _compute_price_subtotal(self):
        for rec in self:
            rec.price_subtotal = rec.price_unit * rec.qty