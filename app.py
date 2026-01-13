from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# In-memory storage (Note: In a real production app, use a database like SQLite/PostgreSQL)
# We use a dictionary to simulate state.
app_state = {
    "members": [],    # List of names
    "expenses": [],   # Log of transactions
    "balances": {}    # Current net balance {name: amount}
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/reset', methods=['POST'])
def reset():
    app_state["members"] = []
    app_state["expenses"] = []
    app_state["balances"] = {}
    return jsonify({"status": "success", "message": "Group reset successfully"})

@app.route('/api/members', methods=['GET', 'POST'])
def manage_members():
    if request.method == 'POST':
        data = request.json
        name = data.get('name', '').strip().capitalize()
        
        if not name:
            return jsonify({"error": "Name cannot be empty"}), 400
        if name in app_state["members"]:
            return jsonify({"error": "Member already exists"}), 400
            
        app_state["members"].append(name)
        app_state["balances"][name] = 0.0
        return jsonify({"status": "success", "members": app_state["members"]})
    
    return jsonify({"members": app_state["members"]})

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    data = request.json
    payer = data.get('payer')
    amount = float(data.get('amount', 0))
    description = data.get('description')
    # involved_members is a list of names
    involved_members = data.get('involved_members', []) 

    if not payer or amount <= 0 or not involved_members:
        return jsonify({"error": "Invalid expense data"}), 400

    # 1. Record the Transaction
    expense_record = {
        "payer": payer,
        "amount": amount,
        "description": description,
        "for": involved_members
    }
    app_state["expenses"].append(expense_record)

    # 2. Update Balances (The Core Logic)
    # The payer gets positive credit for the full amount
    app_state["balances"][payer] += amount

    # The amount is split equally among those involved
    split_amount = amount / len(involved_members)
    
    for member in involved_members:
        if member in app_state["balances"]:
            app_state["balances"][member] -= split_amount

    return jsonify({"status": "success"})

@app.route('/api/data', methods=['GET'])
def get_data():
    """Returns all necessary data to render the dashboard"""
    # Calculate simplified debts (Who pays whom)
    # This is a naive implementation of debt simplification for display
    return jsonify({
        "members": app_state["members"],
        "expenses": app_state["expenses"],
        "balances": app_state["balances"]
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)