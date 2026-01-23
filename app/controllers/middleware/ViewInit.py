from base.di.Container import Container
from base.http.Response import Response
class ViewInit:
    def __init__(self):
        """Dependencies injected from container"""
        pass
    
    def handle(self, request, c:Container, next):
        print("ViewInit Middleware Executed")   
        """
        Start the response here in the ViewInit, 
        add the base layout to the body and re-register THAT 
        response into the container so the route will 
        have that base layout in the body, and will be waiting 
        for  view insert
        """
        res = c.make("response")
        res.set_header("Base Layout", "Loaded")
        res.set_body("The base layout {{hbExpression}}")
        c.singleton(Response, res)
        # Do your middleware logic
                                                                                                                                                                                                                              
        
        # ALWAYS call next() to continue
        return next()