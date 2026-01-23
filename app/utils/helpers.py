from base.logging.Logger import Logger

def app():
 return globals().get('app', None) if 'app' in globals() else None




