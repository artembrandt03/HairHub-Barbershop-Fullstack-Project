from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, DateField, TimeField, DecimalField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Optional

class AppointmentForm(FlaskForm):
# appointment_id, status, approved, date_appoint, time_slot, seat_number, client_id, 
# professional_id, client_name, professional_name, service_name, user_cancel_initiator

    status = SelectField('Status', 
            choices=[
                ('', 'All'),
                ('open', 'Open'),
                ('closed', 'Closed'),
                ('cancelled', 'Cancelled')],
                default = '', 
                validators=[DataRequired()])
    date_appoint= DateField('Date', format='%Y-%m-%d', validators=[DataRequired()])
    time_slot = SelectField(
        'Time Slot',
        choices=[
          
            ('10-11', '10:00 AM - 11:00 AM'),
            ('11-12', '11:00 AM - 12:00 PM'),
            ('12-1', '12:00 PM - 1:00 PM'),
            ('1-2', '1:00 PM - 2:00 PM'),
            ('2-3', '2:00 PM - 3:00 PM'),
            ('3-4', '3:00 PM - 4:00 PM'),
            ('4-5', '4:00 PM - 5:00 PM'),
            ('5-6', '5:00 PM - 6:00 PM'),
            ('6-7', '6:00 PM - 7:00 PM'),
            ('7-8', '7:00 PM - 8:00 PM'),
        ],
        validators=[DataRequired()]
    )
    #seat_number = SelectField('Seat_number', choices=[( f"Seat "  + str(i), str(i) ) for i in range(1, 11)], validators=[DataRequired()])
    seat_number = SelectField('Seat_number', choices=[(str(i), str(i)) for i in range(1, 11)], validators=[DataRequired()])
    #professional = SelectField('Attendee', choices=[('barber', 'Barber')], validators=[DataRequired()])
    professional = SelectField('Professional', choices=[])
    service_name = SelectField('Service Name', choices=[('Haircut', 'Haircut'), ('BeardTrim', 'Beard Trim'), ('Facial', 'Facial')], validators=[DataRequired()])
    #service_name= SelectField('Number of Services', choices=[(str(i), str(i)) for i in range(1, 6)], validators=[DataRequired()])
    #duration = SelectField('Duration ', choices = [(str(i), f"{i} hour(s)") for i in range(1, 6)], validators=[DataRequired()])
    client_id = HiddenField("Client ID")
    client_name = HiddenField("Client Name")
    #price = DecimalField('Price', places=2, validators=[DataRequired()])
    
    submit = SubmitField('Book Appointment')


# appointment_form  => 9 columns
# status, venue, date_appoint, time_slot, professional, services, duration, price, submit

# this is how the salon_appointment table looks like on db
# => 12
#------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
class ModifyAppointmentForm(FlaskForm):
    date_appoint = DateField('Date', format='%Y-%m-%d', validators=[Optional()])
    time_slot = SelectField(
        'Time Slot',
        choices=[
            ('', '—'),  # empty default for optional field
            ('10-11', '10:00 AM - 11:00 AM'),
            ('11-12', '11:00 AM - 12:00 PM'),
            ('12-1', '12:00 PM - 1:00 PM'),
            ('1-2', '1:00 PM - 2:00 PM'),
            ('2-3', '2:00 PM - 3:00 PM'),
            ('3-4', '3:00 PM - 4:00 PM'),
            ('4-5', '4:00 PM - 5:00 PM'),
            ('5-6', '5:00 PM - 6:00 PM'),
            ('6-7', '6:00 PM - 7:00 PM'),
            ('7-8', '7:00 PM - 8:00 PM'),
        ],
        validators=[Optional()]
    )
    seat_number = SelectField(
        'Seat Number',
        choices=[('', '—')] + [(str(i), str(i)) for i in range(1, 11)],
        validators=[Optional()]
    )
    service_name = SelectField(
        'Service Name',
        choices=[
            ('', '—'),
            ('Haircut', 'Haircut'),
            ('BeardTrim', 'Beard Trim'),
            ('Facial', 'Facial')
        ],
        validators=[Optional()]
    )

    appointment_id = HiddenField()
    submit = SubmitField('Save Changes')