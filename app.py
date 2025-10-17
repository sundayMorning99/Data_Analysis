from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import sqlite3
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

DB_PATH = 'titanic.db'
CSV_URL = "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"

def init_db():
    """Initialize database with Titanic data"""
    if not os.path.exists(DB_PATH):
        print("Downloading titanic dataset...")
        df = pd.read_csv(CSV_URL)
        conn = sqlite3.connect(DB_PATH)
        df.to_sql('passenger', conn, if_exists='replace', index=False)
        conn.close()
        print(f"Database initialized with {len(df)} records")

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize database on startup
init_db()

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        "message": "Titanic Analysis API",
        "endpoints": {
            "GET /api/passengers": "Get all passengers with optional filters",
            "GET /api/stats": "Get overall statistics",
            "GET /api/survival-by-class": "Get survival rates by class",
            "GET /api/survival-by-gender": "Get survival rates by gender",
            "GET /api/age-distribution": "Get age distribution stats",
            "GET /api/passengers/<id>": "Get specific passenger by ID"
        }
    })


@app.route('/api/passengers', methods=['GET'])
def get_passengers():
    """Get passengers with optional filtering"""
    conn = get_db()

    pclass = request.args.get('class', type=int)
    sex = request.args.get('sex')
    survived = request.args.get('survived', type=int)
    limit = request.args.get('limit', default=100, type=int)

    query = "SELECT * FROM passenger WHERE 1=1"
    params = []

    if pclass:
        query += " AND Pclass = ?"
        params.append(pclass)
    if sex:
        query += " AND Sex = ?"
        params.append(sex)
    if survived is not None:
        query += " AND Survived = ?"
        params.append(survived)
    
    query += f" LIMIT {limit}"

    result = pd.read_sql_query(query, conn, params=params)
    conn.close()

    return jsonify({
        "count": len(result),
        "passengers": result.to_dict('records')  
    })

@app.route('/api/passengers/<int:passenger_id>', methods=['GET'])
def get_passenger(passenger_id):
    """Get specific passenger by ID"""
    conn = get_db()
    query = "SELECT * FROM passenger WHERE PassengerId = ?"
    result = pd.read_sql_query(query, conn, params=[passenger_id])
    conn.close()

    if len(result) == 0:
        return jsonify({"error": "Passenger not found"}), 404
    return jsonify(result.to_dict('records')[0])

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get overall statistics"""  
    conn = get_db()

    query = """
    SELECT 
        COUNT(*) as total_passengers, 
        ROUND(AVG(Survived) * 100, 1) as survival_rate, 
        ROUND(AVG(Age), 1) as avg_age,
        ROUND(AVG(Fare), 2) as avg_fare, 
        MIN(Age) as youngest, 
        MAX(Age) as oldest,  
        MIN(Fare) as cheapest_fare,
        MAX(Fare) as most_expensive_fare
    FROM passenger
    WHERE Age IS NOT NULL AND Fare IS NOT NULL
    """

    result = pd.read_sql_query(query, conn)
    conn.close()

    return jsonify(result.to_dict('records')[0])

@app.route('/api/survival-by-class', methods=['GET'])  
def survival_by_class():
    """Get survival rates by passenger class"""
    conn = get_db()

    query = """
    SELECT Pclass, COUNT(*) as total, SUM(Survived) as survived, ROUND(AVG(Survived) * 100, 1) as survival_rate
    FROM passenger
    GROUP BY Pclass
    ORDER BY Pclass
    """

    result = pd.read_sql_query(query, conn)
    conn.close()

    return jsonify(result.to_dict('records'))

@app.route('/api/survival-by-gender', methods=['GET'])
def survival_by_gender():
    """Get survival rates by gender"""
    conn = get_db()

    query = """
    SELECT Sex, COUNT(*) as total, SUM(Survived) as survived, ROUND(AVG(Survived) * 100, 1) as survival_rate
    FROM passenger 
    GROUP BY Sex
    """

    result = pd.read_sql_query(query, conn)  
    conn.close()

    return jsonify(result.to_dict('records'))  

@app.route('/api/age-distribution', methods=['GET'])
def age_distribution():
    """Get age distribution and survival"""
    conn = get_db()
    
    query = """
    SELECT 
        CASE 
            WHEN Age < 18 THEN '0-17'
            WHEN Age < 30 THEN '18-29'
            WHEN Age < 50 THEN '30-49'
            ELSE '50+'
        END as age_group,
        COUNT(*) as total,
        SUM(Survived) as survived,
        ROUND(AVG(Survived) * 100, 1) as survival_rate
    FROM passenger
    WHERE Age IS NOT NULL
    GROUP BY age_group
    ORDER BY 
        CASE
            WHEN Age < 18 THEN 1
            WHEN Age < 30 THEN 2
            WHEN Age < 50 THEN 3
            ELSE 4
        END
    """
    
    result = pd.read_sql_query(query, conn)
    conn.close()
    
    return jsonify(result.to_dict('records'))

@app.route('/api/survival-detailed', methods=['GET'])
def survival_detailed():
    """Get detailed survival breakdown by class and gender"""
    conn = get_db()

    query = """
    SELECT Pclass, Sex, COUNT(*) as total, SUM(Survived) as survived, ROUND(AVG(Survived) * 100, 1) as survival_rate
    FROM passenger
    GROUP BY Pclass, Sex
    ORDER BY Pclass, Sex
    """

    result = pd.read_sql_query(query, conn)
    conn.close()

    return jsonify(result.to_dict('records'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)