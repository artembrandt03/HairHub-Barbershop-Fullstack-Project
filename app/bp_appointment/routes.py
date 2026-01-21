from flask import Blueprint, render_template, redirect, url_for, flash, abort, request
from flask_login import login_required, current_user
import pdb
from .forms import AppointmentForm, ModifyAppointmentForm
from models.data_classes import Appointment
from models.database import db
from . import appointment_bp
from app.extensions import cache
from datetime import date, datetime


# @appointment_bp.route('/new-appointment', methods=['GET', 'POST'])
# def new_appointment():
#     context = {'title': 'All appointments', 'main_heading':" New appointment "}
#     form = AppointmentForm()
#     # if current_user.is_authenticated:
#     #     form.client_id.data = current_user.id
#     #     form.client_name.data = current_user.name
    
#     return render_template('appointments.html', form=form, context = context)

    # timeout is in seconds
    # @cache.cached(timeout=10 , key_prefix = 'compute')
    # @cache.cached(timeout=10 )


    # @cache.memoize(timeout=10)

    # @cache.cached(timeout = DAY)
    # @cache.delete_memoized(posts)

MINUTE= 60
HOUR = 60*MINUTE
DAY = 24*HOUR
@appointment_bp.route('/appointments', methods=['GET', 'POST'])
#      cache
# @cache.cached(timeout = HOUR, query_string=True)
def list_appointments():
    context = {'title': 'Appointments', 'main_heading': "List of all appointments"}
    appointment_list = []

    status_filter = request.args.get('status', '').lower()
    professional_filter = request.args.get('professional', '').lower()
    client_filter = request.args.get('client', '').lower()
    sort_by = request.args.get('sort_by', 'date_appoint')
    order = request.args.get('order', 'asc')

    appointments = db.select_many('salon_appointment', 'TRUE')

    if appointments is None:
        flash("No appointments found.", "warning")
    else:
        for appointment_tuple in appointments:
            # Fixed: match DB column order exactly
            appointment = Appointment(
                appointment_tuple[0],  # appointment_id
                appointment_tuple[1],  # status
                appointment_tuple[2],  # approved
                appointment_tuple[3],  # date_appoint
                appointment_tuple[4],  # time_slot
                appointment_tuple[5],  # seat_number
                appointment_tuple[6],  # client_id
                appointment_tuple[7],  # professional_id
                appointment_tuple[8],  # client_name
                appointment_tuple[9],  # professional_name
                appointment_tuple[10], # service_name
                appointment_tuple[11]  # user_cancel_initiator
            )

            if status_filter and appointment.status.lower() != status_filter:
                continue
            if professional_filter and professional_filter not in appointment.professional_name.lower():
                continue
            if client_filter and client_filter not in appointment.client_name.lower():
                continue

            appointment_list.append(appointment)

        try:
            def sort_key(a):
                value = getattr(a, sort_by, None)
                
                if value is None or value == "0":
                    return date.min  # Push to top or bottom depending on order

                # Ensure strings representing dates are converted
                if isinstance(value, str):
                    try:
                        return datetime.strptime(value, "%Y-%m-%d").date()
                    except ValueError:
                        return value.lower()

                return value

            appointment_list.sort(key=sort_key, reverse=(order == 'desc'))
        except Exception as e:
            flash(f"Sorting failed: {e}", "warning")
            appointment_list.sort(key=lambda a: a.status.lower())

    total_appointment = len(appointment_list)

    return render_template('appointments.html',
                           appointments_list=appointment_list,
                           context=context,
                           total_appointments=total_appointment)


@appointment_bp.route('/appointment/<int:id>', methods=['GET'])
# @cache.cached(timeout = DAY)
def view_appointment(id):
    if not current_user.is_authenticated:
        flash("You need to be a registered member to view individual appointments.", "danger")
        return redirect(url_for('user_bp.login'))

    context ={'title': 'appointment', 'main_heading' : ' appointment profile page'}
    appointment_data = None
    appointment_tuple = db.select_one('salon_appointment', f'appointment_id={id}')

    if appointment_tuple is None:
        return abort(404, description =f' appointment {id} does not exist')
    try:
        appointment_data = Appointment(
            appointment_tuple[0],  # id
            appointment_tuple[1],  # status
            appointment_tuple[2],  # approved 
            appointment_tuple[3],  # date_appoint 
            appointment_tuple[4],  # time_slot
            appointment_tuple[5],  # seat_number
            appointment_tuple[6],  # client_id
            appointment_tuple[7],  # professional_id
            appointment_tuple[8],  # client_name
            appointment_tuple[9],  # professional_name
            appointment_tuple[10], # service_name
            appointment_tuple[11]  # user_cancel_initiator
        )
    except ValueError as error:
        flash( str(error), 'danger')
        return redirect(url_for('appointment_bp.list_appointments'))
    return render_template('appointment.html', appointment = appointment_data, context = context)



@appointment_bp.route('/new_appointment', methods=['GET', 'POST'])
@login_required
def new_appointment():
    form = AppointmentForm()

    # Dynamically populate choices based on user type
    if current_user.is_client():
        users = db.select_many('salon_user', "user_type = 'professional'")
    elif current_user.is_professional():
        users = db.select_many('salon_user', "user_type = 'client'")
    else:
        users = []
        flash("Your user type is not allowed to book appointments.", "error")

    form.professional.choices = [(str(u[4]), u[4]) for u in users]

    form.client_id.data = current_user.id
    form.client_name.data = current_user.user_name

    if form.validate_on_submit():
        other_party_username = form.professional.data
        other_user = db.select_one('salon_user', f"user_name='{other_party_username}'")

        if not other_user:
            flash('Selected user not found.', 'danger')
            return redirect(url_for('appointment_bp.new_appointment'))

        other_user_id = other_user[0]

        # Assign roles based on who is logged in
        if current_user.is_client():
            client_id = current_user.id
            client_name = current_user.user_name
            professional_id = other_user_id
            professional_name = other_party_username
        elif current_user.is_professional():
            professional_id = current_user.id
            professional_name = current_user.user_name
            client_id = other_user_id
            client_name = other_party_username
        else:
            flash("Invalid user role.", "error")
            return redirect(url_for('appointment_bp.new_appointment'))

        keys = '''status, approved, date_appoint, time_slot, seat_number, client_id,
                  professional_id, client_name, professional_name, service_name, user_cancel_initiator'''
        values = (
            form.status.data,
            0,
            form.date_appoint.data,
            form.time_slot.data,
            form.seat_number.data,
            client_id,
            professional_id,
            client_name,
            professional_name,
            form.service_name.data,
            0
        )

        # Check if the timeslot is available for professional and client
        # date = form.date_appoint.data
        # time_slot = form.time_slot.data

        # conflict_query = f"""
        #     date_appoint = '{date}' AND time_slot = '{time_slot}' AND (
        #         client_id = {client_id} OR professional_id = {professional_id}
        #     )
        # """
        # existing_appointments = db.select_many('salon_appointment', conflict_query)

        # if existing_appointments:
        #     flash('Either you or the professional already have an appointment at this time.', 'warning')
        #     return redirect(url_for('appointment_bp.new_appointment'))

        # else:

        insert_success = db.insert('salon_appointment', keys, values)
        if insert_success:
            flash('Appointment created successfully!', 'success')
            return redirect(url_for('appointment_bp.list_appointments'))
        else:
            flash('There was an error creating the appointment.', 'danger')

    return render_template('new_appointment.html', form=form, context={
        'title': 'New Appointment',
        'main_heading': 'Create a New Appointment'
    })

@appointment_bp.route('/my_appointments', methods=['GET'])
@login_required
def my_appointments():
    context = {
        'title': 'My Appointments',
        'main_heading': 'Appointments You’re Involved In'
    }

    appointment_list = []
    condition = f"client_id = {current_user.id} OR professional_id = {current_user.id}"
    appointments = db.select_many('salon_appointment', condition)

    relevant_appointment_ids = []
    for row in appointments:
        appointment = Appointment(
            row[0], row[1], row[2], row[3], row[4], row[5],
            row[6], row[7], row[8], row[9], row[10], row[11]
        )
        appointment_list.append(appointment)
        relevant_appointment_ids.append(appointment.appointment_id)

    # Fetch feedback from salon_report based on those appointment IDs
    if relevant_appointment_ids:
        ids_string = ','.join(map(str, relevant_appointment_ids))
        report_rows = db.select_many("salon_report", f"appointment_id IN ({ids_string})")
        feedbacks = [{
            "appointment_id": r[1],
            "feedback_client": r[5],
            "feedback_professional": r[4]
        } for r in report_rows]
    else:
        feedbacks = []

    return render_template('my_appointments.html',
                           appointments_list=appointment_list,
                           total_appointments=len(appointment_list),
                           feedbacks=feedbacks,
                           context=context)


@appointment_bp.route('/appointment/<int:id>/modify', methods=['GET', 'POST'])
@login_required
def modify_appointment(id):
    appointment_tuple = db.select_one('salon_appointment', f'appointment_id={id}')
    if not appointment_tuple:
        flash("Appointment not found.", "danger")
        return redirect(url_for('appointment_bp.my_appointments'))

    #Rebuild appointment object
    appointment = Appointment(
        appointment_tuple[0],  # id
        appointment_tuple[1],  # status
        appointment_tuple[2],  # approved
        appointment_tuple[3],  # date_appoint
        appointment_tuple[4],  # time_slot
        appointment_tuple[5],  # seat_number
        appointment_tuple[6],  # client_id
        appointment_tuple[7],  # professional_id
        appointment_tuple[8],  # client_name
        appointment_tuple[9],  # professional_name
        appointment_tuple[10], # service_name
        appointment_tuple[11]  # user_cancel_initiator
    )

    form = ModifyAppointmentForm()

    if form.validate_on_submit():
        updates = []
        if form.date_appoint.data:
            updates.append(f"date_appoint = '{form.date_appoint.data}'")
        if form.time_slot.data:
            updates.append(f"time_slot = '{form.time_slot.data}'")
        if form.seat_number.data:
            updates.append(f"seat_number = {form.seat_number.data}")
        if form.service_name.data:
            updates.append(f"service_name = '{form.service_name.data}'")

        if updates:
            update_str = ", ".join(updates)
            success = db.update("salon_appointment", update_str, f"appointment_id = {id}")
            if success:
                flash("Appointment updated successfully!", "success")
            else:
                flash("Failed to update appointment.", "danger")
        else:
            flash("No changes detected.", "warning")

        return redirect(url_for('appointment_bp.modify_appointment', id=id))
    
    report = db.select_one("salon_report", f"appointment_id = {id}")
    has_report = report is not None

    return render_template('modify_appointment.html', form=form, appointment=appointment, has_report=has_report, report=report)

@appointment_bp.route('/appointment/<int:id>/cancel', methods=['POST'])
@login_required
def cancel_appointment(id):
    success = db.update("salon_appointment", "status = 'cancelled', user_cancel_initiator = {}".format(current_user.id), f"appointment_id = {id}")
    if success:
        flash("Appointment cancelled.", "success")
    else:
        flash("Failed to cancel appointment.", "danger")
    return redirect(url_for('appointment_bp.modify_appointment', id=id))

@appointment_bp.route('/appointment/<int:id>/complete', methods=['POST'])
@login_required
def complete_appointment(id):
    success = db.update("salon_appointment", "status = 'closed'", f"appointment_id = {id}")
    if success:
        flash("Appointment marked as completed.", "success")
    else:
        flash("Failed to complete appointment.", "danger")
    return redirect(url_for('appointment_bp.modify_appointment', id=id))