from flask import Flask, request, jsonify, render_template_string
import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>AI Interview Coach Pro</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
body{
background:#0f172a;
font-family:Arial,sans-serif;
margin:0;
padding:0;
color:white;
}

.container{
max-width:1000px;
margin:auto;
padding:30px;
}

h1{
text-align:center;
margin-bottom:20px;
}

.card{
background:#1e293b;
padding:20px;
border-radius:15px;
margin-bottom:20px;
}

select,input,textarea{
width:100%;
padding:12px;
margin-top:10px;
margin-bottom:15px;
border:none;
border-radius:10px;
font-size:16px;
}

button{
background:#2563eb;
color:white;
border:none;
padding:12px 20px;
border-radius:10px;
cursor:pointer;
font-size:16px;
}

button:hover{
background:#1d4ed8;
}

#questionBox,#resultBox{
margin-top:20px;
padding:20px;
border-radius:10px;
background:#111827;
white-space:pre-wrap;
}

.loader{
display:none;
margin-top:10px;
}
</style>
</head>

<body>

<div class="container">

<h1>AI Interview Coach Pro</h1>

<div class="card">

<label>Choose Role</label>

<select id="role">
<option>Python Developer</option>
<option>Data Analyst</option>
<option>Machine Learning Engineer</option>
<option>Frontend Developer</option>
<option>Java Developer</option>
</select>

<label>Difficulty</label>

<select id="level">
<option>Beginner</option>
<option>Intermediate</option>
<option>Advanced</option>
</select>

<button onclick="generateQuestion()">
Generate Question
</button>

<div class="loader" id="loader">
Generating...
</div>

<div id="questionBox"></div>

</div>

<div class="card">

<h2>Your Answer</h2>

<textarea id="answer" rows="8"
placeholder="Type your answer here..."></textarea>

<button onclick="evaluateAnswer()">
Evaluate Answer
</button>

<div id="resultBox"></div>

</div>

</div>

<script>

let currentQuestion="";

async function generateQuestion(){

document.getElementById("loader").style.display="block";

let role=document.getElementById("role").value;
let level=document.getElementById("level").value;

let response=await fetch("/generate-question",{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({
role:role,
level:level
})
});

let data=await response.json();

currentQuestion=data.question;

document.getElementById("questionBox").innerHTML=
"<h3>Interview Question</h3><br>"+data.question;

document.getElementById("loader").style.display="none";
}

async function evaluateAnswer(){

let answer=document.getElementById("answer").value;

if(currentQuestion===""){
alert("Generate a question first");
return;
}

let response=await fetch("/evaluate",{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({
question:currentQuestion,
answer:answer
})
});

let data=await response.json();

document.getElementById("resultBox").innerText=
data.feedback;
}

</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/generate-question", methods=["POST"])
def generate_question():

    data = request.json

    role = data["role"]
    level = data["level"]

    prompt = f"""
Generate one {level} interview question
for a {role}.

Return only the question.
"""

    response = model.generate_content(prompt)

    return jsonify({
        "question": response.text
    })

@app.route("/evaluate", methods=["POST"])
def evaluate():

    data = request.json

    question = data["question"]
    answer = data["answer"]

    prompt = f"""
Interview Question:
{question}

Candidate Answer:
{answer}

Evaluate the answer.

Provide:

Score out of 10

Strengths

Weaknesses

Suggested Improvement

Ideal Answer
"""

    response = model.generate_content(prompt)

    return jsonify({
        "feedback": response.text
    })

if __name__ == "__main__":
    app.run(debug=True)
