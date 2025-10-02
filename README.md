# Webshop to ERP Integration Server

This Flask application serves as an integration bridge between a webshop and an ERP system. It receives order payloads from the webshop and creates corresponding orders in the ERP system using the provided API endpoints.

## Features

- **Product Mapping**: Automatically maps webshop products to ERP products based on product attributes
- **Order Creation**: Creates orders in the ERP system with customer and address information
- **Order Items Management**: Adds order items to the created ERP order
- **Error Handling**: Comprehensive error handling and logging throughout the integration process
- **CORS Support**: Enabled for cross-origin requests
- **Detailed Logging**: Extensive logging for debugging and monitoring

## API Endpoints

### POST /process-order
Processes a webshop order and creates corresponding order in ERP system.

**Request Body:**
```json
{
  "orderID": "ab1235xc",
  "customerID": "1234567890",
  "deliveryAddress": {
    "zip": "54321",
    "city": "Stockholm",
    "country": "Sweden",
    "country_iso": "SE",
    "phone": "+46701234567",
    "email": "myemail@test.se"
  },
  "billingAddress": {
    "zip": "54322",
    "city": "Malmö",
    "country": "Sweden",
    "country_iso": "SE",
    "phone": "+46701234567",
    "email": "myotheremail@test.se"
  },
  "orderItems": [
    {
      "productID": "1234567891",
      "productAttributes": ["Std330", "bpani"],
      "quantity": 12320
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "orderId": "dc00e02624e0",
  "orderNumber": "SW-88",
  "message": "Successfully created order with 3 items",
  "mappedItems": 3,
  "totalItems": 3
}
```

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

## ERP System Integration

The application integrates with the following ERP API endpoints:

1. **Products Endpoint**: `GET https://hook.eu1.make.com/xph2bdcjy3y1gwqbr9wpad4eljxyrtaw`
   - Retrieves list of available products for mapping

2. **Order Creation**: `POST https://hook.eu1.make.com/el3gkhyosruooadircdi996xora1j1jn`
   - Creates a new order in the ERP system

3. **Order Items**: `POST https://hook.eu1.make.com/ea48m1idgu8lmkgsiun4bqzzfvqdt229`
   - Adds items to an existing order

## Product Mapping Logic

The application maps webshop products to ERP products by comparing product attributes:

- **Webshop**: Products have string IDs and attribute arrays
- **ERP**: Products have numeric IDs and attribute objects
- **Mapping**: Matches products when attribute sets are identical

Example mapping:
- Webshop product with attributes `["Std330", "bpani"]` maps to ERP product ID `1001`

## Installation and Setup

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Server:**
   ```bash
   python app.py
   ```

3. **Server Configuration:**
   - Host: `0.0.0.0` (accepts connections from any host)
   - Port: `12001`
   - Debug: Enabled for development

## Dependencies

- **Flask 2.3.3**: Web framework
- **requests 2.31.0**: HTTP library for API calls
- **flask-cors 4.0.0**: CORS support

## Testing

The application includes comprehensive testing capabilities:

1. **Integration Test**: Tests the complete flow from webshop payload to ERP order creation
2. **Individual Component Tests**: Each function can be tested independently
3. **Test Payload**: Sample webshop order provided in `test_payload.json`

### Running Tests

```bash
# Test the complete integration flow
python test_server.py

# Or test individual components using Python
python -c "import app; # test individual functions"
```

## Error Handling

The application includes robust error handling for:

- **Network Errors**: Connection issues with ERP APIs
- **Validation Errors**: Invalid payload structure or missing fields
- **Mapping Errors**: Products that cannot be mapped between systems
- **ERP API Errors**: Non-200 responses from ERP endpoints

## Logging

Comprehensive logging is implemented throughout the application:

- **INFO**: Successful operations and progress updates
- **ERROR**: Error conditions and failures
- **DEBUG**: Detailed information for troubleshooting

## Architecture

The application follows a modular architecture:

1. **Product Mapping Module**: Handles webshop to ERP product mapping
2. **ERP Integration Module**: Manages API calls to ERP system
3. **Order Processing Module**: Orchestrates the complete order flow
4. **Error Handling Module**: Centralized error management
5. **Logging Module**: Structured logging throughout the application

## Security Considerations

- **Input Validation**: All incoming payloads are validated
- **Error Sanitization**: Error messages don't expose sensitive information
- **CORS Configuration**: Properly configured for cross-origin requests
- **API Key Management**: Ready for API key integration if required

## Production Deployment

For production deployment, consider:

1. **Environment Variables**: Move configuration to environment variables
2. **HTTPS**: Enable SSL/TLS encryption
3. **Authentication**: Add API key or token-based authentication
4. **Rate Limiting**: Implement rate limiting for API endpoints
5. **Monitoring**: Add application performance monitoring
6. **Load Balancing**: Configure load balancing for high availability

## Troubleshooting

Common issues and solutions:

1. **Port Already in Use**: Change the port number in `app.py`
2. **ERP API Timeouts**: Check network connectivity and ERP system status
3. **Product Mapping Failures**: Verify attribute values match between systems
4. **CORS Issues**: Ensure CORS is properly configured for your domain

## Support

For issues or questions regarding this integration:

1. Check the application logs for detailed error information
2. Verify ERP API endpoints are accessible
3. Ensure webshop payload format matches expected structure
4. Test individual components to isolate issues