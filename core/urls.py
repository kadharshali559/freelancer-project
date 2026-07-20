from django.urls import path
from . import views

urlpatterns = [
    # Public Pages
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Client Pages
    path('client/dashboard/', views.client_dashboard_view, name='client_dashboard'),
    path('client/create-project/', views.create_project_view, name='create_project'),
    path('client/projects/', views.client_projects_view, name='client_projects'),
    path('client/projects/<str:project_id>/bids/', views.view_bids_view, name='view_bids'),
    path('client/bids/<str:bid_id>/accept/', views.accept_bid_view, name='accept_bid'),
    path('client/projects/<str:project_id>/milestones/create/', views.create_milestone_view, name='create_milestone'),
    path('client/milestones/<str:milestone_id>/release-payment/', views.release_payment_view, name='release_payment'),
    
    # Freelancer Pages
    path('freelancer/dashboard/', views.freelancer_dashboard_view, name='freelancer_dashboard'),
    path('freelancer/projects/browse/', views.browse_projects_view, name='browse_projects'),
    path('freelancer/projects/<str:project_id>/bids/submit/', views.submit_bid_view, name='submit_bid'),
    path('freelancer/bids/', views.freelancer_bids_view, name='freelancer_bids'),
    path('freelancer/bids/<str:bid_id>/withdraw/', views.withdraw_bid_view, name='withdraw_bid'),
    path('freelancer/projects/active/', views.freelancer_projects_view, name='freelancer_projects'),
    path('freelancer/milestones/<str:milestone_id>/complete/', views.complete_milestone_view, name='complete_milestone'),
    
    # Admin Pages
    path('admin-hub/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin-hub/reports/', views.admin_reports_view, name='admin_reports'),
]
