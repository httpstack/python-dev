from base.http.Request import Request
from base.http.Response import Response
from base.di.Container import Container
class Home():
    def __init__(self):
        pass
    
    def index(self, req:Request, c:Container):
        res = c.make(Response)
        body = res.get_body()
        content = "home index page"
        res.set_body(content)
        res.send()
        