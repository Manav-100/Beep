from app.tool_manager.base import base

class book(base):
        

    @property
    def name(self):
        return "book"

    @property
    def description(self):
        return "Book a service for the user given a Date and Time."
    
    @property
    def field_templates_to_use(self):
        return ["date", "time","show","seat","quantity","price","confirmation"]
    
    @property
    def field_templates_required(self):
        return ["date","time","confirmation","price","quantity"]

      

    def run(self,associate_name) -> dict:
        # call your booking API, handle errors, etc.
        #confirmation = external_booking_api.book(origin, destination, date, passenger)
        return {"Selected associate:": associate_name}


    

    