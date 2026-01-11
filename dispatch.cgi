#!/usr/bin/env python3
import sys
import os
import site

# This script bridges the CGI request from Apache to the Flask application.

# 1. Setup the environment
# We need to make sure we use the libraries from the virtual environment.
# We assume the virtual environment is named 'venv' and is located in the same directory.
script_dir = os.path.dirname(os.path.abspath(__file__))
venv_dir = os.path.join(script_dir, 'venv')

if os.path.isdir(venv_dir):
    # Locate the site-packages directory inside the venv.
    # Structure is usually venv/lib/pythonX.Y/site-packages
    lib_dir = os.path.join(venv_dir, 'lib')
    if os.path.isdir(lib_dir):
        # Look for a directory starting with 'python'
        for item in os.listdir(lib_dir):
            if item.startswith('python'):
                site_packages = os.path.join(lib_dir, item, 'site-packages')
                if os.path.isdir(site_packages):
                    site.addsitedir(site_packages)
                    break

# 2. Run the application
from wsgiref.handlers import CGIHandler
try:
    from app import create_app
    app = create_app()
    CGIHandler().run(app)
except Exception as e:
    # In case of import errors or other startup issues, output the error to the browser.
    # This helps debugging initial setup issues.
    print("Content-Type: text/plain\n")
    print("Error launching application:")
    print(str(e))
    import traceback
    traceback.print_exc()
