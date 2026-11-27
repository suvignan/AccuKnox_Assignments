from flask import Flask, jsonify

app = Flask(__name__)

SCORES = [
    {"student_id": 1, "name": "Aarav Sharma", "score": 78},
    {"student_id": 2, "name": "Diya Reddy", "score": 92},
    {"student_id": 3, "name": "Rohan Verma", "score": 65},
    {"student_id": 4, "name": "Ananya Iyer", "score": 88.5},
    {"student_id": 5, "name": "Kabir Khan", "score": 54},
    {"student_id": 6, "name": "Meera Nair", "score": 71},
    {"student_id": 7, "name": "Arjun Patel", "score": 96},
    {"student_id": 8, "name": "Sneha Gupta", "score": 83},
    {"student_id": 9, "name": "Vikram Singh", "score": 105},   # out of range
    {"student_id": 10, "name": "Pooja Das"},                   # no score
    {"student_id": 11, "name": "Rahul Mehta", "score": "abc"}, # not a number
    {"student_id": 12, "name": "Isha Kapoor", "score": True},  # bool, not a number
]


@app.route("/scores")
def scores():
    return jsonify(SCORES)


if __name__ == "__main__":
    app.run(port=5000)
