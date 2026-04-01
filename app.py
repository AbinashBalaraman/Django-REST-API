from flask import Flask,jsonify,request
from requests import Response

app = Flask(__name__)
@app.route('/')
def main():
   return "Hello from restapi!"
@app.route('/drinks')
def drinks():
    return "List of drinks"

@app.route('/whurl', methods=['POST'])
def wh_receiv():
    print("=== WEBHOOK RECEIVED ===")
    
    # Get JSON data from request
    webhook_data = request.get_json()
    
    print(f"Data: {webhook_data}")
    print("=== PROCESSING COMPLETED ===")
    
    return jsonify({
        "status": "success", 
        "final": webhook_data
    }), 200
@app.route('/whurl/', methods=['POST'])
def wh_receive():
    print("=== WEBHOOK RECEIVED ===")
    
    # Get JSON data from request
    webhook_data = request.get_json()
    
    print(f"Data: {webhook_data}")
    print("=== PROCESSING COMPLETED ===")
    
    return jsonify({
        "status": "success", 
        "final": webhook_data
    }), 200
if __name__ == "__main__":
    app.run(debug=True)

