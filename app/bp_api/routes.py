import datetime
from flask import Blueprint, jsonify, redirect, url_for, flash, request, render_template
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models.database import db
from models.db_services import DBService
from . import api_bp
from models.data_classes import User
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity, get_jwt


# =======================================================================
#                               JWT
# access_token = create_access_token(identity=user.id)
# @jwt_required()

@api_bp.route('/login', methods = ['POST'])
def api_login():
    data = request.get_json()
    username, password = data.get('user_name'), data.get('password')
    if not username or not password: 
        return jsonify({"error": "Username adn password required"}), 400
    user = User.get_user_by_user_name(username)
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid username or password"}), 401
    
    if user.user_type != 'super':
        return jsonify({"error": "Access restricted to super users only"}), 403  # Forbidden if not 'super'

    access_token = create_access_token(identity = str(user.id), 
                                       additional_claims = {"username": user.user_name,
                                                             "user_type": user.user_type},
                                       expires_delta = datetime.timedelta(minutes=30)
    )

    return jsonify(
        {
            "access_token": access_token,
            "user":{
                "id": user.id,
                "username": user.user_name
            }
        }
    ), 200
#                                 request to get token

# curl -X POST http://localhost:5020/api/login \
# -H "Content-Type: application/json" \
# -d '{
#   "user_name": "hsafari",
#   "password": "hab123"
# }'

# curl -X POST http://localhost:5020/api/login \
# -H "Content-Type: application/json" \
# -d '{
#   "user_name": "nasr",
#   "password": "nasr1234"
# }'

# UPDATE salon_user
# SET user_type = 'super'
# WHERE user_id = 1;

# UPDATE salon_user
# SET user_type = 'super'
# WHERE user_id = 43;

# =======================================================================
#                               Users

@api_bp.route('/main', methods = ['GET'])
def main():
    context ={'title': 'All apis', 'main_heading' : ' Api page'}

    return render_template('api.html', context = context )


@api_bp.route('/users/redirect', methods=['GET'])
def redirect_to_user_by_id():
    user_id = request.args.get('id')
    if user_id and user_id.isdigit():
        return redirect(url_for('api_bp.get_user_by_id', id=int(user_id)))
    return jsonify({'error': 'Invalid ID'}), 400

@api_bp.route('/appointments/redirect', methods=['GET'])
def redirect_to_appointment_by_id():
    appointment_id = request.args.get('id')
    if appointment_id and appointment_id.isdigit():
        return redirect(url_for('api_bp.get_appointment_by_id', id=int(appointment_id)))
    return jsonify({'error': 'Invalid ID'}), 400

@api_bp.route('/reports/redirect', methods=['GET'])
def redirect_to_report_by_id():
    report_id = request.args.get('id')
    if report_id and report_id.isdigit():
        return redirect(url_for('api_bp.get_report_by_id', id=int(report_id)))
    return jsonify({'error': 'Invalid ID'}), 400


# Get users
@api_bp.route('/users', methods = ['GET'])
#@login_required
def users():
    # user table columns on database
    # user_id, active, user_type, access_level, user_name, email,
    # user_image, password, phone_number, address, age, pay_rate, speciality
    
    # if not current_user.is_authenticated:
    #     flash('You must be logged in to view the users list.', 'danger')
    #     return redirect(url_for('user_bp.login'))

    # def admin_only_route():
    #     if current_user.access_level != 1:
    #         return jsonify({'error': 'Admin access required'}), 403

    user_list = []
    # db.select_many('salon_user', 'user_type = \'professional\'')
    users = db.select_many('salon_user')
    if users is None:
        return jsonify({'Error: " not found! "'}) , 404
    else:
        for user_tuple in users:
            user_list.append({
                'user_id': user_tuple[0],
                'active': user_tuple[1],
                'user_type': user_tuple[2],
                'access_level': user_tuple[3],
                'user_name' :user_tuple[4],
                'email' :user_tuple[5],
                'user_image' :user_tuple[6],
                # 'password' :user_tuple[7],
                'phone_number' :user_tuple[8],
                'address' :user_tuple[9],
                'age' :user_tuple[10],
                'pay_rate' :user_tuple[11],
                'speciality' :user_tuple[12]
                }  )
    return jsonify( user_list )

# curl -X GET http://localhost:5020/api/users

#-------------------------------------------------------------------------------------
# Get User
@api_bp.route('/users/<int:id>', methods=['GET'])
def get_user_by_id(id):
    user_tuple = db.select_one('salon_user',f'user_id = {id}')
    if user_tuple:
        return jsonify( {
                'user_id': user_tuple[0],
                'active': user_tuple[1],
                'user_type': user_tuple[2],
                'access_level': user_tuple[3],
                'user_name' :user_tuple[4],
                'email' :user_tuple[5],
                'user_image' :user_tuple[6],
                # 'password' :user_tuple[7],
                'phone_number' :user_tuple[8],
                'address' :user_tuple[9],
                'age' :user_tuple[10],
                'pay_rate' :user_tuple[11],
                'speciality' :user_tuple[12]
                })
    return jsonify({'Error' : f' user {id} not found!'})
#curl -X GET http://localhost:5020/api/users/3

#-------------------------------------------------------------------------------------
# Add User
@api_bp.route('/users', methods=['POST'])
@jwt_required()
def new_user():
    data = request.json
    required_fields = [
        "active", "user_type", "access_level", "user_name", "email",
        "user_image", "password", "phone_number", "address", "age", "pay_rate", "speciality"
    ]
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400

    hashed_password = generate_password_hash(data['password'])

    keys = 'active, user_type, access_level, user_name, email, user_image, password, phone_number, address, age, pay_rate, speciality'
    values = ( 
        data.get('active', 1), 
        data.get('user_type', 'admin'),  
        data.get('access_level', 2),  
        data.get('user_name'),
        data.get('email'),
        data.get('user_image', 'default.png'), 
        f'{hashed_password}',
        data.get('phone_number'),
        data.get('address'),
        data.get('age'),
        data.get('pay_rate', 0.00),
        data.get('speciality', '') 
    )
    user_added = db.insert('salon_user', keys, values)
    if not user_added:
            return jsonify({'message' : ' internal server error'}), 500
    
    return jsonify({'message': 'User added successfully'}), 201
# to add a user through CURL  JWT is required 
 
# curl -X POST http://localhost:5020/api/users \
# -H "Content-Type: application/json" \
# -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc0NzA1ODUzMywianRpIjoiYzZmZGVlMTctMTBhYS00MDdkLTkzZTUtNjU1ZWE3MzcxZjJlIiwidHlwZSI6ImFjY2VzcyIsInN1YiI6IjE4IiwibmJmIjoxNzQ3MDU4NTMzLCJjc3JmIjoiNTQ4MzM1YjktMzcxMS00Njg4LWFhYWMtMGVhZGJmYWY0OTMxIiwiZXhwI" \
# -d '{
#   "active": "1",
#   "user_type": "client",
#   "access_level": "1",
#   "user_name": "Artem",
#   "email": "john.doe@example.com",
#   "user_image": "default_user.png",
#   "password": "hashedpassword123",
#   "phone_number": "123-456-7890",
#   "address": "123 Main St",
#   "age": "28",
#   "pay_rate": "25.00",
#   "speciality": "hair stylist"
# }'


#-------------------------------------------------------------------------------------
# Delete User
@api_bp.route('/users/delete/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_user(id):

    user = db.select_one('salon_user', f'user_id = {id}')
    if not user: 
        return jsonify( { 'message' : f'user with id: {id} not found to delete'}), 404        

    user_deleted = db.delete('salon_user', f'user_id = {id}')
    if not user_deleted:
            return jsonify({'message' : ' internal server/database error'}), 500

    return jsonify( {'message' : f' user with id {id} deleted successfully'} ), 200

# to delete users through CURL and JWT
# curl -X DELETE http://localhost:5020/api/users/delete/16 \
# -H "Authorization: Bearer "


#-------------------------------------------------------------------------------------

# Update user
@api_bp.route('/users/<int:id>', methods=['PUT'])
@jwt_required()
def update_user(id):
    data = request.json
    if not data:
        return jsonify({'error': 'No update data provided'}), 400

    user = db.select_one('salon_user', f'user_id = {id}')
    if not user:
        return jsonify({'error': f'User with id {id} not found'}), 404

    updates = []
    for key, value in data.items():
        if key == 'password':
            value = generate_password_hash(value)
        # Add quotes if it's a string
        value_str = f"'{value}'" if isinstance(value, str) else str(value)
        updates.append(f"{key} = {value_str}")

    updates_str = ", ".join(updates)
    update_result = db.update('salon_user', updates_str, f"user_id = {id}")

    if not update_result:
        return jsonify({'message': 'Internal server error'}), 500

    return jsonify({'message': f'User {id} updated successfully'}), 200

# to update a single users info through CURL and JWT

# curl -X PUT http://localhost:5020/api/users/37 \
#   -H "Content-Type: application/json" \
#   -H "Authorization: Bearer " \
#   -d '{
#     "user_name": "UpdatedBYJWT",
#     "email": "updated@example.com",
#     "password": "newpass456",
#     "pay_rate": 35.00
#   }'


#==============================================================================
#                                   APPOINTMENTS 

#Get appointments
@api_bp.route('/appointments', methods = ['GET'])
#@login_required

def appointments():
    # appointment table on DB

    # appointment_id, status, approved, date_appoint, time_slot, seat_number, client_id, 
    # professional_id, client_name, professional_name, service_name, user_cancel_initiator
    
    # if not current_user.is_authenticated:
    #     flash('You must be logged in to view the users list.', 'danger')
    #     return redirect(url_for('user_bp.login'))

    # def admin_only_route():
    #     if current_user.access_level != 1:
    #         return jsonify({'error': 'Admin access required'}), 403
    
    appointment_list = []
    # db.select_many('salon_user', 'user_type = \'professional\'')
    appointments = db.select_many('salon_appointment')
    if appointments is None:
        return jsonify({'Error: " not found! "'}) , 404
    else:
        for appointment_tuple in appointments:
            appointment_list.append({
                'appointment_id': appointment_tuple[0],
                'status': appointment_tuple[1],
                'approved': appointment_tuple[2],
                'date_appoint': appointment_tuple[3],
                'time_slot': appointment_tuple[4],
                'seat_number': appointment_tuple[5],
                'client_id': appointment_tuple[6],
                'professional_id': appointment_tuple[7],
                'client_name': appointment_tuple[8],
                'professional_name': appointment_tuple[9],
                'service_name': appointment_tuple[10],
                'user_cancel_initiator': appointment_tuple[11]
                }  )
    return jsonify( appointment_list )

# curl -X GET http://localhost:5020/api/appointments

#-----------------------------------------------------------------------------
# Get appointment
@api_bp.route('/appointments/<int:id>', methods=['GET'])
def get_appointment_by_id(id):
    appointment_tuple = db.select_one('salon_appointment',f'appointment_id = {id}')
    if appointment_tuple:
        return jsonify( {
                'appointment_id': appointment_tuple[0],
                'status': appointment_tuple[1],
                'approved': appointment_tuple[2],
                'date_appoint': appointment_tuple[3],
                'time_slot': appointment_tuple[4],
                'seat_number': appointment_tuple[5],
                'client_id': appointment_tuple[6],
                'professional_id': appointment_tuple[7],
                'client_name': appointment_tuple[8],
                'professional_name': appointment_tuple[9],
                'service_name': appointment_tuple[10],
                'user_cancel_initiator': appointment_tuple[11]
                })
    return jsonify({'Error' : f' appointment with id {id} not found!'})
#curl -X GET http://localhost:5020/api/appointments/3

#-----------------------------------------------------------------------------

# Add appointment 
@api_bp.route('/appointments', methods=['POST'])
@jwt_required()
def new_appointment():
    data = request.json
   
    required_fields = [
        "status", "approved", "date_appoint", "time_slot",
        "seat_number", "client_id", "professional_id", "client_name",
        "professional_name", "service_name", "user_cancel_initiator"
    ]

    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400

    keys = ''' status, approved, date_appoint, time_slot, seat_number, client_id,
        professional_id, client_name, professional_name, service_name, user_cancel_initiator'''
    values = ( 
        data.get('status'),  
        data.get('approved'),  
        data.get('date_appoint'),
        data.get('time_slot'),
        data.get('seat_number'), 
        data.get('client_id'),
        data.get('professional_id'),
        data.get('client_name'),
        data.get('professional_name'),
        data.get('service_name'),
        data.get('user_cancel_initiator') 
    )
    user_added = db.insert('salon_appointment', keys, values)
    if not user_added:
            return jsonify({'message' : ' internal server error'}), 500
    
    return jsonify({'message': 'appointment added successfully'}), 201
# to add an appointment through CURL and JWT
 
# curl -X POST http://localhost:5020/api/appointments \
# -H "Content-Type: application/json" \
# -H "Authorization: Bearer " \
# -d '{
#     "status" : "open", 
#     "approved" : "0", 
#     "date_appoint": null , 
#     "time_slot": "6-7", 
#     "seat_number" : "10", 
#     "client_id" : "10",
#     "professional_id" : "10", 
#     "client_name" : "JWT Test",
#     "professional_name" : "JWT Test",
#     "service_name" : "JWT",
#     "user_cancel_initiator" : null 
#  }'


#-------------------------------------------------------------------------------------
# Delete appointment
@api_bp.route('/appointments/delete/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_appointment(id):

    appointment = db.select_one('salon_appointment', f'appointment_id = {id}')
    if not appointment: 
        return jsonify( { 'message' : f' appointment with id: {id} not found to delete'}), 404        

    appointment_deleted = db.delete('salon_appointment', f'appointment_id = {id}')
    if not appointment_deleted:
            return jsonify({'message' : ' internal server/database error'}), 500

    return jsonify( {'message' : f' appointment with id {id} deleted successfully'} ), 200

# to delete appointment through CURl and JWT
# curl -X DELETE http://localhost:5020/api/appointments/delete/18 \
# -H "Authorization: Bearer "

#----------------------------------------------------------------------

# Update appointment
@api_bp.route('/appointments/<int:id>', methods=['PUT'])
@jwt_required()
def update_appointment(id):
    data = request.json
    if not data:
        return jsonify({'error': 'No update data provided'}), 400

    appointment = db.select_one('salon_appointment', f'appointment_id = {id}')
    if not appointment:
        return jsonify({'error': f'appointment with id {id} not found'}), 404

    updates = []
    for key, value in data.items():

        value_str = f"'{value}'" if isinstance(value, str) else str(value)
        updates.append(f"{key} = {value_str}")

    updates_str = ", ".join(updates)
    update_result = db.update('salon_appointment', updates_str, f"appointment_id = {id}")

    if not update_result:
        return jsonify({'message': 'Internal server error'}), 500

    return jsonify({'message': f'appointment {id} updated successfully'}), 200

# to update a single appointment info through CURL and JWT

# curl -X PUT http://localhost:5020/api/appointments/19 \
# -H "Content-Type: application/json" \
# -H "Authorizatipon: Bearer "
# -d '{
#     "status" : "open", 
#     "approved" : "0", 
#     "date_appoint":  "2025-05-20", 
#     "time_slot": "6-7", 
#     "seat_number" : "10", 
#     "client_id" : "10",
#     "professional_id" : "10", 
#     "client_name" : "Updated by JWT",
#     "professional_name" : "JWT Test",
#     "service_name" : "update JWT Test",
#     "user_cancel_initiator" : 100  
#     }'


#==============================================================================
#                                  Reports  

#Get reports 
@api_bp.route('/reports', methods = ['GET'])
#@login_required
def reports():
    # reports table on DB

   # report_id, appointment_id, status, date_report, feedback_professional, feeback_client
    
    # if not current_user.is_authenticated:
    #     flash('You must be logged in to view the reports list.', 'danger')
    #     return redirect(url_for('user_bp.login'))

    # def admin_only_route():
    #     if current_user.access_level != 1:
    #         return jsonify({'error': 'Admin access required'}), 403
    
    reports_list = []
    
    reports = db.select_many('salon_report')
    if reports is None:
        return jsonify({'Error: " not found! "'}) , 404
    else:
        for report_tuple in reports:
            reports_list.append({
                'report_id': report_tuple[0],
                'appointment_id': report_tuple[1],
                'status': report_tuple[2],
                'date_report': report_tuple[3],
                'feedback_professional': report_tuple[4],
                'feedback_client': report_tuple[5]
                
                }  )
    return jsonify( reports_list )

# curl -X GET http://localhost:5020/api/reports

#-----------------------------------------------------------------------------
#                                   Get Reports
@api_bp.route('/reports/<int:id>', methods=['GET'])
def get_report_by_id(id):
    report_tuple = db.select_one('salon_report',f'report_id = {id}')
    if report_tuple:
        return jsonify( {
                'report_id': report_tuple[0],
                'appointment_id': report_tuple[1],
                'status': report_tuple[2],
                'date_report': report_tuple[3],
                'feedback_professional': report_tuple[4],
                'feedback_client': report_tuple[5]
                })
    return jsonify({'Error' : f' report with id {id} not found!'})
#curl -X GET http://localhost:5020/api/reports/6

#-----------------------------------------------------------------------------

# Add report 
@api_bp.route('/reports', methods=['POST'])
@jwt_required()
def new_report():
    data = request.json
   
    required_fields = [
        "status", "date_report", "feedback_professional", "feedback_client"
    ]

    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400

    keys = ''' status, date_report, feedback_professional, feedback_client'''
    values = ( 
        data.get('status'),  
        data.get('date_report'),  
        data.get('feedback_professional'),
        data.get('feedback_client')
    )
    report_added = db.insert('salon_report', keys, values)
    if not report_added:
            return jsonify({'message' : ' internal server error'}), 500
    
    return jsonify({'message': 'report added successfully'}), 201
# to add a report through CURL
 
# curl -X POST http://localhost:5020/api/reports \
# -H "Content-Type: application/json" \
# -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc0NjczMDkwMCwianRpIjoiYTNjMWY1NjItYThmMC00ODdlLTk1OTItYmE4MWM3N2E1MGJlIiwidHlwZSI6ImFjY2VzcyIsInN1YiI6IjE4IiwibmJmIjoxNzQ2NzMwOTAwLCJjc3JmIjoiMGUxMTdiZGQtNmNhYy00ZWNkLTk5NmYtNTk5NDBkY2YzNWMwIiwiZXhwIjoxNzQ2NzMyNzAwLCJ1c2VybmFtZSI6ImhzYWZhcmkiLCJ1c2VyX3R5cGUiOiJzdXBlciJ9.jdYeZNq_zrlvB-J6I-ftqxZp323rLHCE9IRnTbY-Egg" \
# -d '{
#     "status" : "open", 
#     "date_report" : "2025-05-12", 
#     "feedback_professional": " JWTTTTTTTTTTT" , 
#     "feedback_client": "This client report is added through CURL and JWT"
#  }'


#-------------------------------------------------------------------------------------
# Delete report
@api_bp.route('/reports/delete/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_report(id):

    report = db.select_one('salon_report', f'report_id = {id}')
    if not report: 
        return jsonify( { 'message' : f' report with id: {id} not found to delete'}), 404        

    appointment_deleted = db.delete('salon_report', f'report_id = {id}')
    if not appointment_deleted:
            return jsonify({'message' : ' internal server/database error'}), 500

    return jsonify( {'message' : f' report with id {id} deleted successfully'} ), 200

# to delete report through CURl and JWT
# curl -X DELETE http://localhost:5020/api/reports/delete/7 \
#   -H "Authorization: Bearer "

#----------------------------------------------------------------------

# Update report
@api_bp.route('/reports/<int:id>', methods=['PUT'])
def update_reports(id):
    data = request.json
    if not data:
        return jsonify({'error': 'No update data provided'}), 400

    report = db.select_one('salon_report', f'report_id = {id}')
    if not report:
        return jsonify({'error': f'report with id {id} not found'}), 404

    updates = []
    for key, value in data.items():

        value_str = f"'{value}'" if isinstance(value, str) else str(value)
        updates.append(f"{key} = {value_str}")

    updates_str = ", ".join(updates)
    update_result = db.update('salon_report', updates_str, f"report_id = {id}")

    if not update_result:
        return jsonify({'message': 'Internal server error'}), 500

    return jsonify({'message': f'report {id} updated successfully'}), 200

# to update a single report info through CURL
# report_id, appointment_id, status, date_report, feedback_professional, feeback_client

# curl -X PUT http://localhost:5020/api/reports/8 \
# -H "Content-Type: application/json" \
# -H "Authorization: Bearer # -d '{
#     "appointment_id" : "10", 
#     "status" : "open", 
#     "date_report":  "2025-05-20", 
#     "feedback_professional" : "Updated by JWT authentication",
#     "feedback_client" :  " JWT "
#     }'
