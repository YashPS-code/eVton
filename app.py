from flask import Flask, jsonify, request, render_template
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Initialize data storage
gluco_data = {
    'status': 'active',
    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    'distance': 0,
    'detected': 0
}

# ============== WEB ROUTES ==============

@app.route('/')
def main():
    """Main landing page"""
    return render_template('main.html')


@app.route('/check', methods=['GET'])
def check_page():
    """Dashboard/check page"""
    return render_template('check.html', miner_data=gluco_data)


@app.route('/notFound', methods=['GET'])
def not_found_page():
    """404 page"""
    return render_template('notFound.html')


@app.route('/instructions', methods=['GET'])
def instructions_page():
    """How to use page"""
    return render_template('how_to_use.html')


# ============== API ROUTES ==============

@app.route('/data', methods=['POST'])
def receive_data():
    """Endpoint to receive POST data from ESP32"""
    global gluco_data
    
    try:
        data = request.get_json()

        if data is None:
            return jsonify({"error": "No JSON data received"}), 400

        # Extract fields safely with validation
        dist = data.get('distance', 0)
        detected = data.get('detected', 0)

        # Validate data types
        try:
            dist = float(dist)
            detected = int(detected)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid data format"}), 400

        # Update the global dictionary
        gluco_data.update({
            'distance': dist,
            'detected': detected,
            'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'status': 'active'
        })

        print(f"📊 Data received: distance={dist}, detected={detected}")
        
        return jsonify({
            "message": "Data received successfully", 
            "data": gluco_data
        }), 200

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({"error": f"Error processing request: {str(e)}"}), 400


@app.route('/data', methods=['GET'])
def get_data():
    """GET route to check latest data"""
    return jsonify(gluco_data), 200


# ============== ERROR HANDLERS ==============

@app.errorhandler(404)
def page_not_found(error):
    """Handle 404 errors"""
    return render_template('notFound.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({"error": "Internal server error"}), 500


# ============== RUN APP ==============

if __name__ == '__main__':
    # Get environment variables with defaults
    host = os.environ.get('SERVER_HOST', '0.0.0.0')
    port = int(os.environ.get('SERVER_PORT', 5000))  # Convert to int
    debug = os.environ.get('FLASK_DEBUG', 'True') == 'True'
    
    print(f"🚀 Starting server on {host}:{port}")
    print(f"🔍 Debug mode: {debug}")
    
    app.run(host=host, port=port, debug=debug)