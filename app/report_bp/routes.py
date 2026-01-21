from flask import Blueprint, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from models.database import db  
from . import report_bp

@report_bp.route("/report/create/<int:appointment_id>", methods=["POST"])
@login_required
def create_report(appointment_id):
    appointment = db.select_one("salon_appointment", f"appointment_id = {appointment_id}")
    if not appointment:
        flash("Appointment not found.", "danger")
        return redirect(url_for("appointment_bp.my_appointments"))

    #client or professional
    if current_user.id not in [appointment[6], appointment[7]]:  
        flash("You are not authorized to create a report for this appointment.", "danger")
        return redirect(url_for("appointment_bp.my_appointments"))

    if appointment[1].strip().lower() not in ["closed", "cancelled"]:
        flash("You can only submit a report for a closed or cancelled appointment.", "warning")
        return redirect(url_for("appointment_bp.my_appointments"))

    feedback = request.form.get("feedback", "").strip()
    if not feedback:
        flash("Feedback cannot be empty.", "danger")
        return redirect(url_for("appointment_bp.modify_appointment", id=appointment_id))

    existing = db.select_one("salon_report", f"appointment_id = {appointment_id}")

    # If a report already exists, allow other party to add their side
    if existing:
        report_id = existing[0]
        data = {"date_report": datetime.now()}

        if current_user.user_type == "client":
            if existing[5]:  # feedback_client already filled
                flash("You have already submitted your feedback.", "warning")
                return redirect(url_for("appointment_bp.modify_appointment", id=appointment_id))
            data["feedback_client"] = feedback
        else:  # professional
            if existing[4]:  # feedback_professional already filled
                flash("You have already submitted your feedback.", "warning")
                return redirect(url_for("appointment_bp.modify_appointment", id=appointment_id))
            data["feedback_professional"] = feedback

        db.update_dict("salon_report", data, f"report_id = {report_id}")
        flash("Feedback added successfully.", "success")
        return redirect(url_for("appointment_bp.modify_appointment", id=appointment_id))

    # No report exists, create a new one with correct field
    data = {
        "appointment_id": appointment_id,
        "status": "done",
        "date_report": datetime.now()
    }

    if current_user.user_type == "client":
        data["feedback_client"] = feedback
    else:
        data["feedback_professional"] = feedback

    db.insert_dict("salon_report", data)
    flash("Report submitted successfully!", "success")
    return redirect(url_for("appointment_bp.modify_appointment", id=appointment_id))


@report_bp.route("/report/modify/<int:report_id>", methods=["POST"])
@login_required
def modify_report(report_id):
    report = db.select_one("salon_report", f"report_id = {report_id}")
    if not report:
        flash("Report not found.", "danger")
        return redirect(url_for("appointment_bp.my_appointments"))

    appointment_id = report[1]
    appointment = db.select_one("salon_appointment", f"appointment_id = {appointment_id}")
    if not appointment or current_user.id not in [appointment[6], appointment[7]]:
        flash("You are not authorized to edit this report.", "danger")
        return redirect(url_for("appointment_bp.my_appointments"))

    feedback = request.form.get("feedback", "").strip()
    if not feedback:
        flash("Feedback cannot be empty.", "danger")
        return redirect(url_for("appointment_bp.modify_appointment", id=appointment_id))

    data = {
        "date_report": datetime.now()
    }

    if current_user.user_type == "client":
        data["feedback_client"] = feedback
    else:
        data["feedback_professional"] = feedback

    success = db.update_dict("salon_report", data, f"report_id = {report_id}")
    if success:
        flash("Report updated successfully!", "success")
    else:
        flash("Failed to update report.", "danger")

    return redirect(url_for("appointment_bp.modify_appointment", id=appointment_id))


