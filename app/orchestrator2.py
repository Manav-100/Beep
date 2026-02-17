from app.session_management.context_chatting import add_context_to_session, get_session_data, create_session
from app.action.query_handler_copy import  execute_general_service,list_associates,execute_action_service,select_associate
from app.action.do_general_service import service_associate,service_exit_chat,service_start_chat
from app.action.do_action_service import service_action
from koode_5.app.functions.fetch_functions.action_service_handler import handle_open_chat
from app.functions.intent_classifier_2 import classify_service
from config import general_services,action_services
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
logger.addHandler(logging.StreamHandler())


def orchestrator(query, associate_name, service_name, session_id, db_index, db_meta,service_in_line,chat_in_line):
    logger.info(f"Orchestrator called with associate='{associate_name}', service='{service_name}'")

    if associate_name is None:
        return handle_no_associate(query, service_name, session_id, db_index, db_meta,service_in_line,chat_in_line)

    # Associate is selected
    return handle_with_associate(query, service_name, session_id, associate_name,db_index,db_meta,service_in_line,chat_in_line)


def handle_no_associate(query, service_name, session_id, db_index, db_meta,service_in_line,chat_in_line):

    # Associate is not selected
    #if a user comes to the change page witha service or with the intention of doing a global search, we take care of it first
    #This is the only case when the user is  on the change page, and he or she gets to chose an associate without any hassle of
    #expanding the query and cnadirectly search in the assaociates
    if service_name =="CHANGE":
        associate_response = select_associate(session_id, query, db_index, db_meta, service_in_line, chat_in_line)
        logger.info(f"Associate response: {associate_response}")
        return associate_response
   

    service,associate,specify = classify_service(query)
    logger.info(f"Service classified: '{service}', Associate: {associate}, Specify: {specify}")

    #if we already have a chat in line from the previous session, we just overide specify  to True
    if chat_in_line is not None:
        specify = True
    

    if service is None:
        response =handle_open_chat(session_id, query, service_name, db_index, db_meta)
        return response
    
    if service in general_services:
        response = execute_general_service(session_id, query, service, db_meta, db_index,service_in_line,chat_in_line,associate, specify,)
        logger.info(f"General service response: {response}")
        return response

    if service_in_line in action_services and not None:
            #we override the service value to the service_in_line value but in the future can just pass the service in line value as service will be obselete whenits jsut ACTION
            service = service_in_line
            if chat_in_line is not None:
                query = chat_in_line
                specify = True


    if service == "ACTION":
        response=execute_action_service(session_id, query, service, db_index, db_meta,associate, specify)    
        logger.info(f"Action service response: {response}")
        return response
    



   





def handle_with_associate(query, service_name, session_id, associate_name,db_index,db_meta,service_in_line,chat_in_line):

    logger.info(f"Associate selected: '{associate_name}'")

   
    service,associate,specify = classify_service(query)
    logger.info(f"Service classified: '{service}', Associate: '{associate}', Specify: {specify}")

    #when and associate is selected and service is also selected, we are firmly in the that associate's domain doing that particular action service
    

    if service is None:
        response = handle_open_chat(session_id, query, service_name, db_index, db_meta)
        return response
    
    if service in general_services:
        response = execute_general_service(session_id, query, service, db_index, db_meta, associate_name, specify)
        logger.info(f"General service response: {response}")
        return response
    
    
    #in the future , we just check if it is action , and thats it, so this service parametre can be removed in the future
    if service in action_services:

        service_initialized = False
        associate = True
        #we first check if the current query has is anythign in general service to potentially cancell this associate service operation
        #if that is not the case and  we reach  here,we check if the service name exists
        if service_name is not None:
            service_initialized = True
            service = service_name
            specify=True

        #since its already an action service and this is a associate is already selected and we are sure that the query is not for any genreal services
        #we can override the service and associate parameters to True
        #which menas we are firmly in the action service domain of that associate or its page
        

        response = execute_action_service(session_id, query, service, db_index, db_meta, associate, specify,associate_name,service_initialized=service_initialized)
        logger.info(f"Action service response: {response}")
        return response


    
        



