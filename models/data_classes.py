from flask_login import UserMixin
from werkzeug.security import check_password_hash

def check_password(self, password):
    return check_password_hash(self.password, password)

from models.database import db

class Appointment:
    def __init__(self, 
                appointment_id: int = None,
                status : str = 'requested',
                approved: bool = False,
                date_appoint: str = None,
                time_slot: str = '9-10',
                seat_number: int = 1,
                client_id: int = None,
                professional_id: int = None,
                client_name: str = '',
                professional_name: str = '',
                service_name: int = 0,
                user_cancel_initiator: int = None
    ):
        '''
appointment_id, status, approved, date_appoint, time_slot, seat_number, client_id, 
 professional_id, client_name, professional_name, num_services, user_cancel_initiator
    '''
        self.appointment_id = appointment_id
        self.status = status
        self.approved = bool(approved)
        self.date_appoint = date_appoint if date_appoint != 'None' else None
        self.time_slot = time_slot
        self.seat_number = seat_number
        self.client_id = client_id
        self.professional_id = professional_id
        self.client_name = client_name
        self.professional_name = professional_name
        self.service_name = service_name
        self.user_cancel_initiator = user_cancel_initiator
   
    def __str__(self):
        return f'''
            Appointment ID: {self.appointment_id if self.appointment_id else 'N/A'}
            Status: {self.status}
            Approved: {'Yes' if self.approved else 'No'}
            Date: {self.date_appoint if self.date_appoint else 'N/A'}
            Time Slot: {self.time_slot}
            Seat Number: {self.seat_number}
            Client ID: {self.client_id if self.client_id else 'N/A'}
            Professional ID: {self.professional_id if self.professional_id else 'N/A'}
            Service Name: {self.service_name}
            Cancel Initiator: {self.user_cancel_initiator if self.user_cancel_initiator else 'N/A'}
        '''
#-----------------------------------------------------------------------------------------------------
class User(UserMixin):
    def __init__(self, user_id, user_name, email, password, user_type,
                 active=1, access_level=1, user_image='default-user.png',
                 phone_number='514-123 4567', address='Montreal', age=18,
                 pay_rate=None, speciality=None):
        self.id = user_id                     
        self.user_name = user_name
        self.email = email
        self.password = password
        self.user_type = user_type
        self.active = active
        self.access_level = access_level
        self.user_image = user_image
        self.phone_number = phone_number
        self.address = address
        self.age = age
        self.pay_rate = pay_rate
        self.speciality = speciality
    
    @staticmethod
    def get_user_by_id(user_id):
        row = db.select_one("salon_user", f"user_id = {user_id}")
        if not row:
            return None

        colnames = ['user_id', 'active', 'user_type', 'access_level', 'user_name', 'email',
                    'user_image', 'password', 'phone_number', 'address', 'age',
                    'pay_rate', 'speciality']
        user_data = dict(zip(colnames, row))

        return User(
            user_id=user_data['user_id'],
            user_name=user_data['user_name'],
            email=user_data['email'],
            password=user_data['password'],
            user_type=user_data['user_type'],
            active=user_data['active'],
            access_level=user_data['access_level'],
            user_image=user_data['user_image'],
            phone_number=user_data['phone_number'],
            address=user_data['address'],
            age=user_data['age'],
            pay_rate=user_data.get('pay_rate'),
            speciality=user_data.get('speciality')
        )

    #additional methods
    def get_full_name(self):
        return self.user_name

    def is_admin(self):
        return self.user_type.startswith('admin') or self.user_type == 'super'

    def is_professional(self):
        return self.user_type == 'professional'

    def is_client(self):
        return self.user_type == 'client'
    
    def check_password(self, password):
        return check_password_hash(self.password, password)

    @staticmethod
    def get_user_by_user_name(user_name):
        row = db.select_one("salon_user", f"user_name = '{user_name}'")
        if not row:
            return None

        colnames = ['user_id', 'active', 'user_type', 'access_level', 'user_name', 'email',
                    'user_image', 'password', 'phone_number', 'address', 'age',
                    'pay_rate', 'speciality']
        user_data = dict(zip(colnames, row))

        return User(
            user_id=user_data['user_id'],
            user_name=user_data['user_name'],
            email=user_data['email'],
            password=user_data['password'],
            user_type=user_data['user_type'],
            active=user_data['active'],
            access_level=user_data['access_level'],
            user_image=user_data['user_image'],
            phone_number=user_data['phone_number'],
            address=user_data['address'],
            age=user_data['age'],
            pay_rate=user_data.get('pay_rate'),
            speciality=user_data.get('speciality')
        ) 

from datetime import datetime
class SalonLog:
    def __init__(self, log_id=None, admin_id=None, action='', action_time=None):
        self.log_id = log_id
        self.admin_id = admin_id
        self.action = action
        self.action_time = action_time or datetime.now()

    def save(self):
        keys_str = 'admin_id', 'action'
        values = [self.admin_id, self.action]
        return db.insert_log(self.admin_id, self.action)

    @staticmethod
    def get_all_logs():
        return db.select_many("salon_log")

def is_superuser(self):
    return self.user_type == 'admin_super'

def is_admin_user(self):
    return self.user_type == 'admin_user'

def is_admin_appoint(self):
    return self.user_type == 'admin_appoint' 

class Report:
    def __init__(self,
                 report_id=None,
                 appointment_id=None,
                 status='inactive',
                 date_report=None,
                 feedback_professional='',
                 feedback_client=''):
        self.report_id = report_id
        self.appointment_id = appointment_id
        self.status = status
        self.date_report = date_report
        self.feedback_professional = feedback_professional
        self.feedback_client = feedback_client

    def __str__(self):
        return f"Report {self.report_id} - {self.status}"
