import hashlib
import datetime
from pymongo import MongoClient

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def main():
    client = MongoClient('mongodb://127.0.0.1:27017/')
    db = client['freelancehub_db']
    
    # Clear existing data to seed fresh
    db.users.delete_many({})
    db.projects.delete_many({})
    db.bids.delete_many({})
    db.milestones.delete_many({})
    db.payments.delete_many({})
    
    print("Seeding sample data to freelancehub_db...")
    
    # 1. Insert Users
    client_pwd = hash_password("client123")
    freelancer_pwd = hash_password("freelancer123")
    admin_pwd = hash_password("admin123")
    
    client_user = {
        'name': 'harshali kad',
        'email': 'client@acme.com',
        'role': 'Client',
        'password': client_pwd,
        'created_at': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    client_id = db.users.insert_one(client_user).inserted_id
    
    freelancer_user = {
        'name': 'viraj patil',
        'email': 'freelancer@dev.com',
        'role': 'Freelancer',
        'password': freelancer_pwd,
        'created_at': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    freelancer_id = db.users.insert_one(freelancer_user).inserted_id

    admin_user = {
        'name': 'Platform Admin',
        'email': 'admin@hub.com',
        'role': 'Admin',
        'password': admin_pwd,
        'created_at': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    db.users.insert_one(admin_user)
    
    # 2. Insert Projects
    project_doc = {
        'title': 'E-commerce React Application',
        'description': 'Develop a complete frontend with responsive layout and integration with checkout APIs.',
        'budget': 50000,
        'deadline': '2026-09-01',
        'skills_list': ['React', 'CSS', 'JavaScript'],
        'client_id': str(client_id),
        'client_name': 'Acme Corp',
        'status': 'Pending',
        'freelancer_id': None,
        'freelancer_name': None,
        'created_at': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    project_id = db.projects.insert_one(project_doc).inserted_id
    
    # 3. Insert Bids
    bid_doc = {
        'project_id': str(project_id),
        'project_title': 'E-commerce React Application',
        'client_id': str(client_id),
        'client_name': 'Acme Corp',
        'freelancer_id': str(freelancer_id),
        'freelancer_name': 'Alice Dev',
        'amount': 48000,
        'proposal': 'Hi, I have 3 years of React experience and have built 5 e-commerce sites.',
        'status': 'Pending',
        'created_at': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    db.bids.insert_one(bid_doc)
    
    print("Database seeded successfully with 1 client, 1 freelancer, 1 admin, 1 project, and 1 bid proposal!")

if __name__ == '__main__':
    main()
