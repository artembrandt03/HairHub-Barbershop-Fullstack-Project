from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.bp_admin import bp_admin
from models.data_classes import User, SalonLog
from models.data_classes import Appointment
from .forms import ManageUserForm, ManageReportForm, PromoteUserForm, DeleteAppointmentForm, EditAppointmentForm, CreateAppointmentForm, AdminCreateUserForm
from models.database import db
from models.data_classes import Report
from datetime import datetime
from werkzeug.security import generate_password_hash


@bp_admin.route('/dashboard')
@login_required
def dashboard():
    user_rows = db.select_many("salon_user")
    appoint_rows = db.select_many("salon_appointment")
    report_rows = db.select_many("salon_report")
    log_rows = SalonLog.get_all_logs()

    # Convert to objects
    users = [User.get_user_by_id(row[0]) for row in user_rows if row]
    appointments = [Appointment(*row) for row in appoint_rows]
    reports = [Report(*row) for row in report_rows]
    logs = [SalonLog(*row) for row in log_rows]


    return render_template("dashboard.html", users=users, appointments=appointments, reports=reports, logs=logs)


@bp_admin.route('/manage-user', methods=["GET", "POST"])
@login_required
def manage_user():
    form = ManageUserForm()
    create_form = AdminCreateUserForm()

    if create_form.submit.data and create_form.validate_on_submit():
        from werkzeug.security import generate_password_hash

        requested_type = create_form.user_type.data

        
        if requested_type in ['admin_user', 'admin_appoint', 'super'] and current_user.user_type != 'super':
            flash("You are not authorized to create admin users.", "danger")
            return redirect(url_for("bp_admin.manage_user"))

        # Hashes the password
        hashed_password = generate_password_hash(create_form.password.data.strip())

        # Default pay_rate and speciality
        if requested_type == 'professional':
            pay_rate = float(create_form.pay_rate.data) if create_form.pay_rate.data else 15.75
            speciality = create_form.speciality.data or 'Hair-dresser'
        elif requested_type == 'admin_user' or requested_type == 'admin_appoint' or requested_type == 'super':
            pay_rate = 0.0
            speciality = 'ADMIN'
        else:
            pay_rate = 0.0
            speciality = 'N/A'

        # Build new user data
        new_user = {
            "user_name": create_form.user_name.data.strip(),
            "email": create_form.email.data.strip(),
            "password": hashed_password,
            "user_type": requested_type,
            "age": int(create_form.age.data),
            "phone_number": create_form.phone_number.data or "514-123 4567",
            "address": create_form.address.data or "Montreal",
            "pay_rate": pay_rate,
            "speciality": speciality,
            "access_level": 1,
            "active": 1,
            "warning": 0
        }

        success = db.insert_dict("salon_user", new_user)
        if success:
            flash(f"User {new_user['user_name']} created successfully!", "success")
            SalonLog(admin_id=current_user.id, action=f"created user {new_user['user_name']}").save()
        else:
            flash("Failed to create user.", "danger")

        return redirect(url_for("bp_admin.dashboard"))

    
    if form.validate_on_submit():
        user_id = form.target_user_id.data
        action = form.action.data
        reason = form.reason.data

        if action == "delete":
            if db.select_column_value("salon_user", "user_id", f"user_id = {user_id}") is None:
                flash("User not found.", "error")
                return redirect(url_for("bp_admin.dashboard"))
            target_type = db.select_column_value("salon_user", "user_type", f"user_id = {user_id}")
            current_type = current_user.user_type

            if target_type in ["admin_user", "admin_appoint"]:
                if current_type != "super":
                    flash("Only a super user can delete admin users.", "error")
                    return redirect(url_for("bp_admin.dashboard"))

            if target_type == "super":
                flash("You cannot  super user.", "error")
                return redirect(url_for("bp_admin.dashboard"))

                flash("Cannot delete admin or super user.", "error")
                return redirect(url_for("bp_admin.dashboard"))
            # Delete any appointments where the user is a client or professional
            db.delete("salon_appointment", f"client_id = {user_id}")
            db.delete("salon_appointment", f"professional_id = {user_id}")
            # Now it's safe to delete the user
            db.delete("salon_user", f"user_id = {user_id}")

        elif action == "block":
            if db.select_column_value("salon_user", "user_id", f"user_id = {user_id}") is None:
                flash("User not found.", "error")
                return redirect(url_for("bp_admin.dashboard"))
            target_type = db.select_column_value("salon_user", "user_type", f"user_id = {user_id}")
            current_type = current_user.user_type

            if target_type in ["admin_user", "admin_appoint"]:
                if current_type != "super":
                    flash("YOU CANNOT BLOCK OTHER ADMIN USERS.", "error")
                    return redirect(url_for("bp_admin.dashboard"))

            if target_type == "super":
                flash("YOU CANNOT DELETE THE SUPER USER.", "error")
                return redirect(url_for("bp_admin.dashboard"))
            if db.select_column_value("salon_user", "active", f"user_id = {user_id}") == 0:
                flash("User is already blocked please unblock", "error")
                return redirect(url_for("bp_admin.dashboard"))
            db.update("salon_user", "active = 0", f"user_id = {user_id}")
            db.update("salon_user", "warning = 0", f"user_id = {user_id}")
        elif action == "unblock":
            if db.select_column_value("salon_user", "user_id", f"user_id = {user_id}") is None:
                flash("User not found.", "error")
                return redirect(url_for("bp_admin.dashboard"))
            target_type = db.select_column_value("salon_user", "user_type", f"user_id = {user_id}")
            current_type = current_user.user_type

            if target_type in ["admin_user", "admin_appoint"]:
                if current_type != "super":
                    flash("YOU CANNOT CANNOT UNBLOCK ADMIN USERS", "error")
                    return redirect(url_for("bp_admin.dashboard"))

            if target_type == "super":
                flash("YOU CANNOT UNBLOCK THE SUPER USER", "error")
                return redirect(url_for("bp_admin.dashboard"))
            if db.select_column_value("salon_user", "active", f"user_id = {user_id}") == 1:
                flash("User is already unblocked", "error")
                return redirect(url_for("bp_admin.dashboard"))
            db.update("salon_user", "active = 1", f"user_id = {user_id}")
            db.update("salon_user", "warning = 0", f"user_id = {user_id}")
        elif action == "warn":
            if db.select_column_value("salon_user", "user_id", f"user_id = {user_id}") is None:
                flash("User not found.", "error")
                return redirect(url_for("bp_admin.dashboard"))
            target_type = db.select_column_value("salon_user", "user_type", f"user_id = {user_id}")
            current_type = current_user.user_type

            if target_type in ["admin_user", "admin_appoint"]:
                if current_type != "super":
                    flash("YOU CANNOT WARN OTHER ADMINS.", "error")
                    return redirect(url_for("bp_admin.dashboard"))

            if target_type == "super":
                flash("YOU CANNOT WARN THE SUPER USER", "error")
                return redirect(url_for("bp_admin.dashboard"))
            warning_count = db.select_column_value("salon_user", "warning", f"user_id = {user_id}")
            if warning_count == 2:
                flash("User is already blocked, please unblock first", "error")
                return redirect(url_for("bp_admin.dashboard"))
            db.update("salon_user", "warning = warning + 1", f"user_id = {user_id}")
            warning_count = db.select_column_value("salon_user", "warning", f"user_id = {user_id}")
            if warning_count == 2:
                db.update("salon_user", "active = 0", f"user_id = {user_id}")
                flash("User is now blocked due to 2 warnings", "error")
                SalonLog(admin_id=current_user.id, action=f"{action} - {reason} - performed on {user_id}").save()
                return redirect(url_for("bp_admin.dashboard"))
        # Log action
        SalonLog(admin_id=current_user.id, action=f"{action} - {reason} - performed on {user_id}").save()
        flash(f"Action '{action}' executed on user ID {user_id}", "success")
        return redirect(url_for("bp_admin.dashboard"))
    return render_template("manage_user.html", form=form, create_form=create_form)





@bp_admin.route('/manage-report', methods=["GET", "POST"])
@login_required
def manage_report():
    form = ManageReportForm()

    
    reports = db.select_many("salon_report")

    if form.validate_on_submit():
        rid = form.report_id.data
        action = form.action.data
        feedback = form.feedback.data.strip() if form.feedback.data else ""

        report = db.select_one("salon_report", f"report_id = {rid}")
        if not report:
            flash("Report not found.", "danger")
            return redirect(url_for("bp_admin.dashboard"))

        if action == "delete":
            db.delete("salon_report", f"report_id = {rid}")
            SalonLog(admin_id=current_user.id, action=f"deleted report {rid}").save()
            flash(f"Report {rid} deleted.", "success")

        elif action in ["edit_client", "edit_professional"]:
            if not feedback:
                flash("Feedback content cannot be empty.", "warning")
                return redirect(url_for("bp_admin.manage_report"))

            field = "feedback_client" if action == "edit_client" else "feedback_professional"
            db.update_dict("salon_report", {
                field: feedback,
                "date_report": datetime.now()
            }, f"report_id = {rid}")
            SalonLog(admin_id=current_user.id, action=f"edited {field} for report {rid}").save()
            flash(f"{field.replace('_', ' ').capitalize()} updated for report {rid}.", "success")

        return redirect(url_for("bp_admin.dashboard"))

    return render_template("manage_report.html", form=form, reports=reports)





@bp_admin.route('/promote-user', methods=["GET", "POST"])
@login_required
def promote_user():
    form = PromoteUserForm()
    if form.validate_on_submit():
        user_id = form.target_user_id.data
        new_role = form.new_role.data
        reason = form.reason.data

        if db.select_column_value("salon_user", "user_id", f"user_id = {user_id}") is None:
            flash("User not found.", "error")
            return redirect(url_for("bp_admin.dashboard"))

        db.update("salon_user", f"user_type = '{new_role}'", f"user_id = {user_id}")
        db.insert_log(current_user.id, f"User {user_id} was promoted to {new_role} - {reason}")
        flash(f"User {user_id} promoted to {new_role}", "success")
        return redirect(url_for("bp_admin.dashboard"))

    return render_template("promote_user.html", form=form) 

@bp_admin.route('/delete-appointment', methods=["GET", "POST"])
@login_required
def delete_appointment():
    form = DeleteAppointmentForm()
    if form.validate_on_submit():
        aid = form.appointment_id.data
        if db.select_column_value("salon_appointment", "appointment_id", f"appointment_id = {aid}") is None:
            flash("Appointment not found.", "error")
            return redirect(url_for("bp_admin.dashboard"))
        success = db.delete("salon_appointment", f"appointment_id = {aid}")
        if success:
            flash("Appointment deleted successfully.", "success")
            SalonLog(admin_id=current_user.id, action=f"deleted appointment {aid}").save()
        else:
            flash("Failed to delete appointment.", "error")
        return redirect(url_for("bp_admin.dashboard"))

    return render_template("delete_appointment.html", form=form) 


@bp_admin.route('/admin/delete-report/<int:report_id>')
@login_required
def delete_report(report_id):
    if current_user.user_type not in ['admin_appoint', 'super']:
        flash("Unauthorized.", "error")
        return redirect(url_for("bp_admin.dashboard"))

    success = db.delete("salon_report", f"report_id = {report_id}")
    flash("Report deleted." if success else "Failed to delete report.", "success" if success else "error")
    return redirect(url_for("bp_admin.dashboard"))

@bp_admin.route('/manage_appointments', methods=["GET", "POST"])
@login_required
def manage_appointments():
    edit_form = EditAppointmentForm()
    delete_form = DeleteAppointmentForm()
    create_form = CreateAppointmentForm()

    
    if create_form.submit_create.data and create_form.validate_on_submit():
        client_id = create_form.client_id.data
        professional_id = create_form.professional_id.data
        date = create_form.date_appoint.data
        time = create_form.time_slot.data

        # Validate existence of client and professional
        if db.select_one("salon_user", f"user_id = {client_id}") is None:
            flash("Client ID does not exist.", "danger")
            return redirect(url_for("bp_admin.manage_appointments"))

        if db.select_one("salon_user", f"user_id = {professional_id}") is None:
            flash("Professional ID does not exist.", "danger")
            return redirect(url_for("bp_admin.manage_appointments"))

        # Check for scheduling conflict (same date/time for client or professional)
        conflict = db.select_one("salon_appointment", f"""
            date_appoint = '{date}' AND time_slot = '{time}' AND (
                client_id = {client_id} OR professional_id = {professional_id}
            )
        """)
        if conflict:
            flash("Either the client or professional already has an appointment at that time.", "danger")
            return redirect(url_for("bp_admin.manage_appointments"))

        data = {
            "status": create_form.status.data,
            "approved": 0,
            "date_appoint": date,
            "time_slot": time,
            "seat_number": int(create_form.seat_number.data),
            "client_id": client_id,
            "professional_id": professional_id,
            "client_name": create_form.client_name.data.strip(),
            "professional_name": create_form.professional_name.data.strip(),
            "service_name": create_form.service_name.data,
            "user_cancel_initiator": 0
        }

        success = db.insert_dict("salon_appointment", data)
        if success:
            flash("Appointment created successfully.", "success")
            SalonLog(admin_id=current_user.id, action=f"created appointment for client {data['client_name']}").save()
        else:
            flash("Failed to create appointment.", "error")
        return redirect(url_for("bp_admin.dashboard"))

    
    if edit_form.submit_edit.data and edit_form.validate_on_submit():
        aid = edit_form.appointment_id.data
        date = edit_form.date_appoint.data
        time = edit_form.time_slot.data

        existing = db.select_one("salon_appointment", f"appointment_id = {aid}")
        if not existing:
            flash("Appointment not found.", "danger")
            return redirect(url_for("bp_admin.dashboard"))

        if existing[1] == 'closed':
            flash("Cannot edit a closed appointment.", "danger")
            return redirect(url_for("bp_admin.dashboard"))

        # Extract original client/professional
        client_id = existing[6]
        professional_id = existing[7]

        # Check for time conflict with other appointments
        conflict = db.select_one("salon_appointment", f"""
            appointment_id != {aid} AND
            date_appoint = '{date}' AND time_slot = '{time}' AND (
                client_id = {client_id} OR professional_id = {professional_id}
            )
        """)
        if conflict:
            flash("Client or professional already has another appointment at that time.", "danger")
            return redirect(url_for("bp_admin.manage_appointments"))

        updates = {
            "status": edit_form.status.data,
            "date_appoint": date,
            "time_slot": time,
            "seat_number": edit_form.seat_number.data,
            "service_name": edit_form.service_name.data
        }
        update_clause = ', '.join(f"{k} = '{v}'" for k, v in updates.items())
        success = db.update("salon_appointment", update_clause, f"appointment_id = {aid}")
        SalonLog(admin_id=current_user.id, action=f"edited appointment {aid}").save()
        flash("Appointment updated successfully." if success else "Failed to update appointment.", "success" if success else "danger")
        return redirect(url_for("bp_admin.dashboard"))

    
    if delete_form.submit_delete.data and delete_form.validate_on_submit():
        aid = delete_form.appointment_id.data
        if db.select_one("salon_appointment", f"appointment_id = {aid}") is None:
            flash("Appointment not found.", "danger")
        else:
            success = db.delete("salon_appointment", f"appointment_id = {aid}")
            if success:
                flash("Appointment deleted successfully.", "success")
                SalonLog(admin_id=current_user.id, action=f"deleted appointment {aid}").save()
            else:
                flash("Failed to delete appointment.", "danger")
        return redirect(url_for("bp_admin.dashboard"))

    return render_template("manage_appointments.html",
                           edit_form=edit_form,
                           delete_form=delete_form,
                           create_form=create_form)













