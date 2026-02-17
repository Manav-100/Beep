# tools/associate_tool.py
from app.tool_manager.base import base

class asociate(base):

    def __init__(self,associate=None):
        self.associate=associate

    @property
    def name(self):
        return "associate"

    @property
    def description(self):
        return "Handles selecting, using, or changing an associate (person or public entity)."
    
    @property
    def field_templates_to_use(self):
        return [ ]
    
    @property
    def field_templates_required(self):
        return [ ]

    


    def run(self, associate_name: str, associate_type: str):
        return {
            "name": associate_name,
            "type": associate_type
        }

