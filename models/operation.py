from odoo import fields, models, api, _

class HospitalOperation(models.Model):
    _name="hospital.operation"
    _description="Hospital Description"
    _log_access = False

    name = fields.Many2one('res.users', string="Doctor")
    operation_name = fields.Char(string="Name")
    #Reference = REFERENCE STORE DATA IN STRING BYDEFAULT IN POSTGRES
    record_reference = fields.Reference(selection=[('hospital.patient', 'Patient'),
                                                   ('hospital.appointment', 'Appointment')],string="Record")

    @api.model
    def name_create(self, name):
        return self.create({'operation_name' : name}).name_get()[0]