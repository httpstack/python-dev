#!/usr/bin/python3
import os
import sys
import json

#Workflow 1 add the parent folder tp thee $path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.controllers.routes.Home import Home
from app.controllers.routes import About
from base.http import *
from app.App import App
from base.fs.files import FileLoader

#Workflow 2 imprt the confg file for the app
from app.config import APP_CONFIG_PATH

from app.controllers.middleware.ViewInit import ViewInit
#Workflow 3 compose app instance
app = App(APP_CONFIG_PATH)
app.container.singleton(Home, Home)
app.container.singleton(About, About)
app.container.singleton(ViewInit, ViewInit)

"""
# Get database
db = app.make('database')

# Create ActiveRecord for users table
users = app.make('active_record', table='users', primary_key='userID')

# Read all users
all_users = users.read()


# Read with complex criteria
results = users.read({
    "userEmail": "test@example.com",
    "userCreatedAt": {"starts": "2026-01-"},
    "userUpdatedAt": {"gt": "2026-01-01"}
})

# Read specific columns
results = users.read({
    "userID": None,
    "userCreatedAt": None,
    "userUpdatedAt": None
})

# Read by ID
user = users.read_by_id(4)
print(f"User with ID 4: {user}\n")
# Create
#users.create({"userEmail": "new@example.com", "userName": "John"})

# Update
users.update({"userName": "Jane"}, {"userID": 3})
print("Updated user with ID 3\n")
# Delete
users.delete_by_id(6)
print("Deleted user with ID 6\n")

# Count
total = users.count()
matching = users.count({"userEmail": "test@example.com"})
print(f"Total users: {total}, Matching users: {matching}\n")

# Check existence
exists = users.exists({"userID": 3})
print(f"User with ID 3 exists: {exists}\n")
# Add a wildcard route that applies middleware but no handler


#print(router.routes)
app.use

"""

#res.set_body("hello")
app.run()

