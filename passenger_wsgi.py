import os
import sys

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')

# Import the WSGI application
from nft_investment_platform.wsgi import application

# For Passenger compatibility
from wsgiref.handlers import CGIHandler
application = application
