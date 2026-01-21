from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, SelectField, IntegerField, TextAreaField
from wtforms.validators import DataRequired

class ManageUserForm(FlaskForm):
    target_user_id = IntegerField("User ID", validators=[DataRequired()])
    action = SelectField("Action", choices=[
        ('block', 'Block'),
        ('warn', 'Warn'),
        ('delete', 'Delete'),
        ('promote_user', 'Promote to Admin_user'),
        ('promote_appoint', 'Promote to Admin_appoint'),
        ('promote_super', 'Promote to Admin_super')
    ])
    reason = TextAreaField("Reason", validators=[DataRequired()])
    submit = SubmitField("Execute Action")

class ManageAppointmentForm(FlaskForm):
    appointment_id = IntegerField("Appointment ID", validators=[DataRequired()])
    action = SelectField("Action", choices=[
        ('approve', 'Approve'),
        ('delete', 'Delete'),
        ('change_status', 'Change Status')
    ])
    new_status = StringField("New Status")
    submit = SubmitField("Execute Action")

class ManageReportForm(FlaskForm):
    report_id = IntegerField("Report ID", validators=[DataRequired()])
    action = SelectField("Action", choices=[
        ('delete', 'Delete'),
        ('change_status', 'Change Status')
    ])
    new_status = StringField("New Status")
    submit = SubmitField("Execute Action")
