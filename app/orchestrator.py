from app.session_management.context_chatting import add_context_to_session, get_session_data, create_session
from app.action.query_handler import  select_service,list_associates
from app.action.do_general_service import service_associate,service_exit_chat,service_start_chat
from app.action.do_action_service import service_action
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
logger.addHandler(logging.StreamHandler())


def orchestrator(query, associate_name, service_name, session_id, embedding_dim, db_index, db_meta):
    logger.info(f"Orchestrator called with associate='{associate_name}', service='{service_name}'")

    if associate_name is None:
        return handle_no_associate(query, service_name, session_id, embedding_dim, db_index, db_meta)

    # Associate is selected
    return handle_with_associate(query, service_name, session_id, embedding_dim, associate_name,db_index,db_meta)


def handle_no_associate(query, service_name, session_id, embedding_dim, db_index, db_meta):

    #what i should implement next is for users query after sucessfull action services to be stored seperateeley in teh session, so that if the user were to change the associate or something the smae query can be used to 
    #perform the same actiion function. this might be the most important feature of this system
    # If service selected but no associate

   
    #in the future must make associate home to and use home for exclusiveley hopepage operaitons and browsing and it will interfere with change less
    #when there are more action services, need to find a difference between changing service and changing associates
   

    if service_name=="CHANGE":
        _,_,_,_,_,_,_,in_line,chat_in_line=get_session_data(session_id)
        if in_line is not None:
            service_name=in_line
            response=service_associate(session_id,chat_in_line,db_index,db_meta,in_line=in_line)
            return response
        #this is for cases when the in line is none because the user has done list associates with "associate" or explain with "start" when an associate had been selected
        else:
            associate_response=service_associate(session_id, query,in_line=service_name, db_index=db_index, db_meta=db_meta)
            _,_,_,_,associate_name,_,_,_,_=get_session_data(session_id)
            if associate_name is not None:


                service_response = select_service(session_id, query, embedding_dim, db_meta=db_meta)
                _,_,_,_,_,service_name,_,_,_=get_session_data(session_id)

                #check if the query has some action service specified
                #if yes select the associate with action  service in line and return both the action service response and the associate response
                if service_name=="FETCH":
                    #First if there is a valid associate selected in the query
                    action_response=service_action(session_id, query, associate_name, "FETCH", embedding_dim)
                    _,_,_,content_responded,associate_name,_,_,_,_=get_session_data(session_id)
                    if content_responded:
                        response=associate_response+"\n"+action_response
                    else:
                        response=associate_response+"\n"+service_response
                    return response
                
                elif service_name == "EXIT":
                    service_exit_chat()
                    return "Feel Free to let me know what else you would like to do"


            #if no action service is detected, select the associate with no action service in line
            return associate_response


    # First query scenario — try to detect associate and service
    logger.info(f"query text:{query}")
    associate_response = service_associate(session_id, query, db_index, db_meta)
    logger.info(f"Associate detection response: {associate_response}")
    _, _, _, _, associate_name, _,_,_,_ = get_session_data(session_id)

    service_response = select_service(session_id, query, embedding_dim, db_meta=db_meta,associate_name=associate_name)
    logger.info(f"Service detection response: {service_response}")

    # Refresh session data after detection
    _, _, _, _, associate_name, service_name,_ ,_,_= get_session_data(session_id)

    logger.info(f"Current Associate:{associate_name}")
    logger.info(f"Current Service:{service_name}")



    #if associate if found service if found, then execute if its action service, else return just the associate
    if associate_name:
        if service_name == "FETCH":
            return service_action(session_id, query, associate_name, service_name, embedding_dim, specify=False)

        # Other service or no currently no service
        return associate_response
    
    #if associate is not found and service is found, then execute the error messagage to select an associate if service is action service, 
    #if service is associate , let the user select the associate
    #if its neither of that , ie- not action service or to selct an associate with CHANGE, go to start_chat
    if service_name == "FETCH":
        context=list_associates(db_meta)
        response = f"Please select an associate to fetch from!\n{context}"
        add_context_to_session(session_id, response,role="assistant", service_name="CHANGE",in_line=service_name,chat_in_line=query)
        return response
    
    if service_name =="CHANGE":
        return service_response

    else:
        # exit_chat or unknown service → exit
        return service_start_chat(query,service_name="START",session_id=session_id)

   






def handle_with_associate(query, service_name, session_id, embedding_dim, associate_name,db_index,db_meta):
    logger.info(f"Associate selected: '{associate_name}'")

    #when associate name exists, the service has to a be 1) an action service , 2) a start_chart triggered by the end of an action service ,3)None when the action serive on the associate has  not been selected
    

    #when an associate is selected, check what action service it is fisrt- because if an action service was executed, it would have been start_chat
    #this is a substitute for checking action services.ie. action services are checked first see if it has responded or if it is just selected
    if service_name == "FETCH":
        #this check for exit makes sure that , the if an associate is selected and an action is not being able to be completed, there is an option to exit  the service and assosciate ,if the query has intent of exit 
        #this makes it so that a user cant change action services when an action service is selected, that is something to think about when there are more action services
        #should make it so that there are two categories of servies- action- with all the agentic services and natural- with all the services that manipulates the states in between like selection of an associate,exit etc
        #There should be a service called 'change ' which would be what implements the changing of assosciates or services

        service=select_service(session_id, query, embedding_dim, associate_name=associate_name,session_update=False,specify=True)
        if service == "EXIT":
            service_exit_chat()
            return "Feel Free to let me know what else you would like to do"
        

        elif service=="ASSOCIATE":
            response=list_associates(db_meta)
            add_context_to_session(session_id, response,role="assistant",service_name="CHANGE")
            return response


        elif service=="CHANGE":
            service_associate(session_id,query,db_index,db_meta,in_line=service_name,specify=True)

        else:
            return service_action(session_id, query, associate_name, "FETCH", embedding_dim, specify=True)
       
    
    #this is the case in which an associate has been selected but a service has not
    elif service_name==None:
        service_response=select_service(session_id, query, embedding_dim, associate_name=associate_name,db_meta=db_meta)
        _, _, _, _, _, detected_service,_,_,_= get_session_data(session_id)
        

        #when assosciate is selected only action services are allowed, other than that are the options to change associate or exit
        if detected_service == "FETCH":
            return service_action(session_id, query, associate_name, "FETCH", embedding_dim, specify=False)

        elif detected_service=="CHANGE":
            return service_associate(session_id,query,db_index,db_meta,specify=True)

        elif detected_service == "ASSOCIATE":
            return service_response

        elif detected_service == "EXIT":
            service_exit_chat()
            return "Feel Free to let me know what else you would like to do"
        
        else:
            logger.warning(f"Unhandled detected service '{detected_service}', exiting.")
            return service_exit_chat()

    #start chat is the service that happens when a action service has done executing
    #from there , there should be the oppurtunity to change associate, do a new action service and to exit chat
    #when an associate is selected , it would be better if there is no option to select another associate and all you could do was to exit the associate,so that is what we would do
    elif service_name=="START":
        _, _, _, _, _, _, previous_action, _,_= get_session_data(session_id)
        in_line=None
        if previous_action is not None:
            in_line=previous_action

        detected_service=select_service(session_id, query, embedding_dim, associate_name=associate_name,session_update=False,specify=True)

        #when associate is selected and  system is chatting, first check if the new query refers an action service
        if detected_service == "FETCH":
            return service_action(session_id, query, associate_name, "FETCH", embedding_dim, specify=False)
        
        #here since this block only executes after a service has been executed, we let the user change the associate with service in line
        elif detected_service== "CHANGE":
            return service_associate(session_id,query,db_index,db_meta,in_line=in_line)

        elif detected_service=="ASSOCIATE":
            add_context_to_session(session_id, "Going to home Page",role="assistant",service_name="CHANGE",in_line=in_line)
            return list_associates(db_meta)

        elif detected_service == "EXIT":
            service_exit_chat()
            return "Feel Free to let me know what else you would like to do"
        #change action service is growing more and more important as here it could make change the action service with the same associate or change the associate with the same action service
        #there should be an opposite of in_line which stores the previous action service, so that it can be used when current action service is change
        #when an associate is selected and you are currently chatting in start_chat , anything other than a valid action service for that associate and exit will just make you chat more in start_chat
        # should note that , start chat only happens with an associate selected, if an action is completed, so the generation model has context to chat from the completed action 
        else:
            #currently we wil just set the case to start_chat when its not an action service or exit or change
            logger.info("Starting chat after content responded")
            return service_start_chat(query,"START",session_id)


    
        
    else:
        logger.warning(f"Unhandled detected service '{detected_service}', exiting.")
        return service_exit_chat()


