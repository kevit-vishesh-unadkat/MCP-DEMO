from fastapi import FastAPI , HTTPException
app = FastAPI(
    title="Employee Management With MCP",
    version="1.0.0"
)

employees={
    "E101":{
        "name":"vishesh",
        "department":"Engineering",
        "monthly_salary":50000,
        "leave_balance":12
},
    "E102":{
        "name":"nirmit",
        "department":"Doctor",
        "monthly_salary":5000000,
        "leave_balance":16
},
    "E103":{
        "name":"priyank",
        "department":"sales",
        "monthly_salary":30000,
        "leave_balance":5
},
    "E104":{
        "name":"yug",
        "department":"Data Engineering",
        "monthly_salary":600000,
        "leave_balance":10
},
    "E105":{
        "name":"brinda",
        "department":"Business Development",
        "monthly_salary":250000,
        "leave_balance":13
},
}

@app.get("/")
def home():
    return {
        "message": "Employee Management With MCP concept"
    }

@app.get("/employees")
def get_employees():
    return employees

@app.get("/employees/{employee_id}")
def get_employee(employee_id:str):

    employee_id=employee_id.upper()

    if employee_id not in employees:
        raise HTTPException(
            status_code=404,
            detail="Employee Not Found"
        )

    return {
        "employee_id":employee_id,
        **employees[employee_id]
    }

@app.get("/company/policy")
def get_company_policy():
    return{
        "company_name": "TechNova Solutions",
        "working_days": "Monday to Friday",
        "working_hours": "9 AM to 6 PM",
        "annual_paid_leaves": 24,
        "notice_period": "30 days"
    }