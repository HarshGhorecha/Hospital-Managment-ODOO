from odoo import fields, models, api

class HospitalFeedback(models.Model):
    _name="hospital.feedback"
    _description="Hospital Feedback"

    name = fields.Char(string="Name", required=True)
    email = fields.Char(string="Email")
    feedback = fields.Text(string="Feedback", required=True)

    rating = fields.Selection([
        ('1','Very Bad'),
        ('2','Bad'),
        ('3','Average'),
        ('4','Good'),
        ('5','Excellent'),
    ], string="Rating")

    feedback_date = fields.Datetime(string="Feedback Date", default=fields.Datetime.now)