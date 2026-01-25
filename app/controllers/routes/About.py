from base.http.Request import Request
from base.http.Response import Response
from base.di.Container import Container
class About:
    def __init__(self):
        pass
    
    def index(self, c:Container,req:Request):
        res = c.make("response")
        body = res.get_body()
        content = "about index page"
        res.set_body(body + content)
        res.send()
        