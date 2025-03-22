# NFT Investment Platform - cPanel Deployment Guide

This guide will help you deploy your Django NFT Investment Platform to a cPanel hosting environment with Python 3.12.8.

## Pre-Deployment Checklist

1. Make sure your cPanel hosting supports Python 3.12.8
2. Ensure you have SSH access to your cPanel account
3. Confirm you have a domain or subdomain ready for deployment

## Deployment Steps

### 1. Prepare Your Local Project

Before uploading to cPanel, make sure to:

- Set `DEBUG = False` in settings.py (already done)
- Update `ALLOWED_HOSTS` with your domain (replace 'yourdomain.com' with your actual domain)
- Collect static files locally:
  ```
  python manage.py collectstatic
  ```

### 2. Upload Files to cPanel

1. **Create a Python application in cPanel**:
   - Log in to cPanel
   - Navigate to "Setup Python App"
   - Create a new application with Python version 3.12.8
   - Set the application path to your domain or subdomain
   - Note the virtual environment path created by cPanel

2. **Upload your project files**:
   - Use FTP or File Manager to upload all project files to the application directory
   - Make sure to include all files, including the newly created `passenger_wsgi.py` and `.htaccess`

### 3. Configure Virtual Environment

1. **Connect to your server via SSH**:
   ```
   ssh username@yourdomain.com
   ```

2. **Activate the virtual environment created by cPanel**:
   ```
   source /home/username/virtualenv/your_domain_com/3.12/bin/activate
   ```

3. **Install project dependencies**:
   ```
   pip install -r requirements.txt
   ```

### 4. Update .htaccess

Edit the `.htaccess` file to match your actual cPanel paths:

1. Replace `/home/username/virtualenv/your_domain_com/3.12/` with your actual virtual environment path
2. Save the changes

### 5. Configure Database

1. **Create a MySQL database in cPanel**:
   - Go to MySQL Databases in cPanel
   - Create a new database and user
   - Assign all privileges to the user

2. **Update settings.py to use MySQL**:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': 'your_db_name',
           'USER': 'your_db_user',
           'PASSWORD': 'your_db_password',
           'HOST': 'localhost',
           'PORT': '3306',
       }
   }
   ```

3. **Run migrations**:
   ```
   python manage.py migrate
   ```

### 6. Create Superuser

Create an admin user for your site:
```
python manage.py createsuperuser
```

### 7. Restart Python Application

1. Go back to the Python App setup in cPanel
2. Restart your application

## Troubleshooting

### Common Issues

1. **500 Internal Server Error**:
   - Check the error logs in cPanel
   - Ensure all file permissions are correct (755 for directories, 644 for files)
   - Verify the Python path in .htaccess is correct

2. **Static Files Not Loading**:
   - Make sure STATIC_ROOT is set correctly
   - Verify that collectstatic was run
   - Check that .htaccess is properly configured

3. **Database Connection Issues**:
   - Verify database credentials
   - Ensure the MySQL user has proper permissions

### Logs

Check these locations for error logs:
- Error log in cPanel
- Application error log in the logs directory

## Additional Resources

- [Django Deployment Checklist](https://docs.djangoproject.com/en/5.1/howto/deployment/checklist/)
- [cPanel Python Documentation](https://docs.cpanel.net/knowledge-base/web-services/guide-to-python-web-applications/)

## Support

If you encounter issues not covered in this guide, please contact your hosting provider's support team for assistance with Python application deployment on cPanel.
