import os
from flask import (
    Flask,
    request,
    jsonify,
    render_template,
    redirect,
    url_for,
    flash,
)
from flask_sqlalchemy import SQLAlchemy

# ================================
# CONFIGURACIÓN FLASK + BD
# ================================

app = Flask(__name__)
app.secret_key = "super-secret-key"  # solo para mensajes flash

# Si existe la variable de entorno DATABASE_URI (docker-compose), la usamos
DATABASE_URI = os.getenv(
    "DATABASE_URI",
    "mysql+pymysql://root:root@localhost:3306/DeliveryAgencyDB",
)

app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ================================
# MODELOS (5 TABLAS) EN app.py
# ================================


class Customer(db.Model):
    __tablename__ = "Customer"

    CustomerID = db.Column(db.String(10), primary_key=True)
    FirstName = db.Column(db.String(50), nullable=False)
    LastName = db.Column(db.String(50), nullable=False)
    Email = db.Column(db.String(50), nullable=False)
    Phone = db.Column(db.String(20), nullable=False)
    Address = db.Column(db.String(100), nullable=False)

    def to_dict(self):
        return {
            "CustomerID": self.CustomerID,
            "FirstName": self.FirstName,
            "LastName": self.LastName,
            "Email": self.Email,
            "Phone": self.Phone,
            "Address": self.Address,
        }


class Status(db.Model):
    __tablename__ = "Status"

    StatusID = db.Column(db.String(10), primary_key=True)
    StatusName = db.Column(db.String(50), nullable=False)
    IsActive = db.Column(db.String(10), nullable=False)
    Description = db.Column(db.String(100), nullable=False)

    def to_dict(self):
        return {
            "StatusID": self.StatusID,
            "StatusName": self.StatusName,
            "IsActive": self.IsActive,
            "Description": self.Description,
        }


class Courier(db.Model):
    __tablename__ = "Courier"

    CourierID = db.Column(db.String(10), primary_key=True)
    FirstName = db.Column(db.String(50), nullable=False)
    LastName = db.Column(db.String(50), nullable=False)
    Email = db.Column(db.String(50), nullable=False)
    Phone = db.Column(db.String(20), nullable=False)
    VehicleType = db.Column(db.String(50), nullable=True)

    def to_dict(self):
        return {
            "CourierID": self.CourierID,
            "FirstName": self.FirstName,
            "LastName": self.LastName,
            "Email": self.Email,
            "Phone": self.Phone,
            "VehicleType": self.VehicleType,
        }


class Delivery(db.Model):
    __tablename__ = "Delivery"

    DeliveryID = db.Column(db.String(10), primary_key=True)
    CourierID = db.Column(
        db.String(10), db.ForeignKey("Courier.CourierID"), nullable=False
    )
    StatusID = db.Column(
        db.String(10), db.ForeignKey("Status.StatusID"), nullable=False
    )
    Notes = db.Column(db.String(50))
    RequestDate = db.Column(db.Date, nullable=False)
    DeliveryDate = db.Column(db.Date)

    def to_dict(self):
        return {
            "DeliveryID": self.DeliveryID,
            "CourierID": self.CourierID,
            "StatusID": self.StatusID,
            "Notes": self.Notes,
            "RequestDate": self.RequestDate.isoformat()
            if self.RequestDate
            else None,
            "DeliveryDate": self.DeliveryDate.isoformat()
            if self.DeliveryDate
            else None,
        }


class Package(db.Model):
    __tablename__ = "Package"

    PackageID = db.Column(db.String(10), primary_key=True)
    SenderID = db.Column(
        db.String(10), db.ForeignKey("Customer.CustomerID"), nullable=False
    )
    RecipientID = db.Column(
        db.String(10), db.ForeignKey("Customer.CustomerID"), nullable=False
    )
    DeliveryID = db.Column(
        db.String(10), db.ForeignKey("Delivery.DeliveryID"), nullable=False
    )
    Weight = db.Column(db.Numeric(5, 2), nullable=False)
    Dimensions = db.Column(db.String(25), nullable=False)
    Category = db.Column(db.String(35), nullable=False)

    def to_dict(self):
        return {
            "PackageID": self.PackageID,
            "SenderID": self.SenderID,
            "RecipientID": self.RecipientID,
            "DeliveryID": self.DeliveryID,
            "Weight": float(self.Weight),
            "Dimensions": self.Dimensions,
            "Category": self.Category,
        }


# ================================
# PÁGINA PRINCIPAL (GUI)
# ================================


@app.route("/")
def index():
    customer_count = Customer.query.count()
    courier_count = Courier.query.count()
    delivery_count = Delivery.query.count()
    package_count = Package.query.count()
    return render_template(
        "index.html",
        customer_count=customer_count,
        courier_count=courier_count,
        delivery_count=delivery_count,
        package_count=package_count,
    )


# ================================
# API REST JSON - CUSTOMER
# ================================


@app.route("/api/customers", methods=["GET"])
def api_get_customers():
    customers = Customer.query.all()
    return jsonify([c.to_dict() for c in customers])


@app.route("/api/customers/<string:customer_id>", methods=["GET"])
def api_get_customer(customer_id):
    customer = Customer.query.get(customer_id)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404
    return jsonify(customer.to_dict())


@app.route("/api/customers", methods=["POST"])
def api_create_customer():
    data = request.get_json() or {}
    if "CustomerID" not in data:
        return jsonify({"error": "CustomerID is required"}), 400

    customer = Customer(
        CustomerID=data["CustomerID"],
        FirstName=data.get("FirstName", ""),
        LastName=data.get("LastName", ""),
        Email=data.get("Email", ""),
        Phone=data.get("Phone", ""),
        Address=data.get("Address", ""),
    )
    db.session.add(customer)
    db.session.commit()
    return jsonify(customer.to_dict()), 201


@app.route("/api/customers/<string:customer_id>", methods=["PUT"])
def api_update_customer(customer_id):
    customer = Customer.query.get(customer_id)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404

    data = request.get_json() or {}
    customer.FirstName = data.get("FirstName", customer.FirstName)
    customer.LastName = data.get("LastName", customer.LastName)
    customer.Email = data.get("Email", customer.Email)
    customer.Phone = data.get("Phone", customer.Phone)
    customer.Address = data.get("Address", customer.Address)

    db.session.commit()
    return jsonify(customer.to_dict())


@app.route("/api/customers/<string:customer_id>", methods=["DELETE"])
def api_delete_customer(customer_id):
    customer = Customer.query.get(customer_id)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404
    db.session.delete(customer)
    db.session.commit()
    return jsonify({"message": "Customer deleted"})


# ================================
# API REST JSON - STATUS
# ================================


@app.route("/api/statuses", methods=["GET"])
def api_get_statuses():
    statuses = Status.query.all()
    return jsonify([s.to_dict() for s in statuses])


@app.route("/api/statuses/<string:status_id>", methods=["GET"])
def api_get_status(status_id):
    status = Status.query.get(status_id)
    if not status:
        return jsonify({"error": "Status not found"}), 404
    return jsonify(status.to_dict())


@app.route("/api/statuses", methods=["POST"])
def api_create_status():
    data = request.get_json() or {}
    if "StatusID" not in data:
        return jsonify({"error": "StatusID is required"}), 400

    status = Status(
        StatusID=data["StatusID"],
        StatusName=data.get("StatusName", ""),
        IsActive=data.get("IsActive", "true"),
        Description=data.get("Description", ""),
    )
    db.session.add(status)
    db.session.commit()
    return jsonify(status.to_dict()), 201


@app.route("/api/statuses/<string:status_id>", methods=["PUT"])
def api_update_status(status_id):
    status = Status.query.get(status_id)
    if not status:
        return jsonify({"error": "Status not found"}), 404

    data = request.get_json() or {}
    status.StatusName = data.get("StatusName", status.StatusName)
    status.IsActive = data.get("IsActive", status.IsActive)
    status.Description = data.get("Description", status.Description)

    db.session.commit()
    return jsonify(status.to_dict())


@app.route("/api/statuses/<string:status_id>", methods=["DELETE"])
def api_delete_status(status_id):
    status = Status.query.get(status_id)
    if not status:
        return jsonify({"error": "Status not found"}), 404
    db.session.delete(status)
    db.session.commit()
    return jsonify({"message": "Status deleted"})


# ================================
# API REST JSON - COURIER
# ================================


@app.route("/api/couriers", methods=["GET"])
def api_get_couriers():
    couriers = Courier.query.all()
    return jsonify([c.to_dict() for c in couriers])


@app.route("/api/couriers/<string:courier_id>", methods=["GET"])
def api_get_courier(courier_id):
    courier = Courier.query.get(courier_id)
    if not courier:
        return jsonify({"error": "Courier not found"}), 404
    return jsonify(courier.to_dict())


@app.route("/api/couriers", methods=["POST"])
def api_create_courier():
    data = request.get_json() or {}
    if "CourierID" not in data:
        return jsonify({"error": "CourierID is required"}), 400

    courier = Courier(
        CourierID=data["CourierID"],
        FirstName=data.get("FirstName", ""),
        LastName=data.get("LastName", ""),
        Email=data.get("Email", ""),
        Phone=data.get("Phone", ""),
        VehicleType=data.get("VehicleType", ""),
    )
    db.session.add(courier)
    db.session.commit()
    return jsonify(courier.to_dict()), 201


@app.route("/api/couriers/<string:courier_id>", methods=["PUT"])
def api_update_courier(courier_id):
    courier = Courier.query.get(courier_id)
    if not courier:
        return jsonify({"error": "Courier not found"}), 404

    data = request.get_json() or {}
    courier.FirstName = data.get("FirstName", courier.FirstName)
    courier.LastName = data.get("LastName", courier.LastName)
    courier.Email = data.get("Email", courier.Email)
    courier.Phone = data.get("Phone", courier.Phone)
    courier.VehicleType = data.get("VehicleType", courier.VehicleType)

    db.session.commit()
    return jsonify(courier.to_dict())


@app.route("/api/couriers/<string:courier_id>", methods=["DELETE"])
def api_delete_courier(courier_id):
    courier = Courier.query.get(courier_id)
    if not courier:
        return jsonify({"error": "Courier not found"}), 404
    db.session.delete(courier)
    db.session.commit()
    return jsonify({"message": "Courier deleted"})


# ================================
# API REST JSON - PACKAGE
# ================================


@app.route("/api/packages", methods=["GET"])
def api_get_packages():
    packages = Package.query.all()
    return jsonify([p.to_dict() for p in packages])


@app.route("/api/packages/<string:package_id>", methods=["GET"])
def api_get_package(package_id):
    package = Package.query.get(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404
    return jsonify(package.to_dict())


@app.route("/api/packages", methods=["POST"])
def api_create_package():
    data = request.get_json() or {}
    required = ["PackageID", "SenderID", "RecipientID", "DeliveryID", "Weight", "Dimensions", "Category"]
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    package = Package(
        PackageID=data["PackageID"],
        SenderID=data["SenderID"],
        RecipientID=data["RecipientID"],
        DeliveryID=data["DeliveryID"],
        Weight=data["Weight"],
        Dimensions=data["Dimensions"],
        Category=data["Category"],
    )
    db.session.add(package)
    db.session.commit()
    return jsonify(package.to_dict()), 201


@app.route("/api/packages/<string:package_id>", methods=["PUT"])
def api_update_package(package_id):
    package = Package.query.get(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404

    data = request.get_json() or {}
    package.SenderID = data.get("SenderID", package.SenderID)
    package.RecipientID = data.get("RecipientID", package.RecipientID)
    package.DeliveryID = data.get("DeliveryID", package.DeliveryID)
    if "Weight" in data:
        package.Weight = data["Weight"]
    package.Dimensions = data.get("Dimensions", package.Dimensions)
    package.Category = data.get("Category", package.Category)

    db.session.commit()
    return jsonify(package.to_dict())


@app.route("/api/packages/<string:package_id>", methods=["DELETE"])
def api_delete_package(package_id):
    package = Package.query.get(package_id)
    if not package:
        return jsonify({"error": "Package not found"}), 404
    db.session.delete(package)
    db.session.commit()
    return jsonify({"message": "Package deleted"})


# ====================================================
# GUI (HTML) - LISTAS + FORMULARIOS SIMPLES
# Usa directamente los modelos (misma BD que el API)
# ====================================================

# -------- CUSTOMERS GUI --------


@app.route("/customers")
def customers_page():
    customers = Customer.query.all()
    return render_template("customers.html", customers=customers)


@app.route("/customers/create", methods=["POST"])
def customers_create():
    cid = request.form.get("CustomerID")
    if not cid:
        flash("CustomerID is required", "error")
        return redirect(url_for("customers_page"))

    customer = Customer(
        CustomerID=cid,
        FirstName=request.form.get("FirstName", ""),
        LastName=request.form.get("LastName", ""),
        Email=request.form.get("Email", ""),
        Phone=request.form.get("Phone", ""),
        Address=request.form.get("Address", ""),
    )
    db.session.add(customer)
    db.session.commit()
    flash("Customer created", "success")
    return redirect(url_for("customers_page"))


@app.route("/customers/<string:customer_id>/delete", methods=["POST"])
def customers_delete(customer_id):
    customer = Customer.query.get(customer_id)
    if not customer:
        flash("Customer not found", "error")
    else:
        db.session.delete(customer)
        db.session.commit()
        flash("Customer deleted", "success")
    return redirect(url_for("customers_page"))


# -------- STATUS GUI --------


@app.route("/statuses")
def statuses_page():
    statuses = Status.query.all()
    return render_template("statuses.html", statuses=statuses)


@app.route("/statuses/create", methods=["POST"])
def statuses_create():
    sid = request.form.get("StatusID")
    if not sid:
        flash("StatusID is required", "error")
        return redirect(url_for("statuses_page"))

    status = Status(
        StatusID=sid,
        StatusName=request.form.get("StatusName", ""),
        IsActive=request.form.get("IsActive", "true"),
        Description=request.form.get("Description", ""),
    )
    db.session.add(status)
    db.session.commit()
    flash("Status created", "success")
    return redirect(url_for("statuses_page"))


@app.route("/statuses/<string:status_id>/delete", methods=["POST"])
def statuses_delete(status_id):
    status = Status.query.get(status_id)
    if not status:
        flash("Status not found", "error")
    else:
        db.session.delete(status)
        db.session.commit()
        flash("Status deleted", "success")
    return redirect(url_for("statuses_page"))


# -------- COURIERS GUI --------


@app.route("/couriers")
def couriers_page():
    couriers = Courier.query.all()
    return render_template("couriers.html", couriers=couriers)


@app.route("/couriers/create", methods=["POST"])
def couriers_create():
    cid = request.form.get("CourierID")
    if not cid:
        flash("CourierID is required", "error")
        return redirect(url_for("couriers_page"))

    courier = Courier(
        CourierID=cid,
        FirstName=request.form.get("FirstName", ""),
        LastName=request.form.get("LastName", ""),
        Email=request.form.get("Email", ""),
        Phone=request.form.get("Phone", ""),
        VehicleType=request.form.get("VehicleType", ""),
    )
    db.session.add(courier)
    db.session.commit()
    flash("Courier created", "success")
    return redirect(url_for("couriers_page"))


@app.route("/couriers/<string:courier_id>/delete", methods=["POST"])
def couriers_delete(courier_id):
    courier = Courier.query.get(courier_id)
    if not courier:
        flash("Courier not found", "error")
    else:
        db.session.delete(courier)
        db.session.commit()
        flash("Courier deleted", "success")
    return redirect(url_for("couriers_page"))


# -------- PACKAGES GUI --------


@app.route("/packages")
def packages_page():
    packages = Package.query.all()
    customers = Customer.query.all()
    deliveries = Delivery.query.all()
    return render_template(
        "packages.html",
        packages=packages,
        customers=customers,
        deliveries=deliveries,
    )


@app.route("/packages/create", methods=["POST"])
def packages_create():
    pid = request.form.get("PackageID")
    if not pid:
        flash("PackageID is required", "error")
        return redirect(url_for("packages_page"))

    package = Package(
        PackageID=pid,
        SenderID=request.form.get("SenderID"),
        RecipientID=request.form.get("RecipientID"),
        DeliveryID=request.form.get("DeliveryID"),
        Weight=request.form.get("Weight"),
        Dimensions=request.form.get("Dimensions", ""),
        Category=request.form.get("Category", ""),
    )
    db.session.add(package)
    db.session.commit()
    flash("Package created", "success")
    return redirect(url_for("packages_page"))


@app.route("/packages/<string:package_id>/delete", methods=["POST"])
def packages_delete(package_id):
    package = Package.query.get(package_id)
    if not package:
        flash("Package not found", "error")
    else:
        db.session.delete(package)
        db.session.commit()
        flash("Package deleted", "success")
    return redirect(url_for("packages_page"))


# -------- DELIVERIES GUI --------

@app.route("/deliveries")
def deliveries_page():
    deliveries = Delivery.query.all()
    couriers = Courier.query.all()
    statuses = Status.query.all()
    return render_template(
        "deliveries.html",
        deliveries=deliveries,
        couriers=couriers,
        statuses=statuses,
    )


@app.route("/deliveries/create", methods=["POST"])
def deliveries_create():
    did = request.form.get("DeliveryID")
    if not did:
        flash("DeliveryID is required", "error")
        return redirect(url_for("deliveries_page"))

    request_date_str = request.form.get("RequestDate")
    delivery_date_str = request.form.get("DeliveryDate")

    try:
        request_date = datetime.strptime(request_date_str, "%Y-%m-%d").date()
    except ValueError:
        flash("Invalid RequestDate format (use YYYY-MM-DD)", "error")
        return redirect(url_for("deliveries_page"))

    delivery_date = None
    if delivery_date_str:
        try:
            delivery_date = datetime.strptime(delivery_date_str, "%Y-%m-%d").date()
        except ValueError:
            flash("Invalid DeliveryDate format (use YYYY-MM-DD)", "error")
            return redirect(url_for("deliveries_page"))

    delivery = Delivery(
        DeliveryID=did,
        CourierID=request.form.get("CourierID"),
        StatusID=request.form.get("StatusID"),
        Notes=request.form.get("Notes", ""),
        RequestDate=request_date,
        DeliveryDate=delivery_date,
    )
    db.session.add(delivery)
    db.session.commit()
    flash("Delivery created", "success")
    return redirect(url_for("deliveries_page"))


@app.route("/deliveries/<string:delivery_id>/delete", methods=["POST"])
def deliveries_delete(delivery_id):
    delivery = Delivery.query.get(delivery_id)
    if not delivery:
        flash("Delivery not found", "error")
    else:
        db.session.delete(delivery)
        db.session.commit()
        flash("Delivery deleted", "success")
    return redirect(url_for("deliveries_page"))




# ================================
# API REST JSON - DELIVERY
# ================================

@app.route("/api/deliveries", methods=["GET"])
def api_get_deliveries():
    deliveries = Delivery.query.all()
    return jsonify([d.to_dict() for d in deliveries])


@app.route("/api/deliveries/<string:delivery_id>", methods=["GET"])
def api_get_delivery(delivery_id):
    delivery = Delivery.query.get(delivery_id)
    if not delivery:
        return jsonify({"error": "Delivery not found"}), 404
    return jsonify(delivery.to_dict())


@app.route("/api/deliveries", methods=["POST"])
def api_create_delivery():
    data = request.get_json() or {}
    required = ["DeliveryID", "CourierID", "StatusID", "RequestDate"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    try:
        request_date = datetime.strptime(data["RequestDate"], "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"error": "Invalid RequestDate format, expected YYYY-MM-DD"}), 400

    delivery_date = None
    if data.get("DeliveryDate"):
        try:
            delivery_date = datetime.strptime(data["DeliveryDate"], "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "Invalid DeliveryDate format, expected YYYY-MM-DD"}), 400

    delivery = Delivery(
        DeliveryID=data["DeliveryID"],
        CourierID=data["CourierID"],
        StatusID=data["StatusID"],
        Notes=data.get("Notes", ""),
        RequestDate=request_date,
        DeliveryDate=delivery_date,
    )
    db.session.add(delivery)
    db.session.commit()
    return jsonify(delivery.to_dict()), 201


@app.route("/api/deliveries/<string:delivery_id>", methods=["PUT"])
def api_update_delivery(delivery_id):
    delivery = Delivery.query.get(delivery_id)
    if not delivery:
        return jsonify({"error": "Delivery not found"}), 404

    data = request.get_json() or {}

    delivery.CourierID = data.get("CourierID", delivery.CourierID)
    delivery.StatusID = data.get("StatusID", delivery.StatusID)
    delivery.Notes = data.get("Notes", delivery.Notes)

    if "RequestDate" in data:
        try:
            delivery.RequestDate = datetime.strptime(data["RequestDate"], "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "Invalid RequestDate format, expected YYYY-MM-DD"}), 400

    if "DeliveryDate" in data:
        if data["DeliveryDate"] in (None, ""):
            delivery.DeliveryDate = None
        else:
            try:
                delivery.DeliveryDate = datetime.strptime(data["DeliveryDate"], "%Y-%m-%d").date()
            except ValueError:
                return jsonify({"error": "Invalid DeliveryDate format, expected YYYY-MM-DD"}), 400

    db.session.commit()
    return jsonify(delivery.to_dict())


@app.route("/api/deliveries/<string:delivery_id>", methods=["DELETE"])
def api_delete_delivery(delivery_id):
    delivery = Delivery.query.get(delivery_id)
    if not delivery:
        return jsonify({"error": "Delivery not found"}), 404
    db.session.delete(delivery)
    db.session.commit()
    return jsonify({"message": "Delivery deleted"})





# ================================
# MAIN
# ================================

if __name__ == "__main__":
    # Para desarrollo local (sin docker-compose) usar host localhost
    app.run(debug=True)
