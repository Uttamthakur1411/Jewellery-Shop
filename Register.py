@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form.get("fullname")
        email = request.form.get("email")
        mobile = request.form.get("mobile")
        password = request.form.get("password")
        gender = request.form.get("gender")

        # Basic Validation
        if not email or not password:
            flash("Email aur Password zaroori hain!")
            return redirect("/register")

        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Email Check
            cursor.execute(
                "SELECT * FROM users WHERE email=%s",
                (email,)
            )
            user = cursor.fetchone()

            if user:
                flash("Email Already Registered")
                return redirect("/register")

            # Password Hashing
            hash_password = generate_password_hash(password)

            # Insert User into Database
            cursor.execute("""
                INSERT INTO users (full_name, email, mobile, password, gender)
                VALUES (%s, %s, %s, %s, %s)
            """, (fullname, email, mobile, hash_password, gender))

            conn.commit()
            
            # (Optional) Email bhejte hain toh usko try-except me rakhein taaki mail fail hone par registration crash na ho
            try:
                # Agar mail sending function ho toh yahan call karein
                pass 
            except Exception as mail_err:
                print(f"Mail notification send nahi ho paya: {mail_err}")

            flash("Registration Successful")
            return redirect("/login")

        except Exception as e:
            if conn:
                conn.rollback()
            print(f"Registration Error: {e}")
            flash("Server error aa gaya. Kripya firse try karein.")
            return redirect("/register")

        finally:
            if conn:
                conn.close()

    return render_template("register.html")
