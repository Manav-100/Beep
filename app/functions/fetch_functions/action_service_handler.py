# query_handler.py
from app.functions.top_k_retriever import retrieve_similar_documents
from app.functions.faiss_index_generator import build_faiss_index
from koode_5.app.functions.fetch_functions.context_fetching import fetch_context
from app.generation_models.mistral_7B import generate_response
from app.session_management.context_chatting import add_context_to_session,get_session_data
from app.functions.word_importance import word_importance
import statistics,logging


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
logger.addHandler(logging.StreamHandler())



def handle_service(query_text, service, session_id, **kwargs):

    collection = kwargs.get("collection",None)
    associate_name = kwargs.get("associate_name",None)
    enriched_data = kwargs.get("enriched_data",None)
    field_index = kwargs.get("field_index",None)
    field_meta = kwargs.get("field_meta",None)
    embedding_dim = kwargs.get("embedding_dim",None)
    specify=kwargs.get("specify",False)

  


    
    



    add_context_to_session(session_id,query_text,role="user",associate_name=associate_name,service_name=service)

    

    content_index, content_meta = build_faiss_index(enriched_data, embedding_dim, type="content")
    top_k_content = retrieve_similar_documents(query_text, content_index, content_meta, top_k=5)
    score_list=[]
    for items in top_k_content:
        score_list.append(items.get("score"))

    logger.info(f"score_list:{score_list}")

    avg_score=statistics.mean(score_list)
    logger.info(f"average_score:{avg_score}")

    if avg_score<0.69:

        response="Could you specify more your query more.."
        add_context_to_session(session_id,response,role="assistant",associate_name=associate_name,service_name=service,chat_in_line=query_text)
        return response
    
    
   
    
    context=fetch_context(top_k_content,collection)
    response=f"Here are the top 5 relevant documents fetched-{context}"
    content_responded=True
    add_context_to_session(session_id,response,role="assistant",content_responded=content_responded,associate_name=associate_name,service_in_line=service)

    return response
    
    

    
