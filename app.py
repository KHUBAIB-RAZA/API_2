from flask import Flask, request, jsonify
from api_utils.model_loader import load_model, load_scaler, load_indexers
from api_utils.inference import run_inference
from api_utils.explainable_inference import run_explainable_inference

app = Flask(__name__)

# Load model and preprocessing objects once at startup
model = load_model()
scaler_params = load_scaler()
indexers = load_indexers()

@app.route('/')
@app.route('/home')
@app.route('/index')
def index():
    return {"success": True, "data": "Hello world"}

@app.route('/prediction', methods=["POST"])
def predictions():
    user_input = request.get_json()
    try:
        print(f"Prediction request: {user_input}")
        result = run_inference(user_input, model, scaler_params, indexers)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, 'error': str(e)}), 400

@app.route('/explanation', methods=["POST"])
def explanations():
    user_input = request.get_json()
    try:
        print(f"Explanation request: {user_input}")
        result = run_explainable_inference(user_input, model, scaler_params, indexers)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, 'error': str(e)}), 400

# === FIXED ENDPOINT ===
@app.route('/gas-ratios', methods=["POST"])
def gas_ratios():
    user_input = request.get_json()
    
    # ✅ FIX: Use lowercase keys exactly as they appear in your JSON mapping
    target_gases = ["co2", "ch4", "nox"]
    
    results = {}
    grand_total = 0.0
    
    try:
        print(f"Ratio request for {user_input.get('country')}, {user_input.get('sector')}, {user_input.get('year')}")

        for gas in target_gases:
            current_input = user_input.copy()
            current_input['gas'] = gas  # This now passes "co2" (valid) instead of "CO2" (invalid)
            
            inference_result = run_inference(current_input, model, scaler_params, indexers)
            total = inference_result['total_emissions']
            
            results[gas] = total
            grand_total += total

        ratios = {}
        if grand_total > 0:
            for gas, amount in results.items():
                ratios[gas] = amount / grand_total
        else:
            ratios = {gas: 0.0 for gas in target_gases}
            
        response_data = {
            "ratios": ratios,
            "absolute_emissions": results,
            "grand_total": grand_total
        }

        return jsonify({"success": True, "data": response_data})

    except Exception as e:
        print("Error in gas-ratios: ", e)
        return jsonify({"success": False, 'error': str(e)}), 400

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)