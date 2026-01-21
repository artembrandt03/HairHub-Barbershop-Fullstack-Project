## Development Log 

## Byron Yang 

## April 7th - April 13th 2025  

## Time Spent this Week: 2-3HRS

Working on the development of the the Admin Blueprint, consisting of 4 types: 
admin_appointment 
admin_super 
admin_user 
members 

The functionality of these 4 types will be included in the bp_admin blueprint which will consist of the following 3 files. 

__init__.py 
forms.py 
routes.py 

Following the general structure of a Blueprint. 

The admin blueprint functionality has been implemented, but it will be dependent on the database to be created as well as its interaction with other blueprints. Some method names will be changed depending on how my partners define their BP as well as the database.  
 

## April 14th - April 30th 2025  

## Time Spent this Week: 3-4HRS 

Upon completion of the bp/appointment blueprint I can now start now the REPORT BLUEPRINT 

Moreover, I added the templates folder to store the html files for the bp_admin blueprint 

## APRIL 30TH - MAY 5TH 2025 

## TIME SPENT 4-6 HRS 

Added a bunch of recommendation fixes, regarding our database, what tables are missing, what columns are needed, what are the relationship would look like, and these changes will also need to be reflected in our database_classes.py to match our database so changes regarded in those classes were also added by me in comments, to be reviewed by my teamates and implemented. 

Fixes that might be needed: 


## 1
The users need to be able to choose from multiple services in the specs
service_name is a VARCHAR right now that only allows for 1 service for the customer
I think we should make that be handle with a foreign table

Something like: 

SALON_APPOINTMENT is gonna well, do what it does, stores a record about the APPOINTMENT, whilst SALON_SERVICE is gonna show the one or MULTIPLE  
services done during the appointment, linked by the appointment_id so a ONE_TO_MANY relationship. 

## 2
Another thing regarding DB, 

Admins need to flag/warn users
This means in SALON_USER we might need:
-warn_user INT DEFAULT 0 and at a certain count like 2 or 3 WARNINGS 
-Another column: blocked BOOL DEFAULT FALSE would be turned to TRUE 

Blocking the user, and restricting him, the way we do this is up to you guys 

Admin operations need to be logged, so we might need an additional table

SALON_LOG for action history performed by admins. I'm guessing it's gonna be a ONE_TO_MANY relationship, many logs can be assigned to 1 admin. 

## 3
Something like this would be okay I guess?: 

CREATE TABLE SALON_LOG (
    log_id SERIAL PRIMARY KEY,
    admin_id INTEGER REFERENCES SALON_USER(user_id),
    target_user_id INTEGER REFERENCES SALON_USER(user_id),
    action VARCHAR(255),
    action_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
); 

## 4
And for this, we might have something that looks like this: 

ALTER TABLE SALON_USER ADD COLUMN warning_flag INT DEFAULT 0;
ALTER TABLE SALON_USER ADD COLUMN blocked BOOLEAN DEFAULT FALSE; 

## 5
For this, if we're using SALON_SERVICE then, we need an extra data class in data_classes.py somethinng like SalonService to represent a service performed during an appointment, if we're designing in a way that an appointment can have multiple services which it should as per the project reqs. 

So something like this: 

class SalonService:
    def init(self, service_id=None, appointment_id=None, service_name='inactive',
                 service_duration=1, service_price=0.0, service_materials='none'):
        self.service_id = service_id
        self.appointment_id = appointment_id
        self.service_name = service_name
        self.service_duration = service_duration
        self.service_price = service_price
        self.service_materials = service_materials

    def str(self):
        return f"{self.service_name} ({self.service_duration}h) - ${self.service_price}"

    @staticmethod
    def get_by_appointment(appointment_id):
        return db.select_many("salon_service", f"appointment_id = {appointment_id}")

    def save(self):
        keys = ['appointment_id', 'service_name', 'service_duration', 'service_price', 'service_materials']
        values = [self.appointment_id, self.service_name, self.service_duration, self.service_price, self.service_materials]
        return db.insert("salon_service", keys, values)
We'd also have SALON LOG: 

from datetime import datetime

class SalonLog:
    def init(self, log_id=None, admin_id=None, target_user_id=None, action='', action_time=None):
        self.log_id = log_id
        self.admin_id = admin_id
        self.target_user_id = target_user_id
        self.action = action
        self.action_time = action_time or datetime.now()

    def save(self):
        keys = ['admin_id', 'target_user_id', 'action']
        values = [self.admin_id, self.target_user_id, self.action]
        return db.insert("salon_log", keys, values)

    @staticmethod
    def get_all_logs():
        return db.select_many("salon_log")
 

This would be for admin actions performed to users.
For salon_service within the database_classes.py for the Appointment class we'd remove:

service_name 

## 6 

But, on the other hand, we'd add a method in the appointment class: 

def get_services(self):
        from models.data_classes import SalonService
        return SalonService.get_by_appointment(self.appointment_id) 

Then SalonService would have this: 

 @staticmethod
    def get_by_appointment(appointment_id):
        return db.select_many("salon_service", f"appointment_id = {appointment_id}") 

## 7 
For the User Class, ADMIN CONTROLS are missing like 

def block(self):
        return db.update("salon_user", {'blocked': True}, f"user_id = {self.id}")

    def warn(self):
        return db.update("salon_user", {'warning_flag': self.warning_flag + 1}, f"user_id = {self.id}")

    def is_blocked(self):
        row = db.select_one("salon_user", f"user_id = {self.id}")
        return bool(row and row['blocked']) 

I'm not sure about the modularity of classes but I think database_classes should be what users can do not whether they can actually do it or not, I think permission privileges for these methods are performed in my admin blueprint I think, not sure though but I'll double check
So if a user has the permission given inside admin blueprint then these data classes methods will be accessible 

## 8 
Also if any blueprint need admin permission checks we can add helper methods in the data class: 

def is_super_admin(user):
    return user.user_type == 'admin_super'

def can_manage_users(user):
    return user.user_type in ['admin_super', 'admin_user'] 

## 9 
Also if any blueprint need admin permission checks we can add helper methods in the data class: 

def is_super_admin(user):
    return user.user_type == 'admin_super'

def can_manage_users(user):
    return user.user_type in ['admin_super', 'admin_user'] 

## 10 
Regarding the changes made to the database and database_classes I think we gotta modify the RESTful API a bit, I didn't look at it in detail but: 

service_name needs to be removed from 

POST /appointments 
GET /appointments 
PUT /appointments/<id> 

Then we'd define a new route like: 

POST /appointments/<id>/services (to add services to an appointment) 

And conversely we'd also need: 

GET /appointment/<id>/services (to list services too) 

Also,

in POST /reports 

We're missing the appointment_id key, we need it as reports is linked to an appointment_id through a FK in the database 

## 11 
Another thing regarding RESTful API, some ENDPOINTS are missing after changes to the database: 

SALON_SERVICE: 
-GET /appointments/<id>/services 
-POST /appointments/<id>/services (name duration, price and so on...)
-DELETE /services/<id> (if you want to delete a service we might need this I guess? ) 

SALON_LOG (New table in the datababse) 
-POST /logs (used by admins for issues)
-GET /logs (for super admin to audit if needed I guess?)
 

THESE FEATURES WERE ADDED IN THE MODELS TOO 
user.block()
user.warn()
user.is_blocked() 

Which are not supported by the RESTFul API. 

POST /users/<id>/block 
POST /users/<id>/warn 
GET /users/<id>/status (RETURNS TRUE OR FALSE, if we want to know if user is blocked or not I guess, but this is optional too) 

## 12  
Some routes should only be accessed by the admin, hence requiring 
@login_required 

-Restricted routes need to be @login_required 
-We could use something like current_user.is_admin()  or current_user.user_type in the routes 
-Permission checks can be done via helper methods, something that looks like this: 

def require_admin():
    if not current_user.is_admin():
        return jsonify({'error': 'Admin access required'}), 403 

## 13 
-Some endpoints are missing status_code returns for consistency 

## 14 
Also for endpoint consistency instead of: 
/users/delete/<id> 
/appointments/delete/<id>
/reports/delete/<id>

We could have: 

DELETE /users/<id>
DELETE /appointments/<id>
DELETE /reports/delete/<id>  

## 15 
Added endpoints for newly created tables like SALON_LOGS and the modified database tables 
-Added search and filtering capabilities as well  

## 16 
User Blueprint 
-Some optional options can be added in forms.py like: 
pay_rate and speciality: 

# Optional:
    # pay_rate = StringField('Pay Rate')
    # speciality = StringField('Speciality') 

What's missing: 

A blocked column was added in the DB, currenly blocked users can still log in. We can add something like this in the routes.py: 

if user_data.get('blocked'):
    flash("Your account is blocked. Please contact support.", "error")
    return render_template('login.html', form=form)
 

Also when logging in, maybe intead of querying a db we can use a class method: 

@staticmethod
def authenticate(email, password):
    row = db.select_one("salon_user", f"email = '{email}'")
    if row and check_password_hash(row['password'], password):
        return User(...)  # this builds and returns a user 
    return None

Profile route is missing, something like this: 

@user_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)
 

Some protected routes need the @login_required  

## 16 
User Blueprint 
-Some optional options can be added in forms.py like: 
pay_rate and speciality: 

# Optional:
    # pay_rate = StringField('Pay Rate')
    # speciality = StringField('Speciality') 

What's missing: 

A blocked column was added in the DB, currenly blocked users can still log in. We can add something like this in the routes.py: 

if user_data.get('blocked'):
    flash("Your account is blocked. Please contact support.", "error")
    return render_template('login.html', form=form)
 

Also when logging in, maybe intead of querying a db we can use a class method: 

@staticmethod
def authenticate(email, password):
    row = db.select_one("salon_user", f"email = '{email}'")
    if row and check_password_hash(row['password'], password):
        return User(...)  # this builds and returns a user 
    return None

Profile route is missing, something like this: 

@user_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)
 

Some protected routes need the @login_required  

As for the templates, 

might need stuff like 

edit_profile.html 
change_password.html (unless this is done within the profile.html, same thing with edit_profile)
admin_user_list.html (views all users, admin can do this for the admin-only UI) 

## 17 

## Issues 
service_name still used needs to be fixed as mentionned: 

2. Argument Constructor is not called in the right way: 
Appointment(
  appointment_tuple[0], appointment_tuple[1], appointment_tuple[3],
  appointment_tuple[2], ...
) 

Unless it's intended for the for 3 to be called before 2  

3. service_name needs to be removed from the Appointment form as we expect a new table that stores services linked to a single appointment id 

4. Current filters are used on the Python side after fetching all the rows, ideally you'd want to do this dynamically using SQL with WHERE clauses.  

5. Suggestions: 

-We should a view to see all the services related to an appointment: 
Something like this: 

@appointment_bp.route('/appointment/<int:appointment_id>/services')
@login_required
def view_services(appointment_id):
    services = SalonService.get_by_appointment(appointment_id)
    return render_template('appointment_services.html', services=services)
 

A route is needed to add or delete an appointment: 
For admins or clients I guess?: 

@appointment_bp.route('/appointment/delete/<int:id>', methods=['POST'])
@login_required
def delete_appointment(id):
    db.delete("salon_appointment", f"appointment_id = {id}")
    flash("Appointment deleted.", "success")
    return redirect(url_for('appointment_bp.list_appointments'))
 

Also, for the templates: 
 
- appointment.html is deprecated, appointment should have multiple entries of SalonService 
- We also need to display an actual service list for each appointment, something like this: 

{% if appointment.appointment_id %}
    <section class="section-details">
        <h3>Services:</h3>
        {% set services = namespace(items=[]) %}
        {% set services = appointment.get_services() %}
        {% if services %}
            <ul>
                {% for s in services %}
                    <li>{{ s.service_name }} — {{ s.service_duration }}h — ${{ s.service_price }}</li>
                {% endfor %}
            </ul>
        {% else %}
            <p>No services found for this appointment.</p>
        {% endif %}
    </section>
{% endif %}
 

Also how is the editing of appointment gonna do, through a button for edit, add or remove? 

Or through a new .html file (ex. edit_appointment.html) 

appointments.html: 
appointment.service_name needs to be replaced, depending on how you're gonna list the services. 

Maybe something like .join() of all the services ? It's up to you. 

New appointment button can also be added for UX: 

Something like this: 
<a class="btn" href="{{ url_for('appointment_bp.new_appointment') }}">+ Book New Appointment</a>

If you want to show multiple services for the appointments consider doing the following: 

1. Join salon_appointment with salon_service using a helper or view model.
2. Adjust route to pass list of services per appointment.
 
And you'd display something like this: 

Services:
<ul>
  {% for service in appointment.services %}
    <li>{{ service.service_name }}</li>
  {% endfor %}
</ul>


new_appointment.html: 

Button is hard coded, might be useful to use somthing like: 

<p> {{ form.submit() }} </p>
 
## 18 
Fixed reports to match the new data classes and database, all methods are there and the templates were written 

## 19 
Fixed admin to match the new data classes and database, all methods are there and the templates were re-written   

## 20 
Fixed main blueprint to include our new functionalities

Finally we've decided the modification of the table was too complicated as we would have to modify all the bp, so we just decided to keep the original one and we added a few columns, I've workd and developed the entire bp_admin, bp_report as well as the associated .css file, moreover, I've also added a couple features in bp_admin to be able to add a feedback, view a feedback, and the feedback been shown to bp_admin.











