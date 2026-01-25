#!/usr/bin/env python3
import sys
import os
import site

# This script bridges the CGI request from Apache to the FastAPI application.

# 1. Setup the environment
script_dir = os.path.dirname(os.path.abspath(__file__))
venv_dir = os.path.join(script_dir, 'venv')

if os.path.isdir(venv_dir):
    lib_dir = os.path.join(venv_dir, 'lib')
    if os.path.isdir(lib_dir):
        for item in os.listdir(lib_dir):
            if item.startswith('python'):
                site_packages = os.path.join(lib_dir, item, 'site-packages')
                if os.path.isdir(site_packages):
                    site.addsitedir(site_packages)
                    break

# 2. Run the application
from wsgiref.handlers import CGIHandler
from a2wsgi import ASGIMiddleware
from app.main import app

# Bridge ASGI (FastAPI) to WSGI (CGI)
wsgi_app = ASGIMiddleware(app)

try:
    CGIHandler().run(wsgi_app)
except Exception as e:
    print("Content-Type: text/plain\n")
    print("Error launching application:")
    print(str(e))
    import traceback
    traceback.print_exc()
