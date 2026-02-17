# tools/fetch_tool.py
from app.tool_manager.base import base


class fetch(base):

    @property
    def name(self):
        return "fetch"

    @property
    def description(self):
        return "Fetch personal data from an assosciate, applicable when the user is assosciated the person or public enitty ."
    
    @property
    def field_templates_to_use(self):
        return ["dynamic_fields"]
    
    @property
    def field_templates_required(self):
        return ["dynamic_fields"]
    

        

    def run(self, associate_name: str, query: str,fetch_type:str):
        return {
            "fetched_from": associate_name,
            "info": f"Information about '{query}' from '{associate_name}' (simulated)."
        }

    
