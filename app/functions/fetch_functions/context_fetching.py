import logging
logger = logging.getLogger("context_fetch")

def fetch_context(top_k_content_results, collection):

    if not top_k_content_results:
        logger.warning("No relevant documents found!")
        return None  # Safely return None
    
    context=""

    for result in top_k_content_results:
        if result["score"]<0.79:
            continue
        else:
            logger.info("Fetching context...")    
            field = result["field"]
            record = collection.find_one({"_id":result["doc_id"]})
            logger.info(f"record data:{record.get(field)}") 
            #if record is not None:
            context = context+f"\n {record.get(field, None)}"
            logger.info(context)

    if context=="":
        return None
    else:
        return context
