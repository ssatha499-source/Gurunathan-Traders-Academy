# 🏪 Gurunathan Business Academy

A complete business education web platform built with Python Flask, SQLite, and vanilla HTML/CSS/JS.

---

## 📁 Project Structure

```
gurunathan_academy/
├── app.py                        ← Flask backend (all routes & logic)
├── database.db                   ← SQLite database (auto-created on first run)
├── uploads/                      ← Payment screenshots (auto-created)
├── templates/
│   ├── base.html                 ← Shared layout (navbar, flash messages, WhatsApp button)
│   ├── index.html                ← Home page (hero, about, benefits, testimonials, contact)
│   ├── topics.html               ← Business topics page
│   ├── book.html                 ← Booking form page
│   ├── payment.html              ← UPI payment + screenshot upload page
│   ├── booking_confirmed.html    ← Booking success page
│   ├── admin_login.html          ← Admin sign-in page
│   ├── admin.html                ← Admin dashboard
│   └── 404.html                  ← Error page
└── static/
    ├── css/style.css             ← Full stylesheet (dark blue, white, orange)
    └── js/script.js              ← Interactions (nav, upload, copy UPI, animations)
```

---

## ⚡ Quick Start

### 1. Install Python (if not already installed)
Download from https://python.org — Python 3.8 or newer required.

### 2. Install Flask
```bash
pip install flask werkzeug
```

### 3. Run the app
```bash
cd gurunathan_academy
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

---

## 🔐 Admin Panel

| URL                        | Description              |
|---------------------------|--------------------------|
| http://localhost:5000/admin | Admin dashboard          |
| http://localhost:5000/admin/login | Admin sign in     |

**Default credentials:**
- Username: `admin`
- Password: `admin123`

> ⚠️ **Change the password in production!** Edit `app.py` and replace the seeded password.

---

## 💳 Setting Up Your UPI QR Code

1. Generate your UPI QR code from PhonePe / GPay / Paytm.
2. Save it as `static/images/upi-qr.png`
3. In `templates/payment.html`, replace the placeholder div:
   ```html
   <div class="qr-box">...</div>
   ```
   with:
   ```html
   <img src="{{ url_for('static', filename='images/upi-qr.png') }}"
        alt="UPI QR Code"
        style="width:200px; border-radius:12px; margin:1.5rem auto; display:block;" />
   ```
4. Update the UPI ID in `payment.html`:
   ```html
   <div class="upi-id" id="upi-id" data-upi="YOUR-UPI-ID@upi">
     📋 YOUR-UPI-ID@upi
   </div>
   ```
5. Update the WhatsApp number in `base.html`:
   ```html
   href="https://wa.me/91XXXXXXXXXX?text=..."
   ```

---

## 📋 Features Summary

| Feature                    | Status |
|---------------------------|--------|
| Home page with hero        | ✅     |
| About the teacher          | ✅     |
| Benefits section           | ✅     |
| Testimonials               | ✅     |
| Contact section            | ✅     |
| 7 business topics page     | ✅     |
| Booking form (validated)   | ✅     |
| UPI payment page           | ✅     |
| Screenshot upload          | ✅     |
| Admin login (secure)       | ✅     |
| Admin dashboard            | ✅     |
| Approve / Reject bookings  | ✅     |
| Delete bookings            | ✅     |
| Filter by status           | ✅     |
| Floating WhatsApp button   | ✅     |
| Mobile responsive design   | ✅     |
| SQL injection protection   | ✅     |
| File upload validation     | ✅     |
| Form validation            | ✅     |

---

## 🛡️ Security Notes

- All SQL queries use parameterised statements (no SQL injection possible)
- File uploads are validated by extension and limited to 5 MB
- Admin uses hashed passwords (werkzeug PBKDF2)
- Admin session protected with `@login_required` decorator
- Screenshots are only accessible when logged into admin

---

## 🎨 Design Customisation

Open `static/css/style.css` and edit the CSS variables at the top:
```css
:root {
  --navy:    #0D1B2A;   /* dark background colour */
  --orange:  #F4742B;   /* accent / highlight colour */
  --white:   #FFFFFF;
}
```

---

## 📞 Contact Info to Update

Search for these placeholders in the templates and replace with real info:
- `+91 98765 43210` — real phone number
- `gurunathan.academy@gmail.com` — real email
- `gurunathan@upi` — real UPI ID
- `Kallakurichi, Tamil Nadu` — real location (already correct!)
