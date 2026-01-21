from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, PasswordField, SubmitField, FileField, SelectField, FloatField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional
from flask_wtf.file import FileAllowed

class RegisterForm(FlaskForm):
    user_name = StringField('Username', validators=[DataRequired(), Length(min=3, max=15)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    user_type = SelectField('Registering As', choices=[('client', 'Client'), ('professional', 'Professional')], validators=[DataRequired()])
    phone_number = StringField('Phone Number', default='514-123 4567')
    address = StringField('Address', default='Montreal')
    age = StringField('Age', default='18')
    pay_rate = StringField('Pay Rate')  # Only for professionals
    speciality = StringField('Speciality')  # Only for professionals
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class ProfileForm(FlaskForm):
    user_name = StringField('Username') 
    email = StringField('Email')         
    phone_number = StringField('Phone Number')
    address = StringField('Address')
    age = IntegerField('Age', validators=[Optional()])
    image = FileField('Profile Picture', validators=[FileAllowed(['jpg', 'png', 'jpeg'], 'Images only!')])

    # Only used by professionals:
    pay_rate = FloatField('Pay Rate ($)', validators=[Optional()])
    speciality = StringField('Speciality')

class PasswordResetForm(FlaskForm):
    old_password = PasswordField('Old Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(),
        EqualTo('new_password', message='Passwords must match')
    ])
    submit = SubmitField('Reset Password')