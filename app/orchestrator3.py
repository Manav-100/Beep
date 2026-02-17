from app.session_management.context_chatting import add_context_to_session, get_session_data, create_session
from app.models.open_ai import generate_response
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
      
    


def handle_with_associate(query, service_name, session_id, associate_name,db_index,db_meta,service_in_line,chat_in_line):

    logger.info(f"Associate selected: '{associate_name}'")
    response=generate_response(query,associate_name=associate_name)
    return response


    
        



