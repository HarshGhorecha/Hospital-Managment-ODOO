import datetime
from odoo import api, fields, models,_
from odoo.exceptions import ValidationError
from datetime import date
from dateutil import relativedelta

# [WIZARD]==> Used for wizards / popups, Data is temporary, Records are auto-deleted, Not meant for real business data
class CancelAppointmentWizard(models.TransientModel):
    _name = "cancel.appointment.wizard"
    _description = "Cancel Appointment Wizard"

    @api.model
    def default_get(self, fields_list):
        res =  super(CancelAppointmentWizard, self).default_get(fields_list)
        res['date_cancel'] = fields.Datetime.now()
        # GET THE OP ID IN THE CANCEL WIZARD VIEW
        # if self.env.context.get('active_id'):
        #     res['appointment_id'] = self.env.context.get('active_id')
        return res

    appointment_id = fields.Many2one('hospital.appointment',string="Appointment", domain=[('state', 'in', ('draft','in_consultation')),('priority','in',('0','1',False))])
    reason = fields.Text(string="Reason")
    date_cancel = fields.Date(string="Cancellation Date")

    def action_confirm_cancel(self):
        cancel_days = int(self.env['ir.config_parameter'].sudo().get_param('hg_hospital.cancel_day',default=0))
        booking_date = self.appointment_id.booking_date 
        allowed_day = booking_date - relativedelta.relativedelta(days=int(cancel_days))
      
        print("Cancel Day: ",cancel_days)
        print("Booking date: ", booking_date)
        print("Allowed Day: ",allowed_day)
        print("Today: ",fields.Date.today())
      
        if self.appointment_id.booking_date == fields.Date.today():
            raise ValidationError(_("Appointment cant be cancel on booking date...!!!"))
        elif allowed_day < fields.Date.today():
            raise ValidationError(_("Appointments can only be cancelled %s days before the booking date.") % cancel_days)
        else:
            self.appointment_id.action_cancel_appointment()
    
        return{
            'type':'ir.actions.client',
            'tag':'reload',
        }
    










        # cancel_days = self.env['ir.config_parameter'].get_param('hg_hospital.cancel_day')
        # allowed_day = self.appointment_id.booking_date - relativedelta.relativedelta(days=int(cancel_days))
        # if allowed_day < date.today():
        #     raise ValidationError(("Sorry, cancellation is not allowed for this booking...!"))
        # active_ids = self.env.context.get('active_ids', [])
        # appointments = self.env['hospital.appointment'].browse(active_ids)
        # appointments.action_cancel_appointment()
        # return {'type': 'ir.actions.act_window_close'}