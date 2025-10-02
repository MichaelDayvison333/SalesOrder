from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

CORS(app)

ERP_PRODUCTS_URL = "https://hook.eu1.make.com/xph2bdcjy3y1gwqbr9wpad4eljxyrtaw"
ERP_CREATE_ORDER_URL = "https://hook.eu1.make.com/el3gkhyosruooadircdi996xora1j1jn"
ERP_CREATE_ORDER_ITEMS_URL = "https://hook.eu1.make.com/ea48m1idgu8lmkgsiun4bqzzfvqdt229"

def fetch_erp_products():
    """
    Fetch all products from the ERP system to enable product mapping.
    
    Returns:
        dict: Dictionary containing products data from ERP system
        
    Raises:
        Exception: If the API call fails or returns non-200 status code
    """
    try:
        # Log the API call attempt for debugging purposes
        logger.info(f"Fetching products from ERP API: {ERP_PRODUCTS_URL}")
        
        # Make GET request to ERP products endpoint
        response = requests.get(ERP_PRODUCTS_URL)
        
        # Check if the request was successful (status code 200)
        if response.status_code == 200:
            products_data = response.json()
            logger.info(f"Successfully fetched {len(products_data.get('products', []))} products from ERP")
            return products_data
        else:
            logger.error(f"Failed to fetch products. Status code: {response.status_code}, Response: {response.text}")
            raise Exception(f"ERP API returned status code {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        # Handle network-related errors (connection issues, timeouts, etc.)
        logger.error(f"Network error while fetching products: {str(e)}")
        raise Exception(f"Network error: {str(e)}")
    except json.JSONDecodeError as e:
        # Handle JSON parsing errors
        logger.error(f"JSON decode error while parsing products response: {str(e)}")
        raise Exception(f"Invalid JSON response from ERP API: {str(e)}")

def map_webshop_product_to_erp(webshop_product, erp_products):
    """
    Map a webshop product to the corresponding ERP product based on matching attributes.
    
    The webshop uses string product IDs with attribute arrays, while the ERP system
    uses numeric product IDs with structured attribute objects. We match products
    by comparing the attribute values.
    
    Args:
        webshop_product (dict): Product data from webshop containing productID and productAttributes
        erp_products (list): List of ERP products with their attributes
        
    Returns:
        int: ERP product ID if match found, None otherwise
    """
    # Extract webshop product attributes for comparison
    webshop_attributes = set(webshop_product.get('productAttributes', []))
    
    # Log the mapping attempt for debugging
    logger.info(f"Mapping webshop product {webshop_product.get('productID')} with attributes: {webshop_attributes}")
    
    # Iterate through all ERP products to find a match
    for erp_product in erp_products:
        erp_attributes = set()
        for attr in erp_product.get('productAttributes', []):
            erp_attributes.add(attr.get('attributeValue'))
        
        if webshop_attributes == erp_attributes:
            logger.info(f"Found match: webshop product {webshop_product.get('productID')} -> ERP product {erp_product.get('productID')}")
            return erp_product.get('productID')
    
    # Log when no match is found
    logger.warning(f"No ERP product found for webshop product {webshop_product.get('productID')} with attributes {webshop_attributes}")
    return None

def create_erp_order(customer_id, delivery_address, billing_address):
    """
    Create a new order in the ERP system.
    
    Args:
        customer_id (str): Customer identifier
        delivery_address (dict): Delivery address information
        billing_address (dict): Billing address information
        
    Returns:
        dict: Response from ERP API containing order details
        
    Raises:
        Exception: If the API call fails or returns error status
    """
    # Prepare the payload for ERP order creation API
    # Note: ERP expects 'countryIso' but webshop provides 'country_iso'
    order_payload = {
        "customerID": customer_id,
        "deliveryAddress": {
            "zip": delivery_address.get("zip"),
            "city": delivery_address.get("city"),
            "country": delivery_address.get("country"),
            "countryIso": delivery_address.get("country_iso"),
            "phone": delivery_address.get("phone"),
            "email": delivery_address.get("email")
        },
        "billingAddress": {
            "zip": billing_address.get("zip"),
            "city": billing_address.get("city"),
            "country": billing_address.get("country"),
            "countryIso": billing_address.get("country_iso"),
            "phone": billing_address.get("phone"),
            "email": billing_address.get("email")
        }
    }
    
    try:
        # Log the order creation attempt
        logger.info(f"Creating order in ERP for customer: {customer_id}")
        logger.debug(f"Order payload: {json.dumps(order_payload, indent=2)}")
        
        # Make POST request to ERP order creation endpoint
        response = requests.post(
            ERP_CREATE_ORDER_URL,
            json=order_payload,  # Send payload as JSON
            headers={'Content-Type': 'application/json'}  # Set appropriate content type
        )
        
        # Check if the request was successful
        if response.status_code == 200:
            order_response = response.json()
            logger.info(f"Successfully created order in ERP: {order_response}")
            return order_response
        else:
            logger.error(f"Failed to create order. Status code: {response.status_code}, Response: {response.text}")
            raise Exception(f"ERP order creation failed with status code {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error while creating order: {str(e)}")
        raise Exception(f"Network error during order creation: {str(e)}")
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error while parsing order response: {str(e)}")
        raise Exception(f"Invalid JSON response from ERP order API: {str(e)}")

def create_erp_order_items(order_id, order_items):
    """
    Create order items in the ERP system for a given order.
    
    Args:
        order_id (str): ERP order ID to associate items with
        order_items (list): List of order items with productId and quantity
        
    Returns:
        dict: Response from ERP API confirming order items creation
        
    Raises:
        Exception: If the API call fails or returns error status
    """
    # Prepare the payload for ERP order items creation API
    order_items_payload = {
        "orderId": order_id,
        "orderItems": order_items
    }
    
    try:
        logger.info(f"Creating {len(order_items)} order items for ERP order: {order_id}")
        logger.debug(f"Order items payload: {json.dumps(order_items_payload, indent=2)}")
        
        response = requests.post(
            ERP_CREATE_ORDER_ITEMS_URL,
            json=order_items_payload,  # Send payload as JSON
            headers={'Content-Type': 'application/json'}  # Set appropriate content type
        )
        
        if response.status_code == 200:
            items_response_text = response.text
            logger.info(f"Successfully created order items in ERP: {items_response_text}")
            return {"orderNumber": items_response_text, "status": "success"}
        else:
            logger.error(f"Failed to create order items. Status code: {response.status_code}, Response: {response.text}")
            raise Exception(f"ERP order items creation failed with status code {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error while creating order items: {str(e)}")
        raise Exception(f"Network error during order items creation: {str(e)}")
    except Exception as e:
        if "JSON" not in str(e):
            logger.error(f"Unexpected error while creating order items: {str(e)}")
            raise Exception(f"Unexpected error during order items creation: {str(e)}")

@app.route('/process-order', methods=['POST'])
def process_webshop_order():
    """
    Main endpoint to process webshop orders and create corresponding orders in ERP system.
    
    This endpoint receives a webshop order payload, maps products to ERP equivalents,
    creates an order in the ERP system, and then creates the associated order items.
    
    Returns:
        JSON response containing order ID and order number from ERP system
    """
    try:
        # Get JSON payload from the request
        webshop_payload = request.get_json()
        
        # Validate that we received JSON data
        if not webshop_payload:
            logger.error("No JSON payload received in request")
            return jsonify({"error": "No JSON payload provided"}), 400
        
        # Log the received payload for debugging
        logger.info(f"Received webshop order: {webshop_payload.get('orderID')}")
        logger.debug(f"Full payload: {json.dumps(webshop_payload, indent=2)}")
        
        # Extract required fields from webshop payload
        customer_id = webshop_payload.get('customerID')
        delivery_address = webshop_payload.get('deliveryAddress')
        billing_address = webshop_payload.get('billingAddress')
        webshop_order_items = webshop_payload.get('orderItems', [])
        
        # Validate required fields are present
        if not all([customer_id, delivery_address, billing_address]):
            logger.error("Missing required fields in webshop payload")
            return jsonify({"error": "Missing required fields: customerID, deliveryAddress, or billingAddress"}), 400
        
        logger.info("Step 1: Fetching ERP products for mapping")
        erp_products_data = fetch_erp_products()
        erp_products = erp_products_data.get('products', [])
        
        # Map webshop products to ERP products
        logger.info("Step 2: Mapping webshop products to ERP products")
        mapped_order_items = []
        
        # Process each webshop order item
        for webshop_item in webshop_order_items:
            erp_product_id = map_webshop_product_to_erp(webshop_item, erp_products)
            
            if erp_product_id:
                mapped_order_items.append({
                    "productId": erp_product_id,
                    "quantity": webshop_item.get('quantity')
                })
            else:
                logger.warning(f"Could not map webshop product {webshop_item.get('productID')} - skipping")
        
        # Check if we have any successfully mapped items
        if not mapped_order_items:
            logger.error("No webshop products could be mapped to ERP products")
            return jsonify({"error": "No products could be mapped to ERP system"}), 400
        
        # Create order in ERP system
        logger.info("Step 3: Creating order in ERP system")
        order_response = create_erp_order(customer_id, delivery_address, billing_address)
        
        erp_order_id = order_response.get('id')
        erp_order_number = order_response.get('orderNumber')
        
        if not erp_order_id:
            logger.error("ERP did not return order ID")
            return jsonify({"error": "ERP system did not return order ID"}), 500
        
        # Create order items in ERP system
        logger.info("Step 4: Creating order items in ERP system")
        items_response = create_erp_order_items(erp_order_id, mapped_order_items)
        
        # Prepare successful response
        success_response = {
            "success": True,
            "orderId": erp_order_id,
            "orderNumber": erp_order_number,
            "message": f"Successfully created order with {len(mapped_order_items)} items",
            "mappedItems": len(mapped_order_items),
            "totalItems": len(webshop_order_items)
        }
        
        # Log successful completion
        logger.info(f"Successfully processed webshop order {webshop_payload.get('orderID')} -> ERP order {erp_order_id}")
        
        # Return success response
        return jsonify(success_response), 200
        
    except Exception as e:
        # Handle any unexpected errors
        logger.error(f"Error processing webshop order: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint to verify server is running.
    
    Returns:
        JSON response indicating server status
    """
    return jsonify({
        "status": "healthy",
        "message": "Webshop to ERP integration server is running"
    }), 200

@app.route('/', methods=['GET'])
def root():
    """
    Root endpoint providing API documentation.
    
    Returns:
        JSON response with API usage information
    """
    return jsonify({
        "message": "Webshop to ERP Integration Server",
        "endpoints": {
            "/process-order": "POST - Process webshop order and create in ERP",
            "/health": "GET - Health check",
            "/": "GET - This documentation"
        },
        "usage": "Send POST request to /process-order with webshop order payload"
    }), 200

# Main application entry point
if __name__ == '__main__':
    # Log server startup
    logger.info("Starting Webshop to ERP Integration Server")
    
    # Run Flask application
    # host='0.0.0.0' allows access from any IP address
    # port=12001 uses the specified port for the runtime environment
    # debug=True enables debug mode for development
    app.run(host="0.0.0.0", port=12001, debug=True, use_reloader=False)