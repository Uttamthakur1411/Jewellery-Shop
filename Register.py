import socket

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip()
        mobile = request.form.get("mobile", "").strip()
        password = request.form.get("password", "").strip()
        gender = request.form.get("gender", "").strip()

        if not email or not password:
            flash("Email aur Password dono bharne zaroori hain!")
            return redirect("/register")

        conn = None
        try:
            # Connect with strict timeout to prevent infinite loading/hanging
            conn = get_connection()
            if hasattr(conn, 'set_timeout'):
                conn.set_timeout(5)
                
            cursor = conn.cursor()

            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()

            if user:
                flash("Yeh Email pehle se registered hai!")
                return redirect("/register")

            # Hash Password
            hash_password = generate_password_hash(password)

            # Insert User
            cursor.execute("""
                INSERT INTO users (full_name, email, mobile, password, gender)
                VALUES (%s, %s, %s, %s, %s)
            """, (fullname, email, mobile, hash_password, gender))

            conn.commit()
            cursor.close()

            flash("Registration Successful! Ab Login karein.")
            return redirect("/login")

        except Exception as e:
            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass
            print(f"DATABASE REGISTRATION ERROR: {e}")
            flash(f"Database error: {e}")
            return redirect("/register")

        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

    return render_template("register.html")
