from odoo import http
from odoo.http import request

class HospitalFeedbackController(http.Controller):

    @http.route('/feedback', auth='public', website=True)
    def feedback_form(self):
        return request.render(
            'hg_hospital.feedback_form_template'
        )

    # HANDLE FORM SUBMIT
    @http.route(
        '/feedback/submit',
        auth='public',
        website=True,
        methods=['POST'],
        csrf=True
    )
    def feedback_submit(self, **post):
        request.env['hospital.feedback'].sudo().create({
            'name': post.get('name'),
            'email': post.get('email'),
            'rating': post.get('rating'),
            'feedback': post.get('feedback'),
        })
        return request.redirect('/feedback/thanks')

    # THANK YOU PAGE
    @http.route('/feedback/thanks', auth='public', website=True)
    def feedback_thanks(self):
        return request.render(
            'hg_hospital.feedback_thanks'
        )
    
