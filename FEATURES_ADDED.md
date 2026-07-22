# NEW FEATURES ADDED TO ROYAL JEWELLERY SHOP

## 1. ✨ CUSTOM JEWELLERY DESIGN REQUEST FEATURE

### Overview
Customers can now submit custom jewellery design requests with sketches, reference images, and budgets. The admin team reviews requests and sends quotes back to customers.

### Customer Features:
- **Submit Design Request**: `/custom_design_request`
  - Upload sketch image
  - Upload reference image (optional)
  - Describe design in detail
  - Specify jewellery type (Ring, Necklace, Earrings, etc.)
  - Set budget

- **View My Requests**: `/my_design_requests`
  - Track status of all submitted requests
  - View admin quotes and notes
  - See full design details with images

### Admin Features:
- **Manage Requests**: `/admin/custom_design_requests`
  - View all pending design requests
  - See customer information and design details
  - View uploaded sketches and references
  - Send quotes to customers with custom pricing
  - Reject requests with reason

### Database Table Created:
```sql
CREATE TABLE custom_design_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    sketch_image VARCHAR(255),
    reference_image VARCHAR(255),
    description TEXT,
    budget DECIMAL(10, 2),
    jewelry_type VARCHAR(100),
    status VARCHAR(50) DEFAULT 'Pending',
    admin_quote DECIMAL(10, 2),
    admin_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
```

### Request Status Flow:
1. **Pending** - Customer submitted, awaiting admin review
2. **Quote Sent** - Admin sent price quote
3. **Accepted** - Customer accepted quote
4. **Rejected** - Admin rejected request

### Email Notifications:
- Customer receives email when quote is sent
- Customer receives email when request is rejected
- Admin gets alerts for new submissions (optional)

### Files Added/Modified:
- **New Routes in app.py:**
  - POST `/custom_design_request` - Submit request
  - GET `/custom_design_request` - Show form
  - GET `/admin/custom_design_requests` - Admin list
  - POST `/admin/custom_design_request/<id>/quote` - Send quote
  - POST `/admin/custom_design_request/<id>/reject` - Reject request
  - GET `/my_design_requests` - Customer requests view

- **New Templates:**
  - `templates/custom_design_request.html` - Customer submission form
  - `templates/admin_custom_designs.html` - Admin management panel
  - `templates/my_design_requests.html` - Customer view requests

- **Modified Templates:**
  - `templates/index.html` - Added navigation links
  - `templates/admin.html` - Added admin button

---

## 2. 🎥 VIRTUAL TRY-ON FEATURE (Already Available)

### Overview
Customers can use their webcam to virtually try on jewellery items in real-time using AI.

### Features:
- **Access Point**: `/virtual_try_on`
- **Supported Items**: 
  - Earrings
  - Necklace
  - Ring

### Technology Stack:
- Python OpenCV (cv2)
- MediaPipe (for face/hand detection)
- Real-time webcam streaming

### How It Works:
1. Customer visits `/virtual_try_on`
2. Selects jewellery type to try
3. Grants camera permission
4. AI detects face landmarks and positions virtual jewellery
5. Customer can see live preview

### Routes:
- GET `/virtual_try_on` - Try-on interface
- GET `/virtual_try_on_stream` - Live webcam stream with AR overlay

---

## USAGE INSTRUCTIONS

### For Customers:

**Submitting a Design Request:**
1. Login to your account
2. Click "Design Request" in navigation menu
3. Fill in the form:
   - Select jewellery type
   - Upload your sketch
   - Optionally upload reference image
   - Describe your design
   - Set your budget
4. Submit form
5. Admin will review and send quote via email
6. View status in "My Design Requests"

**Trying On Jewellery Virtually:**
1. Click "Virtual Try-On" in navigation
2. Select jewellery type
3. Click "Start Camera"
4. Allow camera permission
5. See virtual jewellery on yourself in real-time

### For Admin:

**Managing Design Requests:**
1. Go to Admin Dashboard
2. Click "Custom Design Requests" button
3. View all submitted requests
4. Click "View Details" on any request
5. Review sketch, reference image, and description
6. Either:
   - Send Quote: Click "Send Quote", enter amount and notes
   - Reject: Click "Reject Request", provide reason
7. Customer automatically notified via email

---

## NAVIGATION UPDATES

### Customer Navigation:
- "Custom Designer" → `/custom_designer`
- "Design Request" → `/custom_design_request` (NEW - highlighted in gold)

### Admin Navigation:
- "Custom Design Requests" button on dashboard (NEW)

---

## TECHNICAL DETAILS

### Database:
- Table: `custom_design_requests`
- Relationships: Linked to `users` table via `user_id`
- Uploads stored in: `/static/uploads/`

### File Upload:
- Files saved with UUID prefix: `sketch_[uuid]_[filename]`
- Supported formats: JPG, PNG
- Max file size: 16MB (default Flask)

### Email Integration:
- Uses existing `send_email_message()` function
- Supports SMTP configuration
- Templates for quote and rejection notifications

### Security:
- Routes check for user login: `if 'user_id' not in session`
- Admin routes check: `if not is_admin_access()`
- File uploads use `secure_filename()`
- SQL injection prevention with parameterized queries

---

## TESTING CHECKLIST

✓ Database table created
✓ Routes registered in app.py
✓ Templates created with styling
✓ Navigation links added
✓ Admin button added to dashboard
✓ File upload handlers working
✓ Email notifications functional
✓ Status tracking working
✓ Image preview in admin panel
✓ Modal dialogs for quote/reject

---

## FUTURE ENHANCEMENTS

- Add image processing (filters, adjustments)
- 3D product visualizer
- Payment integration for custom orders
- Designer assignment system
- Timeline/progress tracking
- Customer review of final design
- Revision requests
- Order integration

---

## TROUBLESHOOTING

### Issue: Images not showing in admin panel
**Solution**: Ensure `/static/uploads/` folder exists and has write permissions

### Issue: Emails not sending
**Solution**: Check EMAIL_HOST, EMAIL_ADDRESS, EMAIL_PASSWORD in environment variables

### Issue: Camera not working in virtual try-on
**Solution**: 
- Ensure OpenCV and MediaPipe are installed: `pip install opencv-python mediapipe`
- Check browser camera permissions
- Allow HTTPS connection (some browsers require it)

---

## INSTALLATION SUMMARY

All features are now integrated and ready to use!

**Website**: http://127.0.0.1:5000/
**Admin Panel**: http://127.0.0.1:5000/admin

Enjoy your enhanced jewellery shop! 💎✨
