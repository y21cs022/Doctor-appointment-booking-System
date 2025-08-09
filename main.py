import datetime
import os.path
import re
from datetime import timedelta
from time import strptime

import pymongo
from bson import ObjectId
from dns.e164 import query
from flask import Flask,request,render_template,redirect,session
app=Flask(__name__)
conn=pymongo.MongoClient("mongodb://localhost:27017")
my_database=conn["adb88"]
patients_collection=my_database["patients"]
doctors_collection=my_database["doctors"]
doctor_timings_collection=my_database["doctor_timings"]
payments_collection=my_database["payments"]
slots_collection=my_database["slots"]
prescriptions_collection=my_database["prescription"]
appointments_collection=my_database["appointments"]
medical_store_collection=my_database["medical_store"]

os_path=os.path.dirname(os.path.abspath(__file__))
files_path=os_path + "/static/files"

app.secret_key="mahi"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/admin_login")
def admin_login():
    return render_template("admin_login.html")

@app.route("/admin_login_action",methods=['post'])
def admin_login_action():
    username=request.form.get("username")
    password=request.form.get("password")
    if username=="admin" and password=="123":
        session['role']="admin"
        return redirect("/admin_home")
    else:
        return render_template("amessage.html",message="invalid login")

@app.route("/admin_home")
def admin_home():
    return render_template("admin_home.html")

@app.route("/doctors_login")
def doctors_login():
    return render_template("doctors_login.html")

@app.route("/doctors_login_action",methods=['post'])
def doctors_login_action():
    email=request.form.get("email")
    password = request.form.get("password")
    query={"email":email,"password":password}
    count=doctors_collection.count_documents(query)
    if count>0:
        doctor=doctors_collection.find_one(query)
        if doctor['status']=='authorized':
            session['doctor_id']=str(doctor['_id'])
            session['role']='doctor'
            return redirect("/doctor_home")
        else:
            return render_template("dmessage.html",message="you are unauthorized")
    else:
        return render_template("dmessage.html",message="invalid login")

@app.route("/doctors_registration")
def doctors_registration():
    return render_template("doctors_registration.html")

@app.route("/doctors_registration_action",methods=['post'])
def doctors_registration_action():
    first_name=request.form.get("first_name")
    last_name = request.form.get("last_name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    password = request.form.get("password")
    address = request.form.get("address")
    experience = request.form.get("experience")
    specialization = request.form.get("specialization")
    status = request.form.get("status")
    medical_degree=request.files.get("medical_degree")

    path=files_path +"/"+ medical_degree.filename
    medical_degree.save(path)

    query={"email":email}
    count = doctors_collection.count_documents(query)
    if count>0:
        return render_template("dmessage.html",message="duplicate email address")
    query={"phone":phone}
    count = doctors_collection.count_documents(query)
    if count>0:
        return render_template("dmessage.html",message="duplicate number ")
    query={"first_name":first_name,"last_name":last_name,"email":email,"phone":phone,"password":password,"address":address,"experience":experience,"specialization":specialization,"status":"unauthorized","medical_degree":medical_degree.filename}
    doctors_collection.insert_one(query)
    return render_template("dmessage.html",message="registration successfully")

@app.route("/doctor_home")
def doctor_home():
    return render_template("doctor_home.html")

@app.route("/patient_login")
def patient_login():
    return render_template("patient_login.html")

@app.route("/patient_login_action",methods=['post'])
def patient_login_action():
    email=request.form.get("email")
    password =request.form.get("password")
    query={"email":email,"password":password}
    count=patients_collection.count_documents(query)
    if count>0:
        patient=patients_collection.find_one(query)
        session['patient_id']=str(patient['_id'])
        session['role']='patient'
        return redirect("/patient_home")
    else:
        return render_template("pmessage.html",message="invalid login")

@app.route("/patient_registration")
def patient_registration():
     return render_template("patient_registration.html")

@app.route("/patient_registration_action", methods=['post'])
def patient_registration_action():
    first_name=request.form.get("first_name")
    last_name=request.form.get("last_name")
    email=request.form.get("email")
    phone=request.form.get("phone")
    password=request.form.get("password")
    age=request.form.get("age")
    gender=request.form.get("gender")
    states=request.form.get("states")
    city=request.form.get("city")
    zipcode=request.form.get("zipcode")

    query = {"email": email}
    count = patients_collection.count_documents(query)
    if count > 0:
        return render_template("pmessage.html", message="duplicate email address")
    query={"phone":phone}
    count = patients_collection.count_documents(query)
    if count > 0:
        return render_template("pmessage.html", message="duplicate number ")
    query = {"first_name":first_name, "last_name":last_name, "email":email, "phone":phone,"password":password,"age":age, "gender":gender, "states":states, "city":city, "zipcode":zipcode}
    patients_collection.insert_one(query)
    return render_template("pmessage.html", message="registration successfully")


@app.route("/patient_home")
def patient_home():
    return render_template("patient_home.html")

@app.route("/medical_store_login")
def medical_store_login():
    return render_template("/medical_store_login.html")

@app.route("/medical_store_login_action",methods=['post'])
def medical_store_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    query={"email":email,"password":password}
    count=medical_store_collection.count_documents(query)
    if count>0:
        medical_store=medical_store_collection.find_one(query)
        session['medical_store_id'] = str(medical_store['_id'])
        session['role']='medical_store'
        return redirect("/medical_store_home")
    else:
        return render_template("/mmessage.html",message="invalid login")

@app.route("/medical_store_home")
def medical_store_home():
    return render_template("medical_store_home.html")

@app.route("/view_doctors")
def view_doctors():
    query={}
    doctors=doctors_collection.find(query)
    doctors=list(doctors)
    return render_template("view_doctors.html",doctors=doctors)

@app.route("/authorized")
def authorized():
    doctor_id=request.args.get("doctor_id")
    query={"_id":ObjectId(doctor_id)}
    query2={"$set":{"status":"authorized"}}
    doctors_collection.update_one(query,query2)
    return redirect("/view_doctors")

@app.route("/unauthorized")
def unauthorized():
    doctor_id=request.args.get("doctor_id")
    query={"_id": ObjectId(doctor_id)}
    query2={"$set":{"status":"unauthorized"}}
    doctors_collection.update_one(query,query2)
    return redirect("/view_doctors")

@app.route("/add_medical_store")
def add_medical_store():
    return render_template("add_medical_store.html")


@app.route("/add_medical_store-action",methods=['post'])
def add_medical_store_action():
    name=request.form.get('name')
    email=request.form.get('email')
    phone=request.form.get('phone')
    password=request.form.get('password')
    address=request.form.get('address')
    query={"name":name,"email":email,"phone":phone,"password":password,"address":address}
    medical_store_collection.insert_one(query)
    return render_template("mmessage.html",message="medical store add successfully")


@app.route("/view_medical_stores")
def view_medical_stores():
    query={}
    medical_stores=medical_store_collection.find(query)
    medical_stores=list(medical_stores)
    return render_template("view_medical_stores.html",medical_stores=medical_stores)

@app.route("/doctor_timings")
def doctor_timings():
    message=request.args.get("message")
    query={"doctor_id":ObjectId(session['doctor_id'])}
    doctors_timings=doctor_timings_collection.find(query)
    doctors_timings=list(doctors_timings)
    return  render_template("doctor_timings.html",message=message,doctors_timings=doctors_timings)

@app.route("/doctor_timings_action",methods=['post'])
def doctor_timings_action():
    doctor_id=session['doctor_id']
    day=request.form.get("day")
    from_time = request.form.get("from_time")
    from_time2 = datetime.datetime.strptime(from_time,"%H:%M")
    to_time = request.form.get("to_time")
    to_time2 = datetime.datetime.strptime(to_time,"%H:%M")
    consultancy_fee=request.form.get("consultancy_fee")
    if from_time >=to_time:
        return redirect("/doctor_timings?message=invalid from time and to time")
    query={"doctor_id":ObjectId(doctor_id),"day":day}
    count=doctor_timings_collection.count_documents(query)
    if count>0:
        query={"doctor_id":ObjectId(doctor_id),"day":day}
        query2={"$set":{"from_time":from_time2,"to_time":to_time2,"consultancy_fee":consultancy_fee}}
        doctor_timings_collection.update_one(query,query2)
        query={"doctor_id":ObjectId(doctor_id),"day":day}
        doctor_timing=doctor_timings_collection.find_one(query)
        doctor_timing_id=doctor_timing["_id"]
        query={"doctor_timing_id":doctor_timing_id}
        slots_collection.delete_many(query)
        slot_number = 1
        while to_time2 > from_time2:
            slot_from_time = from_time2
            from_time2= from_time2 + datetime.timedelta(minutes=30)
            slot_to_time=from_time2
            query = {"slot_number": slot_number, "slot_from_time": slot_from_time, "slot_to_time": slot_to_time,"doctor_timing_id": doctor_timing_id}
            slots_collection.insert_one(query)
            slot_number = slot_number + 1
        return redirect("/doctor_timings")
    else:
        result = doctor_timings_collection.insert_one({"status":"available","day":day,"from_time":from_time2,"to_time":to_time2,"consultancy_fee":consultancy_fee,"doctor_id":ObjectId(doctor_id)})
        doctor_timing_id = result.inserted_id
        slot_number=1
        while to_time2 > from_time2:
            slot_from_time = from_time2
            from_time2 = from_time2 + datetime.timedelta(minutes=30)
            slot_to_time = from_time2
            query={"slot_number":slot_number,"slot_from_time":slot_from_time,"slot_to_time":slot_to_time,"doctor_timing_id":doctor_timing_id}
            slots_collection.insert_one(query)
            slot_number=slot_number+1
        return redirect("/doctor_timings?message=add timings successfully")

@app.route("/delete_timings")
def delete_timings():
    doctor_timing_id=request.args.get("doctor_timing_id")
    query={"_id":ObjectId(doctor_timing_id)}
    doctor_timings_collection.delete_one(query)
    return redirect("/doctor_timings")

@app.route("/slots")
def slots():
    week_days=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
    appointment_date=request.args.get("appointment_date")
    doctor_timing_id = request.args.get("doctor_timing_id")
    day=request.args.get("day")
    if appointment_date == None:
        today=datetime.datetime.now()
        current_day=today.strftime("%A")
        current_index=week_days.index(current_day)
        selected_index=week_days.index(day)
        if current_index==selected_index:
            appointment_date=today.strftime("%Y-%m-%d")
        elif current_index < selected_index:
            diff_index=selected_index-current_index
            today=today+datetime.timedelta(diff_index)
            appointment_date = today.strftime("%Y-%m-%d")
        elif current_index > selected_index:
            diff_index=current_index-selected_index
            today=today+datetime.timedelta(diff_index)
            today=today+datetime.timedelta(days=+7)
            appointment_date=today.strftime("%Y-%m-%d")

        query={"doctor_timing_id":ObjectId(doctor_timing_id)}
        slots=slots_collection.find(query)
        slots=list(slots)
        query={"_id":ObjectId(doctor_timing_id)}
        doctor_timing=doctor_timings_collection.find_one(query)
    else:
         appointment_date2=datetime.datetime.strptime(appointment_date,"%Y-%m-%d")
         day=appointment_date2.strftime("%A")
         doctor_id=session['doctor_id']
         query={"day":day,"doctor_id":ObjectId(doctor_id)}
         doctor_timing=doctor_timings_collection.find_one(query)
         if doctor_timing == None:
             return render_template("dmessage.html",message="slots are not available on this day")
         query={"doctor_timing_id":doctor_timing['_id']}
         slots=slots_collection.find(query)
    query={"_id":doctor_timing['doctor_id']}
    doctor=doctors_collection.find_one(query)
    return render_template("slots.html",slots=slots,doctor_timing=doctor_timing,doctor=doctor,appointment_date=appointment_date,doctor_timing_id=doctor_timing_id,day=day)

@app.route("/find_doctors")
def find_doctors():
    specialization = request.args.get("specialization")
    searchKeyword = request.args.get('searchKeyword')
    specializations=doctors_collection.find({})
    specializations=list(specializations)
    query = {}


    if searchKeyword==None:
        searchKeyword=""
    if specialization==None:
        specialization=""
    if searchKeyword =="" and specialization =="":
        query={}
    elif searchKeyword!="" and specialization =="":
        keyword = re.compile(".*" + str(searchKeyword) + ".*", re.IGNORECASE)
        query = {"$or":[{"first_name":keyword},{"phone":keyword},{"last_name":keyword}]}
    elif searchKeyword=="" and specialization!="":
        query = {"specialization":specialization}
    doctors  = doctors_collection.find(query)
    return render_template("find_doctors.html",specializations=specializations,doctors=doctors)

@app.route("/book_appointment")
def book_appointment():
    doctor_id=request.args.get("doctor_id")
    appointment_date=request.args.get("appointment_date")
    if appointment_date == None:
        appointment_date=datetime.datetime.now()
    else:
        appointment_date=datetime.datetime.strptime(appointment_date,"%Y-%m-%d")

    day= appointment_date.strftime("%A")
    query={"doctor_id":ObjectId(doctor_id),"day":day}
    doctor_timing=doctor_timings_collection.find_one(query)
    if doctor_timing==None:

        doctor = doctors_collection.find_one({"_id": ObjectId(doctor_id)})
        appointment_date = appointment_date.strftime("%Y-%m-%d")
        return render_template("book_appointment.html", slots=[], doctor=doctor, doctor_timing=None,appointment_date=appointment_date, doctor_id=doctor_id,day=day)
    else:
        query={"doctor_timing_id":doctor_timing['_id']}
        slots=slots_collection.find(query)
        slots=list(slots)
        doctor = doctors_collection.find_one({"_id":ObjectId(doctor_id)})
        appointment_date = appointment_date.strftime("%Y-%m-%d")
        return render_template("book_appointment.html",slots=slots,doctor=doctor,doctor_timing=doctor_timing,appointment_date=appointment_date, doctor_id=doctor_id,is_slot_available=is_slot_available)

@app.route("/book_appointment_2")
def book_appointment_2():
    appointment_date = request.args.get("appointment_date")
    slot_id=request.args.get("slot_id")
    consultancy_fee=request.args.get("consultancy_fee")
    query={"_id":ObjectId(slot_id)}
    slot=slots_collection.find_one(query)
    query={"_id":slot['doctor_timing_id']}
    doctor_timing=doctor_timings_collection.find_one(query)
    query={"_id":doctor_timing['doctor_id']}
    doctor=doctors_collection.find_one(query)
    return render_template("book_appointment_2.html",slot=slot,doctor_timing=doctor_timing,doctor=doctor,appointment_date=appointment_date)

@app.route("/book_appointment_3",methods=['post'])
def book_appointment_3():
    appointment_date = request.form.get("appointment_date").replace("T" ," ")
    appointment_date2=datetime.datetime.strptime(appointment_date,"%Y-%m-%d")
    slot_id=request.form.get("slot_id")
    consultancy_fee=request.form.get("consultancy_fee")
    description=request.form.get("description")
    card_type=request.form.get("card_type")
    card_number=request.form.get("card_number")
    holder_name = request.form.get("holder_name")
    expire_date = request.form.get("expire_date")
    cvv = request.form.get("cvv")
    date_of_payment=datetime.datetime.now()
    patient_id=session['patient_id']
    query={"slot_id":ObjectId(slot_id),"patient_id":ObjectId(patient_id),"status":"appointment booked","appointment_date": appointment_date2,"description":description}
    result=appointments_collection.insert_one(query)
    appointment_id=result.inserted_id
    query={"date_of_payment":date_of_payment,"consultancy_fee":consultancy_fee,"status":"success","card_type":card_type,"card_number":card_number,"holder_name":holder_name,"expire_date":expire_date,"cvv":cvv,"date_of_payment":date_of_payment,"appointment_id":appointment_id,"patient_id":ObjectId(patient_id)}
    payments=payments_collection.insert_one(query)
    return render_template("book_appointment_3.html",message="appointment booked successfully")

def is_slot_available(slot_id,appointment_date):
    appointment_date=datetime.datetime.strptime(appointment_date,"%Y-%m-%d")
    query={"slot_id":ObjectId(slot_id),"appointment_date":appointment_date,"status":{"$in":["appointment booked","Prescribed"]}}
    count=appointments_collection.count_documents(query)

    if count==0:
        return True
    return False

@app.route("/appointments")
def appointments():
    query={}
    if session['role']=="patient":
        patient_id=session['patient_id']
        query={"patient_id":ObjectId(patient_id),"$or":[{"status":'appointment booked'},{"status":'Accepted'},{"status":'Prescribed'}]}
    elif session['role']=="doctor":
        doctor_id=session['doctor_id']
        query={"doctor_id":ObjectId(doctor_id)}
        doctor_timing=doctor_timings_collection.find(query)
        doctor_timing_ids=[]
        for doctor_timing in doctor_timing:
            doctor_timing_ids.append({"doctor_timing_id":ObjectId(doctor_timing['_id'])})
        query={"$or":doctor_timing_ids}
        slots=slots_collection.find(query)
        slot_ids=[]
        for slot in slots:
            slot_ids.append({"slot_id":ObjectId(slot['_id'])})
        query = {
            "$and": [
                {"$or": slot_ids},
                {
                    "$or": [
                        {"status": "appointment booked"},
                        {"status": "Accepted"},
                        {"status": "Prescribed"}
                    ]
                }
            ]
        }
    elif session['role']=='admin':
        query = {
            "$or": [
                {"status": "appointment booked"},
                {"status": "Accepted"},
                {"status": "Prescribed"}
            ]
        }
    appointments=appointments_collection.find(query)
    appointments = list(appointments)
    return render_template("appointments.html",appointments=appointments,get_patient_by_patient_id=get_patient_by_patient_id,get_slot_by_slot_id=get_slot_by_slot_id,get_doctor_timing_by_doctor_timing_id=get_doctor_timing_by_doctor_timing_id,get_doctor_by_doctor_id=get_doctor_by_doctor_id
                           )

@app.route("/mark_as_appointment_completed")
def mark_as_appointment_completed():
    appointment_id = request.args.get("appointment_id")
    query = {"$set":{"status":'Completed'}}
    appointments_collection.update_one({"_id":ObjectId(appointment_id)},query)
    return redirect("/appointment_history")

@app.route("/appointment_history")
def appointment_history():
    query = {}
    if session['role'] == "patient":
        patient_id = session['patient_id']
        query = {"patient_id": ObjectId(patient_id),"$or":[{"status":'Cancelled'},{"status":'Completed'}]}
    elif session['role'] == "doctor":
        doctor_id = session['doctor_id']
        query = {"doctor_id": ObjectId(doctor_id)}
        doctor_timing = doctor_timings_collection.find(query)
        doctor_timing_ids = []
        for doctor_timing in doctor_timing:
            doctor_timing_ids.append({"doctor_timing_id": ObjectId(doctor_timing['_id'])})
        query = {"$or": doctor_timing_ids}
        slots = slots_collection.find(query)
        slot_ids = []
        for slot in slots:
            slot_ids.append({"slot_id": ObjectId(slot['_id'])})
        query = { "$and": [{"$or": slot_ids},{"$or": [{"status": "Cancelled"},{"status":'Completed'}]}]}
    elif session['role']=='admin':
        query = {
                    "$or": [
                        {"status": "Cancelled"},
                        {"status": "Completed"},
                    ]
        }
    appointments = appointments_collection.find(query)
    appointments = list(appointments)
    return render_template("appointment_history.html",appointments=appointments,get_patient_by_patient_id=get_patient_by_patient_id,get_slot_by_slot_id=get_slot_by_slot_id,get_doctor_timing_by_doctor_timing_id=get_doctor_timing_by_doctor_timing_id,get_doctor_by_doctor_id=get_doctor_by_doctor_id)

def get_patient_by_patient_id(patient_id):
    query={"_id":ObjectId(patient_id)}
    patient=patients_collection.find_one(query)
    return patient

def get_slot_by_slot_id(slot_id):
    query={"_id":ObjectId(slot_id)}
    slots=slots_collection.find_one(query)
    return slots

def get_doctor_timing_by_doctor_timing_id(doctor_timing_id):
    query={"_id":ObjectId(doctor_timing_id)}
    doctor_timings=doctor_timings_collection.find_one(query)
    return doctor_timings

def get_doctor_by_doctor_id(doctor_id):
    query={"_id":ObjectId(doctor_id)}
    doctor=doctors_collection.find_one(query)
    return doctor


def get_appointment_by_appointment_id(appointment_id):
    query={"_id":ObjectId(appointment_id)}
    appointment=appointments_collection.find_one(query)
    return appointment


@app.route("/view_payments")
def view_payments():
    appointment_id=request.args.get("appointment_id")
    query={"appointment_id":ObjectId(appointment_id)}
    payment=payments_collection.find_one(query)
    return render_template("view_payments.html",payment=payment,get_patient_by_patient_id=get_patient_by_patient_id)

@app.route("/accept_appointment")
def accept_appointment():
    appointment_id=request.args.get("appointment_id")
    query1 = {"_id":ObjectId(appointment_id)}
    query2={"$set":{"status":"Accepted"}}
    appointments_collection.update_one(query1,query2)
    return render_template("pmessage.html",message="Appointment Accepted")

@app.route("/cancel_appointment")
def cancel_appointment():
    appointment_id=request.args.get("appointment_id")
    query1={"_id":ObjectId(appointment_id)}
    query2={"$set":{"status":"Cancelled"}}
    appointments_collection.update_one(query1,query2)
    return render_template("pmessage.html",message="Appointment Rejected or cancelled")

@app.route("/give_prescription")
def give_prescription():
    appointment_id = request.args.get("appointment_id")

    return render_template("give_prescription.html",appointment_id=appointment_id)

@app.route("/give_prescription_action",methods=['post'])
def give_prescription_action():
    appointment_id = request.form.get("appointment_id")
    prescription = request.form.get("prescription")
    prescribed_date = datetime.datetime.now()
    status="Prescribed"
    prescriptions_collection.insert_one({'prescription':prescription,"appointment_id":ObjectId(appointment_id),"status":status,"prescribed_date":prescribed_date})
    query = {"$set":{"status":status}}
    appointments_collection.update_one({"_id":ObjectId(appointment_id)},query)
    return redirect("/appointments")

@app.route("/logout")
def logout():
    return redirect("/")


@app.route("/view_prescription")
def view_prescription():
    appointment_id=request.args.get("appointment_id")
    if appointment_id==None:
        query = {'medical_store_id':ObjectId(session['medical_store_id'])}
    else:
        query={"appointment_id":ObjectId(appointment_id)}
    prescriptions=prescriptions_collection.find(query)
    prescriptions = list(prescriptions)
    if len(prescriptions)==0:
        return render_template("pmessage.html",message="No Prescriptions")
    medical_stores = medical_store_collection.find()
    medical_stores=list(medical_stores)
    return render_template("view_prescription.html",prescriptions=prescriptions,get_patient_by_patient_id=get_patient_by_patient_id,get_appointment_by_appointment_id=get_appointment_by_appointment_id,medical_stores=medical_stores)

@app.route("/send_to_medical_store")
def send_to_medical_store():
    prescription_id=request.args.get("prescription_id")
    medical_store_id = request.args.get("medical_store_id")
    status="Sent to Medical Store"
    query={"$set":{"medical_store_id":ObjectId(medical_store_id),"status":status}}
    prescriptions_collection.update_one({"_id":ObjectId(prescription_id)},query)
    return render_template("send_to_medical_store.html",message="Sent to medical store")

@app.route("/mark_as_medicine_give")
def mark_as_medicine_give():
    prescription_id=request.args.get("prescription_id")
    status="Medicine Given"
    query={"$set":{"status":status}}
    prescriptions_collection.update_one({"_id":ObjectId(prescription_id)},query)
    return redirect("/view_prescription")

app.run(debug=True)
