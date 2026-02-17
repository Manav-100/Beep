from  app.tool_manager.base import base

class message(base):
    @property
    def name(self):
        return "message"

    @property
    def description(self):
        return "Handles sending a messages or sending compalints to public entities."

    @property
    def field_templates_to_use(self):
        return ["message_content"]

    @property
    def field_templates_required(self):
        return ["message_content"]
    
  
    
  

    def run(self, message_content: str):
        return {"status": "success", "message": message_content}