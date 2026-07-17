from flask import Flask, jsonify, send_from_directory
import os
import asyncio
from publish_pulse import publish_results

app = Flask(__name__, static_folder='frontend', static_url_path='')

@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return "File not found", 404

@app.route('/api/generate_report', methods=['POST'])
def api_generate_report():
    try:
        # Run the async publish_results function in a synchronous context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(publish_results())
        loop.close()
        
        if result and result.get("success"):
            return jsonify({"status": "success", "message": "Report generated and emailed successfully!"}), 200
        else:
            return jsonify({"status": "error", "message": result.get("error", "Unknown error")}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    # Run the Flask app on port 8000
    app.run(host='0.0.0.0', port=8000, debug=True)
