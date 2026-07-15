@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        mobile = request.form["mobile"]
        password = request.form["password"]
        gender = request.form["gender"]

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

        hash_password = generate_password_hash(password)

        cursor.execute("""
        INSERT INTO users
        (full_name,email,mobile,password,gender)

        VALUES(%s,%s,%s,%s,%s)
        """,(fullname,email,mobile,hash_password,gender))

        conn.commit()
        conn.close()

        flash("Registration Successful")
        return redirect("/login")

    return render_template("register.html")