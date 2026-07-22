@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip()
        mobile = request.form.get("mobile", "").strip()
        password = request.form.get("password", "").strip()
        gender = request.form.get("gender", "").strip()

        # Validation
        if not email or not password:
            flash("Email aur Password dono bharne zaroori hain!")
            return redirect("/register")

        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # 1. Pehle check karein ki Email pehle se toh nahi hai
            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()

            if user:
                flash("Yeh Email pehle se registered hai!")
                return redirect("/register")

            # 2. Password ko safe hash karein
            hash_password = generate_password_hash(password)

            # 3. Direct Database me Save karein (Bina kisi mail ke)
            cursor.execute("""
                INSERT INTO users (full_name, email, mobile, password, gender)
                VALUES (%s, %s, %s, %s, %s)
            """, (fullname, email, mobile, hash_password, gender))

            conn.commit()
            cursor.close()

            # Direct Login Page par Redirect (Fast Speed)
            flash("Registration Successful! Ab Login karein.")
            return redirect("/login")

        except Exception as e:
            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass
            print(f"DATABASE REGISTRATION ERROR: {e}")
            flash("Registration fail hua, kripya dubara try karein.")
            return redirect("/register")

        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

    return render_template("register.html")
