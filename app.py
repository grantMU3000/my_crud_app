# Imports
from flask import Flask, render_template, redirect, request
from flask_scss import Scss
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

# My App
app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"
# When deploying, this will speed up the app by not saving the database every time
app.config["SQLALCHEMY_TRACK_MODIFICATION"] = False  # Generates a database for the user
db = SQLAlchemy(app)

# Data Class ~ Row of data
class MyTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(100), nullable=False)
    complete = db.Column(db.Integer, default=0)  # Starts at 0 for not complete; 1 is complete
    created = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self) -> str:
        """
        Returns the task that was added to the database
        """
        return f"Task {self.id}"

with app.app_context():
    db.create_all()

# Routes to Webpages
# Home Page
@app.route("/",methods=["POST","GET"])
def index():
    # Add a task
    if request.method == "POST":
        # Getting the task the user typed in the form
        current_task = request.form['content']  
        new_task = MyTask(content=current_task)
        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect("/")
        except Exception as e:
            print(f"ERROR:{e}")
            return f"ERROR:{e}"
    # See all current tasks
    else:
        tasks = MyTask.query.order_by(MyTask.created).all()
        return render_template("index.html", tasks=tasks)  # Giving the HTML file our tasks

#https:www/home.com/delete
# Delete an Item
@app.route("/delete/<int:id>")
def delete(id:int):
    # Deletes the task if it exists based on the ID or gives an error (Should never be an error)
    delete_task = MyTask.query.get_or_404(id)
    try:
        db.session.delete(delete_task)
        db.session.commit()
        return redirect("/")
    except Exception as e:
        return f"ERROR:{e}"

# Edit an item
@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id:int):
    task = MyTask.query.get_or_404(id)
    if request.method == "POST":
        task.content = request.form['content']
        try:
            db.session.commit()
            return redirect("/")
        except Exception as e:
            return f"ERROR:{e}"
    else:
        return render_template('edit.html', task=task)

if __name__ == "__main__":
    app.run(debug=True)