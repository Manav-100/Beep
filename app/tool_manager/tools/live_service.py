from app.tool_manager.base import base

class live_service(base):

    @property
    def name(self):
        return "live_service"
    
    @property
    def description(self):
        return "Lets the user book a service that is to be provided in real life"
    
    @property
    def field_templates_to_use(self):
        return ["location","live_service","price","confirmation","date","time","product_service_description"]
    
    @property
    def field_templates_required(self):
        return ["location","confirmation","date","time","price","product_service_description","live_service"]
    
  
    def run(self):
        return None

    
