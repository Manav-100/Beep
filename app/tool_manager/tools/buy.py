from app.tool_manager.base import base
class buy(base):

    @property
    def name(self):
        return "buy"

    @property
    def description(self):
        return "Handles user intent to purchase a service or product."

    @property
    def field_templates_to_use(self):
        return ["product", "product_service_description", "quantity", "price","confirmation"]

    @property
    def field_templates_required(self):
        return ["quantity", "price","confirmation"]
    



    def run(self, product: str, product_type: str, quantity: int, price: float) -> dict:
        return {
            "status": "purchased",
            "product": product,
            "product_type": product_type,
            "quantity": quantity,
            "price": price
        }