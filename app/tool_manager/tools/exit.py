# tools/exit_tool.py
from app.tool_manager.base import base

class ExitTool(base):
    @property
    def name(self):
        return "exit"

    @property
    def description(self):
        return "Handles user intent to cancel or end a service."
    
    @property
    def field_templates_to_use(self):
        return ["confirmation"]
    
    @property
    def field_templates_required(self):
        return ["confirmation"]
    

    

    
    def run(self, reason: str = "unspecified"):
        return {"status": "ended", "reason": reason}

    
