# 📦 Delivery Agency Management System

**Author:** Andres Basantes  
**Course:** Data Bases – Universidad Yachay Tech  

---

## 🧠 Case Study – What problem are we solving?

Many delivery agencies still manage information with **manual records** or very simple tools.  
This causes:

- ❌ Delays and lost packages  
- ❌ No clear tracking of **who sent**, **who delivers**, **who receives**  
- ❌ No global view of business performance  

This project implements a complete system for a **Delivery Agency**, including:

- A **relational database** in MySQL  
- A **REST API** in Flask  
- A **web GUI** (Flask + Bootstrap)  
- A **Dockerized** environment  

---

## 🧱 Main Features

- 🗄️ **Relational database** `DeliveryAgencyDB`  
- 🌐 **REST API** with full CRUD  
- 🖥️ **Web GUI**  
- 🐳 **Docker setup**  

---

## 🗂️ Project Structure

```
DeliveryAgencyProject/
├─ app.py
├─ init_db.sql
├─ requirements.txt
├─ Dockerfile
├─ docker-compose.yml
├─ templates/
│  ├─ base.html
│  ├─ index.html
│  ├─ customers.html
│  ├─ couriers.html
│  ├─ statuses.html
│  ├─ deliveries.html
│  └─ packages.html
└─ static/
   └─ style.css
```

---

## 🚀 How to Run (Docker)

```bash
git clone <URL_DEL_REPO>
cd <REPO>
docker compose up --build
```

Open:

- http://localhost:5000  
- http://localhost:5000/customers  
- http://localhost:5000/couriers  

Stop:

```bash
docker compose down
```

---

## 🐬 Accessing MySQL

```bash
docker exec -it delivery_db mysql -uroot -proot
USE DeliveryAgencyDB;
SHOW TABLES;
```

---

## 🌐 REST API Examples

### Get all customers
```bash
curl http://localhost:5000/api/customers
```

### Create a customer
```bash
curl -X POST http://localhost:5000/api/customers   -H "Content-Type: application/json"   -d '{ "CustomerID": "C999", "FirstName": "Test", "LastName": "User",
        "Email": "test@example.com", "Phone": "09999", "Address": "Quito" }'
```

(And more CRUD examples included in full guide.)

---

## 🧬 SQL JOIN Example

```sql
SELECT p.PackageID, s.FirstName AS Sender,
       r.FirstName AS Recipient, d.DeliveryID, st.StatusName
FROM Package p
JOIN Customer s ON p.SenderID = s.CustomerID
JOIN Customer r ON p.RecipientID = r.CustomerID
JOIN Delivery d ON p.DeliveryID = d.DeliveryID
JOIN Status st ON d.StatusID = st.StatusID;
```

---

## 🧪 Testing

```bash
docker logs -f delivery_api
docker exec -it delivery_db mysql -uroot -proot DeliveryAgencyDB
```

---

## 🧩 Improvements

- 🔐 Authentication  
- 📊 Analytics dashboards  
- 📄 Swagger/OpenAPI docs  
- 🌍 React/Vue frontend  

---

## ✅ Summary

A complete delivery management mini-system:

✔ MySQL database  
✔ CRUD REST API  
✔ Web GUI  
✔ Docker deployment  

🚀 Ready to extend!

