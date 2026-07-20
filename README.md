# SocialSphere 🌐

SocialSphere is a premium, modern, and fully responsive social media platform built from scratch. It is engineered with a Django (Python) backend, SQLite database, Vanilla CSS3, and Vanilla JavaScript. The interface is meticulously designed to emulate a commercial product (incorporating design aesthetics from Instagram, X, Threads, and Facebook) and is optimized for desktop, tablet, and mobile screens.

## ✨ Premium UI/UX Features
*   **Theme Engine**: Smooth toggling between Light and Dark modes.
*   **Infinite Scrolling Feed**: Efficient timeline rendering using IntersectionObserver API.
*   **Media Slider**: Elegant custom carousels supporting multiple image uploads per post.
*   **Micro-interactions**: Glassmorphism overlays, custom animations for likes, sliding toast notifications, and interactive emoji drawers.
*   **Collapsible AJAX Comments**: Post and delete comments directly from feed cards without reloading the page.
*   **Real-time Polling Direct Messaging**: Fully functional private chat with auto-scrolling threads.

---

## 🛠️ Tech Stack
*   **Backend**: Django 6.0 (Python)
*   **Frontend**: HTML5, CSS3, ES6 JavaScript (Vanilla)
*   **Database**: SQLite (Default)
*   **Icons**: FontAwesome 6 (CDN)
*   **Typography**: Inter & Poppins (Google Fonts)

---

## 📂 Project Structure
```text
social_project/          # Django Project configurations
├── settings.py          # Theme configurations, database, static/media paths
├── urls.py              # Root project-level URL router
└── ...
social/                  # Core App containing all modules
├── management/
│   └── commands/
│       └── seed_data.py # Custom data seeding script
├── migrations/          # Database migrations schema
├── static/
│   └── social/
│       ├── css/
│       │   └── style.css # Design system styles, responsive grid, light/dark variables
│       └── js/
│           ├── app.js    # Infinite scroll, AJAX comments/likes, modal and theme managers
│           └── messages.js # AJAX private messaging long-poll script
├── templates/
│   └── social/
│       ├── auth/         # Login, Register, Forgot Password, and Change Password templates
│       ├── base.html     # Outer layout container, Left Sidebar, modals
│       ├── feed.html     # Center Timeline feed and Right suggestions/trending sidebar
│       ├── profile.html  # Cover banners, profile info, grid gallery, follow modals
│       └── ...
├── admin.py             # Admin registrations for content management
├── forms.py             # Signup, Login, Profile Edit, Post and Comment forms
├── models.py            # SQLite schemas (User, Profile, Post, Like, Follow, Notifications, Messages)
├── tests.py             # Automated unit test suite
└── views.py             # Controllers, authentication logic, AJAX JsonResponse handlers
manage.py                # Django CLI manager
db.sqlite3               # SQLite Database
```

---

## 🚀 Setup & Installation

Follow these steps to run the application locally:

### 1. Clone or Open Project
Ensure all files are placed in the project root directory.

### 2. Verify Python Installation
Make sure Python 3.8+ is installed on your system. Run:
```bash
python --version
```

### 3. Install Dependencies
Install Django 6.0+ via pip:
```bash
pip install django
```

### 4. Apply Database Migrations
Initialize the SQLite database schema:
```bash
python manage.py makemigrations social
python manage.py migrate
```

### 5. Seed Initial Demo Data (Highly Recommended!)
Seed the platform with high-quality demo data (profiles, multi-image posts, followers, likes, comments, activity log, chat logs) using stock photos:
```bash
python manage.py seed_data
```
This sets up:
*   **Admin Dashboard User**:
    *   Username: `admin`
    *   Password: `admin123`
*   **Demo User Accounts**:
    *   Usernames: `john_doe`, `sarah_connor`, `tech_guru`, `nature_lover`
    *   Password (all users): `demo1234`

### 6. Run the Development Server
Start the Django local server:
```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your web browser.

---

## 🧪 Running Automated Tests
To execute the automated unit test suite:
```bash
python manage.py test social
```

---

## 🔐 Admin Panel & Moderation Queue
Logged-in users with staff credentials (like the seeded `admin` account) can access a custom Analytics Dashboard at:
[http://127.0.0.1:8000/admin-dashboard/](http://127.0.0.1:8000/admin-dashboard/)

Here, staff can:
1.  View global stats (total users, posts, likes, comment rates).
2.  Review and monitor top active users and new registrations.
3.  Moderator queue: Delete flagged posts directly from the reports card.
