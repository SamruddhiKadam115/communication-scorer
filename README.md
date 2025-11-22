# communication-scorer
General ATS for Students evaluation -  An AI-powered tool that analyzes and scores student's spoken communication skills from transcripts. The tool uses a combination of rule-based methods, NLP-based semantic scoring, and data-driven rubric weighting to provide comprehensive feedback.

📌 Features
Two input modes:
✓ Paste text manually
✓ Upload .txt files (drag & drop supported)

Hybrid Scoring Engine:
Rule-based keyword detection
NLP-based semantic similarity using Sentence Transformers
Word-count validation

Rubric-Based Evaluation:
Reads criteria, keywords, and weights from an Excel rubric.

Clean, Responsive UI:
Built using Bootstrap 5 with real-time analysis indicators.

🧠 Tech Stack
Backend: Python, Flask, sentence-transformers (MiniLM), pandas, numpy
Frontend: HTML5, CSS3, JavaScript, Bootstrap 5

📁 Project Structure
communication-scorer/
│
├── app.py
├── requirements.txt
│
├── static/
│   ├── css/style.css
│   └── js/script.js
│
├── templates/
│   └── index.html
│
└── data/
    └── rubric.xlsx


⚙️ Installation
git clone <https://github.com/SamruddhiKadam115/communication-scorer>
cd communication-scorer

python -m venv venv
venv\Scripts\activate       # Windows
# OR
source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
python app.py

Open in browser:
👉 http://localhost:5000

📊 How Scoring Works:
Each criterion is scored using a weighted combination of:
Keyword Score
Semantic Similarity Score
Word Count Score
The final score is calculated through a weighted rubric defined in rubric.xlsx.

📝 Input Examples
Manual Input
Paste transcript directly into the text box.
File Upload
Upload a .txt file containing the transcript.

🌐 Deployment Options
Render
Railway
PythonAnywhere
(Just run pip install -r requirements.txt and start the Flask app.)

👤 Author
Samruddhi Kadam
GitHub: https://github.com/SamruddhiKadam115
Email: kadamsamruddhi115@gmail.com
linkedin: https://www.linkedin.com/in/samruddhi-kadam-475b84292
