# 🛍️ ShopNest — E-Commerce Web Application

A full-stack e-commerce web application built with Django (Python) as **Thiranex Internship Task 3**

## 🌟 Features

### 👤 User Features
- User registration & login
- Browse products by category
- Search & filter products
- Add to cart & manage cart
- Cash on Delivery checkout
- Order history & cancel orders
- Product ratings & reviews

### ⚙️ Admin Features
- Role-based access (Admin/User)
- Add, edit & delete products
- Manage product categories
- View all orders
- Update order status (Pending → Confirmed → Shipped → Delivered)
- Dashboard with stats (Products, Orders, Customers)

## 🛠️ Tech Stack
- **Backend:** Django (Python)
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite
- **Fonts:** Google Fonts (Inter)
- **Admin:** Django Admin Panel + Custom Admin Dashboard

## ⚙️ How to Run Locally

1. Clone the repository:
2. git clone https://github.com/Arpitaparul14/Thiranex_task3_shopnest.git
2. Install dependencies:
pip install django pillow
3. Run migrations:
python manage.py migrate
4. Create superuser (Admin):
python manage.py createsuperuser
5. Make user staff/admin:
python manage.py shell

from django.contrib.auth.models import User

u = User.objects.get(username='your_username')

u.is_staff = True

u.save()

exit()
6. Run the server:
python manage.py runserver
7. Open browser at:
http://127.0.0.1:8000

## 👥 Role Based Access
- **Admin:** Can add/edit/delete products, manage orders, view dashboard
- **User:** Can browse products, add to cart, checkout, rate products

## 🔗 Pages
- `/` — Product listing
- `/product/<id>/` — Product detail & reviews
- `/cart/` — Shopping cart
- `/checkout/` — Checkout with delivery details
- `/orders/` — Order history
- `/admin-dashboard/` — Admin only dashboard
- `/register/` — User registration
- `/login/` — User login

## 👩‍💻 Developer
Built by **Arpita Parul** as part of Thiranex Python Internship 2026

## 🔗 Connect
- GitHub: https://github.com/Arpitaparul14
- LinkedIn: https://www.linkedin.com/in/arpita-parul-837074308
- LeetCode: https://leetcode.com/u/arpita_parul/

