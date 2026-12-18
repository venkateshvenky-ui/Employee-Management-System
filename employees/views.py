from django.shortcuts import render ,redirect,get_object_or_404
from  django.db.models import Sum
from .models import Employee
import csv
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.db.models import Avg
from django.db.models import Count

# Employee List
@never_cache
@login_required
def employee_list(request):
    employees= Employee.objects.all()
    total_employees = employees.count()
    total_departments = employees.values('department').distinct().count()
    highest_salary = employees.order_by('-salary').first()
    average_salary = employees.aggregate(
         avg_salary=Avg('salary')
    )['avg_salary']
    department_data =  list(
        employees.values('department').annotate(
         employee_count=Count('id')
    )
    )
    total_employees = employees.count()

    total_departments = Employee.objects.values('department').distinct().count()

    total_salary = Employee.objects.aggregate(
        total=Sum('salary')
    )['total'] or 0
    department_data = Employee.objects.values('department').annotate(
         employee_count=Count('id')
    ).order_by('department')

    context = {
        'employees': employees,
        'total_employees': total_employees,
        'total_departments': total_departments,
        'total_salary': total_salary,
        'highest_salary': highest_salary,
        'average_salary': average_salary,
        'department_data':list(department_data),

    }
    
    return render(request, 'employees/employee_list.html', context)
    
        


# Add Employee
@never_cache
@login_required
def add_employee(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        department = request.POST.get('department', '').strip()
        salary= request.POST.get('salary', '').strip()

        if not name:
            messages.error(request, "Employee name is required!")
            return redirect('add_employee')
        
        if not email or '@' not in email or '.' not in email:
                    messages.error(request, "please enter valid email address!")
                    return redirect('add_employee')
    
        if not  phone.isdigit() or len(phone) != 10:
                    messages.error(request, "Enter a valid 10-digit phone number!")
                    return redirect('add_employee')
        
        try:
             salary = float(salary)
             if salary < 0:
                  raise ValueError
        except (ValueError, TypeError):
             messages.error(request, "Enter a valid salary amount!")
             return redirect('add_employee')

        Employee.objects.create(
            name=name,
            email=email,
            phone=phone,
            department=department,
            salary =salary
    )
        messages.success(request, "Employee added successfully!")
        return redirect('employee_list')
             
             
    return render(request, 'employees/add_employee.html')

@never_cache
@login_required
def edit_employee(request,id):
    employee = get_object_or_404(Employee,id=id)
    if request.method == 'POST':
     employee.name = request.POST.get('name')
     employee.email = request.POST.get('email')
     employee.phone = request.POST.get('phone')
     employee.department = request.POST.get('department')
     employee.salary= request.POST.get('salary')
     employee.save()
     return redirect('employee_list')


    return render (request,'employees/edit_employee.html',{'employee':employee})

@never_cache
@login_required
def delete_employee(request,id):
    employee = get_object_or_404(Employee,id=id)
    employee.delete()
    return redirect ('employee_list')

@never_cache
@login_required
def export_employees(request):

    employees = Employee.objects.all()

    response = HttpResponse (
        content_type='text/csv; charset=utf-8'
    )

    response.write('\ufeff')
    response['content-disposition'] = 'attachment; filename="employees.csv"'

    writer = csv.writer(response)

    writer.writerow([
        'Name',
        'Email',
        'phone',
        'Department',
        'Salary'
    ]) 
    for employee in employees:
        writer.writerow([
            employee.name,
            employee.email,
            employee.phone,
            employee.department,
            employee.salary
        ])

    return response    
