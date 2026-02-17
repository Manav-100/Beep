from transformers import GPT2LMHeadModel, GPT2Tokenizer
model_name = "gpt2"  
generation_model = GPT2LMHeadModel.from_pretrained(model_name)
tokenizer = GPT2Tokenizer.from_pretrained(model_name)
tokenizer.pad_token=tokenizer.eos_token


def generate_response(query, retrieved_documents, collection, model=generation_model, tokenizer=tokenizer):
    """
    Generate a response based on the query and retrieved documents.

    Args:
        query (str): User query.
        retrieved_documents (list): FAISS results with 'doc_id' and 'field'.
        collection: MongoDB collection to fetch the actual document content.
    Returns:
        str: Generated response.
    """
    output=[]
    context_chunks = []
    for doc in retrieved_documents:
        if doc["faiss_index"] == -1:
            continue
        full_doc = collection.find_one({"_id": doc["doc_id"]})
        if full_doc and doc["field"] in full_doc:
            field_text = full_doc[doc["field"]]
            if isinstance(field_text, str):
                context_chunks.append(field_text)

            context = " ".join(context_chunks)
        
            input_prompt = (
                            f"Context: The following is a conversation between a user and an AI assistant- respond with the response variable.\n"
                            f"User: {query}\n"
                            f"Response Variable: {context}\n"
                            f"AI:"
                        )

            inputs = tokenizer(input_prompt, return_tensors="pt", truncation=True,padding=True, max_length=1024)

            generated_output = model.generate(inputs["input_ids"], max_new_tokens=21,attention_mask=inputs["attention_mask"], num_return_sequences=1
                                              , do_sample=True, top_k=50, top_p=0.95, temperature=0.7)
            output=tokenizer.decode(generated_output[0], skip_special_tokens=True)
            decode_prompt=tokenizer.decode(inputs["input_ids"][0], skip_special_tokens=True)
            response=output[len(decode_prompt):]

    return response
