#!/usr/bin/python3
from base.http.Response import Response

response = Response()
response.set_status_code(302)
response.set_header("Location", "public/")
#response.send() 