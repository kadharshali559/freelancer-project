import hashlib
import datetime
from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import reverse
from django.conf import settings
from .db import get_db
from bson.objectid import ObjectId

# --- BSON ObjectId / UUID Helper ---
def get_id_filter(id_str):
    try:
        return {'_id': ObjectId(id_str)}
    except Exception:
        return {'_id': id_str}

def serialize_doc(doc):
    if doc is None:
        return None
    doc_copy = doc.copy()
    doc_copy['id'] = str(doc_copy['_id'])
    return doc_copy

def serialize_docs(cursor):
    return [serialize_doc(doc) for doc in cursor]

# --- Helper function for password hashing ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- Decorators / Session Helpers ---
def get_session_user(request, required_role=None):
    user_id = request.session.get('user_id')
    user_role = request.session.get('user_role')
    if not user_id:
        return None
    if required_role and user_role != required_role:
        return None
    return {
        'id': user_id,
        'name': request.session.get('user_name'),
        'email': request.session.get('user_email'),
        'role': user_role
    }

# --- Public Views ---
def home_view(request):
    return render(request, 'index.html')

def about_view(request):
    return render(request, 'about.html')

def contact_view(request):
    if request.method == 'POST':
        messages.success(request, "Thank you! Your message has been received. Our team will get back to you shortly.")
        return redirect('contact')
    return render(request, 'contact.html')

# --- Authentication Views ---
def register_view(request):
    if request.session.get('user_id'):
        return redirect('home')
        
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        role = request.POST.get('role')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        if not (name and email and role and password and confirm_password):
            messages.error(request, "Please fill in all fields.")
            return render(request, 'register.html')
            
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'register.html')
            
        db = get_db()
        existing_user = db.users.find_one({'email': email.lower()})
        if existing_user:
            messages.error(request, "Email address is already registered.")
            return render(request, 'register.html')
            
        hashed = hash_password(password)
        user_doc = {
            'name': name,
            'email': email.lower(),
            'role': role,
            'password': hashed,
            'created_at': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        db.users.insert_one(user_doc)
        messages.success(request, "Registration successful! Please login below.")
        return redirect('login')
        
    return render(request, 'register.html')

def login_view(request):
    if request.session.get('user_id'):
        return redirect('home')
        
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if not (email and password):
            messages.error(request, "Please provide email and password.")
            return render(request, 'login.html')
            
        db = get_db()
        hashed = hash_password(password)
        user = db.users.find_one({'email': email.lower(), 'password': hashed})
        
        if user:
            request.session['user_id'] = str(user['_id'])
            request.session['user_name'] = user['name']
            request.session['user_email'] = user['email']
            request.session['user_role'] = user['role']
            
            messages.success(request, f"Welcome back, {user['name']}!")
            if user['role'] == 'Client':
                return redirect('client_dashboard')
            elif user['role'] == 'Freelancer':
                return redirect('freelancer_dashboard')
            elif user['role'] == 'Admin':
                return redirect('admin_dashboard')
            else:
                return redirect('home')
        else:
            messages.error(request, "Invalid email or password.")
            
    return render(request, 'login.html')

def logout_view(request):
    request.session.flush()
    messages.success(request, "You have been logged out successfully.")
    return redirect('home')

# --- Client Views ---
def client_dashboard_view(request):
    user = get_session_user(request, 'Client')
    if not user:
        messages.error(request, "Access denied. Client login required.")
        return redirect('login')
        
    db = get_db()
    client_projects = serialize_docs(db.projects.find({'client_id': user['id']}))
    
    total_projects = len(client_projects)
    active_projects = sum(1 for p in client_projects if p['status'] == 'Active')
    completed_projects = sum(1 for p in client_projects if p['status'] == 'Completed')
    
    # Calculate pending payments
    project_ids = [p['id'] for p in client_projects]
    milestones = serialize_docs(db.milestones.find({'project_id': {'$in': project_ids}}))
    pending_payments = sum(int(m['amount']) for m in milestones if m['status'] == 'Completed' and m['payment_status'] == 'Pending')
    
    # Add bidding count to each project
    for p in client_projects:
        p['bid_count'] = db.bids.count_documents({'project_id': p['id']})
        
    context = {
        'projects': client_projects,
        'total_projects': total_projects,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
        'pending_payments': pending_payments
    }
    return render(request, 'client/dashboard.html', context)

def create_project_view(request):
    user = get_session_user(request, 'Client')
    if not user:
        messages.error(request, "Access denied. Client login required.")
        return redirect('login')
        
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        budget = request.POST.get('budget')
        deadline = request.POST.get('deadline')
        skills = request.POST.get('skills')
        
        if not (title and description and budget and deadline and skills):
            messages.error(request, "Please fill in all fields.")
            return render(request, 'client/create_project.html')
            
        db = get_db()
        project_doc = {
            'title': title,
            'description': description,
            'budget': int(budget),
            'deadline': deadline,
            'skills_list': [s.strip() for s in skills.split(',')],
            'client_id': user['id'],
            'client_name': user['name'],
            'status': 'Pending',  # Pending, Active, Completed
            'freelancer_id': None,
            'freelancer_name': None,
            'created_at': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        db.projects.insert_one(project_doc)
        messages.success(request, "Project published successfully! Freelancers can now place bids.")
        return redirect('client_dashboard')
        
    return render(request, 'client/create_project.html')

def client_projects_view(request):
    user = get_session_user(request, 'Client')
    if not user:
        messages.error(request, "Access denied. Client login required.")
        return redirect('login')
        
    db = get_db()
    client_projects = serialize_docs(db.projects.find({'client_id': user['id']}))
    
    projects_data = []
    for project in client_projects:
        # Fetch project milestones
        project_milestones = serialize_docs(db.milestones.find({'project_id': project['id']}))
        
        total_milestones = len(project_milestones)
        completed_milestones = sum(1 for m in project_milestones if m['status'] == 'Completed')
        allocated_budget = sum(int(m['amount']) for m in project_milestones)
        remaining_budget = max(0, int(project['budget']) - allocated_budget)
        
        projects_data.append({
            'project': project,
            'milestones': project_milestones,
            'total_milestones_count': total_milestones,
            'completed_milestones_count': completed_milestones,
            'allocated_budget': allocated_budget,
            'remaining_budget': remaining_budget
        })
        
    context = {
        'projects_data': projects_data
    }
    return render(request, 'client/my_projects.html', context)

def view_bids_view(request, project_id):
    user = get_session_user(request, 'Client')
    if not user:
        messages.error(request, "Access denied. Client login required.")
        return redirect('login')
        
    db = get_db()
    project = serialize_doc(db.projects.find_one(get_id_filter(project_id)))
    if not project or project['client_id'] != user['id']:
        messages.error(request, "Project not found.")
        return redirect('client_dashboard')
        
    bids = serialize_docs(db.bids.find({'project_id': project_id}))
    
    context = {
        'project': project,
        'bids': bids,
        'skills_list': project.get('skills_list', [])
    }
    return render(request, 'client/view_bids.html', context)

def accept_bid_view(request, bid_id):
    user = get_session_user(request, 'Client')
    if not user:
        messages.error(request, "Access denied. Client login required.")
        return redirect('login')
        
    if request.method == 'POST':
        db = get_db()
        bid = serialize_doc(db.bids.find_one(get_id_filter(bid_id)))
        if not bid:
            messages.error(request, "Bid proposal not found.")
            return redirect('client_dashboard')
            
        project_id = bid['project_id']
        # Assign freelancer & update project status
        db.projects.update_one(
            get_id_filter(project_id),
            {'$set': {
                'status': 'Active',
                'freelancer_id': bid['freelancer_id'],
                'freelancer_name': bid['freelancer_name']
            }}
        )
        
        # Update bid status
        db.bids.update_one(get_id_filter(bid_id), {'$set': {'status': 'Accepted'}})
        # Reject other bids
        db.bids.update_one({'project_id': project_id, '_id': {'$ne': bid['_id']}}, {'$set': {'status': 'Rejected'}})
        
        messages.success(request, f"Freelancer {bid['freelancer_name']} assigned successfully! Establish your project milestones next.")
        return redirect('client_projects')
        
    return redirect('client_dashboard')

def create_milestone_view(request, project_id):
    user = get_session_user(request, 'Client')
    if not user:
        messages.error(request, "Access denied. Client login required.")
        return redirect('login')
        
    if request.method == 'POST':
        title = request.POST.get('title')
        amount = request.POST.get('amount')
        
        if not (title and amount):
            messages.error(request, "Please specify title and amount.")
            return redirect('client_projects')
            
        db = get_db()
        project = serialize_doc(db.projects.find_one(get_id_filter(project_id)))
        if not project or project['client_id'] != user['id']:
            messages.error(request, "Project access error.")
            return redirect('client_projects')
            
        # Calculate budget constraints
        project_milestones = serialize_docs(db.milestones.find({'project_id': project_id}))
        allocated_budget = sum(int(m['amount']) for m in project_milestones)
        remaining_budget = int(project['budget']) - allocated_budget
        
        if int(amount) > remaining_budget:
            messages.error(request, f"Milestone budget exceeds limit. Max remaining: ₹{remaining_budget}")
            return redirect('client_projects')
            
        milestone_doc = {
            'project_id': project_id,
            'title': title,
            'amount': int(amount),
            'status': 'Pending',  # Pending, Completed
            'payment_status': 'Pending',  # Pending, Released
            'created_at': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        db.milestones.insert_one(milestone_doc)
        messages.success(request, f"Milestone '{title}' created successfully!")
        
    return redirect('client_projects')

def release_payment_view(request, milestone_id):
    user = get_session_user(request, 'Client')
    if not user:
        messages.error(request, "Access denied. Client login required.")
        return redirect('login')
        
    if request.method == 'POST':
        db = get_db()
        milestone = serialize_doc(db.milestones.find_one(get_id_filter(milestone_id)))
        if not milestone:
            messages.error(request, "Milestone record not found.")
            return redirect('client_projects')
            
        project_id = milestone['project_id']
        project = serialize_doc(db.projects.find_one(get_id_filter(project_id)))
        if not project or project['client_id'] != user['id']:
            messages.error(request, "Access denied.")
            return redirect('client_projects')
            
        # Update milestone payment status
        db.milestones.update_one(get_id_filter(milestone_id), {'$set': {'payment_status': 'Released'}})
        
        # Log payment transaction
        payment_doc = {
            'milestone_id': milestone_id,
            'milestone_title': milestone['title'],
            'project_id': project_id,
            'amount': milestone['amount'],
            'payment_status': 'Released',
            'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        db.payments.insert_one(payment_doc)
        
        # Check if all milestones are completed and paid to automatically complete project
        project_milestones = serialize_docs(db.milestones.find({'project_id': project_id}))
        all_paid = all(m['payment_status'] == 'Released' for m in project_milestones)
        
        # Ensure project budget is fully allocated and paid out
        allocated_budget = sum(int(m['amount']) for m in project_milestones)
        
        if all_paid and allocated_budget >= int(project['budget']):
            db.projects.update_one(get_id_filter(project_id), {'$set': {'status': 'Completed'}})
            messages.success(request, f"Payment released! Project '{project['title']}' is now completed.")
        else:
            messages.success(request, f"Payment of ₹{milestone['amount']} released for milestone '{milestone['title']}'!")
            
    return redirect('client_projects')

# --- Freelancer Views ---
def freelancer_dashboard_view(request):
    user = get_session_user(request, 'Freelancer')
    if not user:
        messages.error(request, "Access denied. Freelancer login required.")
        return redirect('login')
        
    db = get_db()
    # Active contracts
    freelancer_projects = serialize_docs(db.projects.find({'freelancer_id': user['id']}))
    
    active_count = sum(1 for p in freelancer_projects if p['status'] == 'Active')
    completed_count = sum(1 for p in freelancer_projects if p['status'] == 'Completed')
    
    # Milestones calculation
    project_ids = [p['id'] for p in freelancer_projects]
    milestones = serialize_docs(db.milestones.find({'project_id': {'$in': project_ids}}))
    
    total_earnings = sum(int(m['amount']) for m in milestones if m['payment_status'] == 'Released')
    pending_milestones_count = sum(1 for m in milestones if m['status'] == 'Pending')
    
    dashboard_projects = []
    for p in freelancer_projects:
        p_milestones = [m for m in milestones if m['project_id'] == p['id']]
        completed = sum(1 for m in p_milestones if m['status'] == 'Completed')
        dashboard_projects.append({
            'project': p,
            'total_milestones': len(p_milestones),
            'completed_milestones': completed
        })
        
    context = {
        'projects': dashboard_projects,
        'active_projects_count': active_count,
        'completed_projects_count': completed_count,
        'total_earnings': total_earnings,
        'pending_milestones_count': pending_milestones_count
    }
    return render(request, 'freelancer/dashboard.html', context)

def browse_projects_view(request):
    user = get_session_user(request, 'Freelancer')
    if not user:
        messages.error(request, "Access denied. Freelancer login required.")
        return redirect('login')
        
    db = get_db()
    
    search_query = request.GET.get('search', '')
    min_budget = request.GET.get('min_budget', '')
    
    # Query for open (Pending) projects
    query = {'status': 'Pending'}
    projects = serialize_docs(db.projects.find(query))
    
    filtered_projects = []
    for p in projects:
        # Search filter
        if search_query:
            sq = search_query.lower()
            in_title = sq in p.get('title', '').lower()
            in_desc = sq in p.get('description', '').lower()
            in_skills = any(sq in s.lower() for s in p.get('skills_list', []))
            if not (in_title or in_desc or in_skills):
                continue
                
        # Budget filter
        if min_budget:
            try:
                if int(p.get('budget', 0)) < int(min_budget):
                    continue
            except ValueError:
                pass
                
        filtered_projects.append(p)
        
    context = {
        'projects': filtered_projects,
        'search_query': search_query,
        'min_budget': min_budget
    }
    return render(request, 'freelancer/browse.html', context)

def submit_bid_view(request, project_id):
    user = get_session_user(request, 'Freelancer')
    if not user:
        messages.error(request, "Access denied. Freelancer login required.")
        return redirect('login')
        
    if request.method == 'POST':
        amount = request.POST.get('amount')
        proposal = request.POST.get('proposal')
        
        if not (amount and proposal):
            messages.error(request, "Please enter amount and proposal.")
            return redirect('browse_projects')
            
        db = get_db()
        project = serialize_doc(db.projects.find_one(get_id_filter(project_id)))
        if not project or project['status'] != 'Pending':
            messages.error(request, "Project is no longer open for bidding.")
            return redirect('browse_projects')
            
        # Check if already bid
        existing_bid = db.bids.find_one({'project_id': project_id, 'freelancer_id': user['id']})
        if existing_bid:
            messages.error(request, "You have already submitted a bid for this project.")
            return redirect('freelancer_bids')
            
        bid_doc = {
            'project_id': project_id,
            'project_title': project['title'],
            'client_id': project['client_id'],
            'client_name': project['client_name'],
            'freelancer_id': user['id'],
            'freelancer_name': user['name'],
            'amount': int(amount),
            'proposal': proposal,
            'status': 'Pending',  # Pending, Accepted, Rejected
            'created_at': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        db.bids.insert_one(bid_doc)
        messages.success(request, "Bid submitted successfully!")
        
    return redirect('freelancer_bids')

def freelancer_bids_view(request):
    user = get_session_user(request, 'Freelancer')
    if not user:
        messages.error(request, "Access denied. Freelancer login required.")
        return redirect('login')
        
    db = get_db()
    freelancer_bids = serialize_docs(db.bids.find({'freelancer_id': user['id']}))
    
    context = {
        'bids': freelancer_bids
    }
    return render(request, 'freelancer/my_bids.html', context)

def withdraw_bid_view(request, bid_id):
    user = get_session_user(request, 'Freelancer')
    if not user:
        messages.error(request, "Access denied. Freelancer login required.")
        return redirect('login')
        
    if request.method == 'POST':
        db = get_db()
        # Verify ownership
        bid = db.bids.find_one(get_id_filter(bid_id))
        if bid and bid['freelancer_id'] == user['id'] and bid['status'] == 'Pending':
            db.bids.delete_one(get_id_filter(bid_id))
            messages.success(request, "Bid proposal withdrawn successfully.")
        else:
            messages.error(request, "Unable to withdraw bid.")
            
    return redirect('freelancer_bids')

def freelancer_projects_view(request):
    user = get_session_user(request, 'Freelancer')
    if not user:
        messages.error(request, "Access denied. Freelancer login required.")
        return redirect('login')
        
    db = get_db()
    freelancer_projects = serialize_docs(db.projects.find({'freelancer_id': user['id']}))
    
    projects_data = []
    for project in freelancer_projects:
        # Fetch project milestones
        project_milestones = serialize_docs(db.milestones.find({'project_id': project['id']}))
        projects_data.append({
            'project': project,
            'milestones': project_milestones
        })
        
    context = {
        'projects_data': projects_data
    }
    return render(request, 'freelancer/my_projects.html', context)

def complete_milestone_view(request, milestone_id):
    user = get_session_user(request, 'Freelancer')
    if not user:
        messages.error(request, "Access denied. Freelancer login required.")
        return redirect('login')
        
    if request.method == 'POST':
        db = get_db()
        milestone = serialize_doc(db.milestones.find_one(get_id_filter(milestone_id)))
        if not milestone:
            messages.error(request, "Milestone record not found.")
            return redirect('freelancer_projects')
            
        # Verify project is assigned to freelancer
        project = serialize_doc(db.projects.find_one(get_id_filter(milestone['project_id'])))
        if not project or project['freelancer_id'] != user['id']:
            messages.error(request, "Access denied.")
            return redirect('freelancer_projects')
            
        db.milestones.update_one(get_id_filter(milestone_id), {'$set': {'status': 'Completed'}})
        messages.success(request, f"Milestone '{milestone['title']}' updated to Completed! Payout has been requested from Client.")
        
    return redirect('freelancer_projects')

# --- Admin Views ---
def admin_dashboard_view(request):
    user = get_session_user(request, 'Admin')
    if not user:
        messages.error(request, "Access denied. Admin login required.")
        return redirect('login')
        
    db = get_db()
    
    # Platform metrics
    total_users = db.users.count_documents({})
    total_projects = db.projects.count_documents({})
    
    payments = serialize_docs(db.payments.find({}))
    total_payments = sum(int(p['amount']) for p in payments)
    
    all_users = serialize_docs(db.users.find({}))
    
    # Chart statistics helper values
    chart_pending_projects = db.projects.count_documents({'status': 'Pending'})
    chart_active_projects = db.projects.count_documents({'status': 'Active'})
    chart_completed_projects = db.projects.count_documents({'status': 'Completed'})
    chart_released_payments = sum(int(p['amount']) for p in payments)
    
    context = {
        'total_users': total_users,
        'total_projects': total_projects,
        'total_payments': total_payments,
        'users': all_users,
        'chart_pending_projects': chart_pending_projects,
        'chart_active_projects': chart_active_projects,
        'chart_completed_projects': chart_completed_projects,
        'chart_released_payments': chart_released_payments
    }
    return render(request, 'admin_hub/dashboard.html', context)

def admin_reports_view(request):
    user = get_session_user(request, 'Admin')
    if not user:
        messages.error(request, "Access denied. Admin login required.")
        return redirect('login')
        
    db = get_db()
    payments = serialize_docs(db.payments.find({}))
    
    context = {
        'payments': payments
    }
    return render(request, 'admin_hub/reports.html', context)
