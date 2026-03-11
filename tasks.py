#Importing libraries and modules
import csv
import os
from celery import shared_task
from models import Application,Student,Company,Drive,User
from flask_mail import Message
from datetime import date, timedelta
from extensions import mail

#Export Application History CSV for Students
@shared_task
def export_student_csv(student_id, file_path):
    student = Student.query.get(student_id)
    if not student:
        raise ValueError(f"Student ID {student_id} not found! Check database connection.")
    applications = Application.query.filter_by(student_id=student_id).all()
    with open(file_path, mode='w', newline='') as file:
        writer=csv.writer(file)
        writer.writerow(['Student ID', 'Company Name', 'Drive Title', 'Application Status'])
        for app in applications:
            writer.writerow([
                student.id,
                app.drive.company.name,
                app.drive.title,
                app.status
            ])
    return f"Student CSV successfully generated at {file_path}"

#Export Application History CSV for Companies
@shared_task
def export_company_csv(company_id, file_path):
    company = Company.query.get(company_id)
    if not company:
        raise ValueError(f"Company ID {company_id} not found!")
    drives = Drive.query.filter_by(company_id=company_id).all()
    drive_ids=[d.id for d in drives]
    applications=Application.query.filter(Application.job_id.in_(drive_ids)).all()
    with open(file_path, mode='w', newline='') as file:
        writer=csv.writer(file)
        writer.writerow(['Drive Title', 'Student Name', 'Student Email', 'Status', 'Date Applied'])
        for app in applications:
            writer.writerow([
                app.drive.title,
                app.student.user.name,
                app.student.user.email,
                app.status,
                app.date_applied
            ])
    return f"Company CSV successfully generated at {file_path}"

#Daily Reminder for Drive Deadlines and Interviews
@shared_task
def send_daily_reminders():
    today=date.today()
    active_drives=Drive.query.filter(Drive.deadline >= today, Drive.status == 'approved').all()
    all_students=Student.query.all()
    for drive in active_drives:
        applied_student_ids=[a.student_id for a in drive.all_applications]
        for student in all_students:
            if student.id not in applied_student_ids and student.cgpa >= drive.cgpa_requirement:
                msg=Message(f"Reminder: {drive.title} Deadline", recipients=[student.user.email])
                msg.body=f"Hi {student.user.name},\n\nThe drive for {drive.title} at {drive.company.name} is open! The deadline is {drive.deadline}. Apply now before it closes!"
                try:
                    mail.send(msg)
                except Exception as e:
                    print(f"Error sending to {student.user.email}: {e}")
    upcoming_interviews=Application.query.filter(
        Application.status == 'interview',
        Application.interview_schedule >= today
    ).all()
    for app in upcoming_interviews:
        student_user=app.student.user
        msg=Message("Your Upcoming Interview Reminder", recipients=[student_user.email])
        msg.body=f"Hi {student_user.name},\n\nThis is a daily reminder for your interview for the position of {app.drive.title} at {app.drive.company.name}.\nScheduled Date: {app.interview_schedule}\n\nGood luck!"
        try:
            mail.send(msg)
        except Exception as e:
            print(f"Error sending interview reminder to {student_user.email}: {e}")

#Monthly Report for Admin
@shared_task
def send_monthly_report():
    total_drives=Drive.query.count()
    total_apps=Application.query.count()
    total_placed=Application.query.filter_by(status='placed').count()
    admin = User.query.filter_by(role='admin').first()
    if admin:
        msg=Message("Monthly Placement Performance Report", recipients=[admin.email])
        msg.html=f"""
        <h1>University Placement Report</h1>
        <p><strong>Month:</strong> {date.today().strftime('%B %Y')}</p>
        <ul>
            <li>Total Drives Conducted: {total_drives}</li>
            <li>Total Applications Processed: {total_apps}</li>
            <li>Students Successfully Placed: {total_placed}</li>
        </ul>
        """
        mail.send(msg)

