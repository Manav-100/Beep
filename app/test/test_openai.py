from app.models.open_ai import generate_response
if __name__ == "__main__":
    query="find a restaurant that serves chinese food"
    generate_response(query)