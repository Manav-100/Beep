from app.tool_manager.base import base

class HomeTool(base):
    @property
    def name(self):
        return "home"

    @property
    def description(self):
        return "Handles requests to go back or return to the home state."

    def run(self):
        return {"state": "home", "message": "Returned to home."}
    
    @property
    def field_templates_to_use(self):
        return []
    
    @property
    def field_templates_required(self):
        return []
    



   

        
    