from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.bp_admin import bp_admin
from models.data_classes import Appointment, SalonLog
from models.database import db
from wtforms import StringField, SelectField, DateField, SubmitField, IntegerField, TextAreaField
from flask_wtf import FlaskForm
from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import PasswordField, DecimalField 
from wtforms.validators import DataRequired, Email, Length, NumberRange

class ManageUserForm(FlaskForm):
    target_user_id = IntegerField("User ID", validators=[DataRequired()])
    action = SelectField("Action", choices=[
        ('block', 'Block'),
        ('unblock', 'Unblock'),
        ('warn', 'Warn'),
        ('delete', 'Delete')
    ])
    reason = TextAreaField("Reason", validators=[DataRequired()])
    submit = SubmitField("Execute Action") 


class ManageReportForm(FlaskForm):
    report_id = IntegerField("Report ID", validators=[DataRequired()])
    action = SelectField("Action", choices=[("edit_client", "Edit Client Feedback"), ("edit_professional", "Edit Professional Feedback"), ("delete", "Delete Report")], validators=[DataRequired()])
    feedback = TextAreaField("New Feedback (if editing)", render_kw={"rows": 4})
    submit = SubmitField("Submit")



class PromoteUserForm(FlaskForm):
    target_user_id = IntegerField("User ID", validators=[DataRequired()])
    new_role = SelectField("New Role", choices=[
        ('admin_user', 'Admin - User Manager'),
        ('admin_appoint', 'Admin - Appointment Manager'),
        ('super', 'Super Admin')
    ])
    reason = TextAreaField("Reason for Promotion", validators=[DataRequired()])
    submit = SubmitField("Promote User")


from wtforms import BooleanField

class EditAppointmentForm(FlaskForm):
    appointment_id = IntegerField("Appointment ID", validators=[DataRequired()])
    status = SelectField("Status", choices=[('open', 'Open'), ('closed', 'Closed')], validators=[DataRequired()])
    date_appoint = DateField("Date", format='%Y-%m-%d', validators=[DataRequired()])
    time_slot = SelectField("Time Slot", choices=[('10-11', '10:00 AM - 11:00 AM'),
            ('11-12', '11:00 AM - 12:00 PM'),
            ('12-1', '12:00 PM - 1:00 PM'),
            ('1-2', '1:00 PM - 2:00 PM'),
            ('2-3', '2:00 PM - 3:00 PM'),
            ('3-4', '3:00 PM - 4:00 PM'),
            ('4-5', '4:00 PM - 5:00 PM'),
            ('5-6', '5:00 PM - 6:00 PM'),
            ('6-7', '6:00 PM - 7:00 PM'),
            ('7-8', '7:00 PM - 8:00 PM')], validators=[DataRequired()])
    seat_number = SelectField("Seat", choices=[(str(i), str(i)) for i in range(1, 11)], validators=[DataRequired()])
    service_name = SelectField("Service", choices=[('Haircut', 'Haircut'), ('BeardTrim', 'Beard Trim'), ('Facial', 'Facial')], validators=[DataRequired()])
    submit_edit = SubmitField("Edit Appointment")

class DeleteAppointmentForm(FlaskForm):
    appointment_id = IntegerField("Appointment ID", validators=[DataRequired()])
    submit_delete = SubmitField("Delete Appointment")


class CreateAppointmentForm(FlaskForm):
    status = SelectField("Status", choices=[
        ('open', 'Open'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled'),
        ('requested', 'Requested')], default='requested', validators=[DataRequired()])
    
    date_appoint = DateField("Date", format='%Y-%m-%d', validators=[DataRequired()])
    
    time_slot = SelectField("Time Slot", choices=[
        ('10-11', '10:00 AM - 11:00 AM'),
        ('11-12', '11:00 AM - 12:00 PM'),
        ('12-1', '12:00 PM - 1:00 PM'),
        ('1-2', '1:00 PM - 2:00 PM'),
        ('2-3', '2:00 PM - 3:00 PM'),
        ('3-4', '3:00 PM - 4:00 PM'),
        ('4-5', '4:00 PM - 5:00 PM'),
        ('5-6', '5:00 PM - 6:00 PM'),
        ('6-7', '6:00 PM - 7:00 PM'),
        ('7-8', '7:00 PM - 8:00 PM')
    ], validators=[DataRequired()])
    
    seat_number = SelectField("Seat", choices=[(str(i), str(i)) for i in range(1, 11)], validators=[DataRequired()])
    client_id = IntegerField("Client ID", validators=[DataRequired()])
    client_name = StringField("Client Name", validators=[DataRequired()])
    professional_id = IntegerField("Professional ID", validators=[DataRequired()])
    professional_name = StringField("Professional Name", validators=[DataRequired()])
    service_name = SelectField("Service", choices=[
        ('Haircut', 'Haircut'),
        ('BeardTrim', 'Beard Trim'),
        ('Facial', 'Facial')
    ], validators=[DataRequired()])
    
    submit_create = SubmitField("Create Appointment")

from wtforms.validators import EqualTo

class AdminCreateUserForm(FlaskForm):
    user_name = StringField('Username', validators=[DataRequired(), Length(min=3, max=15)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    user_type = SelectField('Registering As', choices=[
        ('client', 'Client'),
        ('professional', 'Professional'),
        ('admin_user', 'Admin - User Manager'),
        ('admin_appoint', 'Admin - Appointment Manager'),
        ('super', 'Super Admin')
    ], validators=[DataRequired()])
    phone_number = StringField('Phone Number', default='514-123 4567')
    address = StringField('Address', default='Montreal')
    age = StringField('Age', default='18')
    pay_rate = StringField('Pay Rate')  
    speciality = StringField('Speciality')
    submit = SubmitField('Create User')












