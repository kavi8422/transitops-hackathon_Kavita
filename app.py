from flask import Flask, request, jsonify
from flask_cors import CORS
import pyodbc

app = Flask(__name__)
CORS(app)

def get_db_connection():
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=localhost;'
        'DATABASE=TransitOps;'
        'Trusted_Connection=yes;'
    )
    return conn

@app.route('/')
def home():
    return "TransitOps API is running!"

@app.route('/vehicles', methods=['GET'])
def get_vehicles():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Vehicles")
    columns = [column[0] for column in cursor.description]
    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    return jsonify(results)

@app.route('/vehicles', methods=['POST'])
def add_vehicle():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO Vehicles (RegistrationNumber, VehicleName, Type, MaxLoadCapacity, AcquisitionCost)
        VALUES (?, ?, ?, ?, ?)
    """, data['RegistrationNumber'], data['VehicleName'], data['Type'], data['MaxLoadCapacity'], data.get('AcquisitionCost', 0))
    conn.commit()
    conn.close()
    return jsonify({"message": "Vehicle added successfully"}), 201
@app.route('/drivers', methods=['GET'])
def get_drivers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Drivers")
    columns = [column[0] for column in cursor.description]
    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    return jsonify(results)

@app.route('/drivers', methods=['POST'])
def add_driver():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO Drivers (Name, LicenseNumber, LicenseCategory, LicenseExpiryDate, ContactNumber)
        VALUES (?, ?, ?, ?, ?)
    """, data['Name'], data['LicenseNumber'], data.get('LicenseCategory', ''), data['LicenseExpiryDate'], data.get('ContactNumber', ''))
    conn.commit()
    conn.close()
    return jsonify({"message": "Driver added successfully"}), 201
# --- TRIPS ---

@app.route('/trips', methods=['GET'])
def get_trips():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Trips")
    columns = [column[0] for column in cursor.description]
    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    return jsonify(results)

@app.route('/trips', methods=['POST'])
def create_trip():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get vehicle details
    cursor.execute("SELECT MaxLoadCapacity, Status FROM Vehicles WHERE VehicleID = ?", data['VehicleID'])
    vehicle = cursor.fetchone()
    if not vehicle:
        conn.close()
        return jsonify({"error": "Vehicle not found"}), 404
    max_capacity, vehicle_status = vehicle

    # Get driver details
    cursor.execute("SELECT LicenseExpiryDate, Status FROM Drivers WHERE DriverID = ?", data['DriverID'])
    driver = cursor.fetchone()
    if not driver:
        conn.close()
        return jsonify({"error": "Driver not found"}), 404
    license_expiry, driver_status = driver

    # Validation checks
    if data['CargoWeight'] > float(max_capacity):
        conn.close()
        return jsonify({"error": "Cargo weight exceeds vehicle capacity"}), 400

    if vehicle_status != 'Available':
        conn.close()
        return jsonify({"error": "Vehicle is not available"}), 400

    if driver_status != 'Available':
        conn.close()
        return jsonify({"error": "Driver is not available"}), 400

    import datetime
    if license_expiry < datetime.date.today():
        conn.close()
        return jsonify({"error": "Driver's license has expired"}), 400

    # Create trip
    cursor.execute("""
        INSERT INTO Trips (Source, Destination, VehicleID, DriverID, CargoWeight, PlannedDistance, Status)
        VALUES (?, ?, ?, ?, ?, ?, 'Draft')
    """, data['Source'], data['Destination'], data['VehicleID'], data['DriverID'], data['CargoWeight'], data.get('PlannedDistance', 0))
    conn.commit()
    conn.close()
    return jsonify({"message": "Trip created successfully"}), 201

@app.route('/trips/<int:trip_id>/dispatch', methods=['POST'])
def dispatch_trip(trip_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT VehicleID, DriverID FROM Trips WHERE TripID = ?", trip_id)
    trip = cursor.fetchone()
    if not trip:
        conn.close()
        return jsonify({"error": "Trip not found"}), 404
    vehicle_id, driver_id = trip

    cursor.execute("UPDATE Trips SET Status = 'Dispatched' WHERE TripID = ?", trip_id)
    cursor.execute("UPDATE Vehicles SET Status = 'On Trip' WHERE VehicleID = ?", vehicle_id)
    cursor.execute("UPDATE Drivers SET Status = 'On Trip' WHERE DriverID = ?", driver_id)
    conn.commit()
    conn.close()
    return jsonify({"message": "Trip dispatched"}), 200

@app.route('/trips/<int:trip_id>/complete', methods=['POST'])
def complete_trip(trip_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT VehicleID, DriverID FROM Trips WHERE TripID = ?", trip_id)
    trip = cursor.fetchone()
    if not trip:
        conn.close()
        return jsonify({"error": "Trip not found"}), 404
    vehicle_id, driver_id = trip

    cursor.execute("UPDATE Trips SET Status = 'Completed', CompletedAt = GETDATE() WHERE TripID = ?", trip_id)
    cursor.execute("UPDATE Vehicles SET Status = 'Available' WHERE VehicleID = ?", vehicle_id)
    cursor.execute("UPDATE Drivers SET Status = 'Available' WHERE DriverID = ?", driver_id)
    conn.commit()
    conn.close()
    return jsonify({"message": "Trip completed"}), 200
@app.route('/drivers/available', methods=['GET'])
def get_available_drivers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DriverID, Name, LicenseExpiryDate, SafetyScore, Status
        FROM Drivers
        WHERE Status = 'Available' AND LicenseExpiryDate >= CAST(GETDATE() AS DATE)
        ORDER BY SafetyScore DESC
    """)
    columns = [column[0] for column in cursor.description]
    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    return jsonify(results)

@app.route('/vehicles/available', methods=['GET'])
def get_available_vehicles():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT VehicleID, RegistrationNumber, VehicleName, MaxLoadCapacity, Status
        FROM Vehicles
        WHERE Status = 'Available'
        ORDER BY MaxLoadCapacity DESC
    """)
    columns = [column[0] for column in cursor.description]
    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    return jsonify(results)
if __name__ == '__main__':
    app.run(debug=True)