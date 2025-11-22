from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import pandas as pd
from sentence_transformers import SentenceTransformer
import numpy as np
import re

app = Flask(__name__)
CORS(app)

# Load sentence transformer model for semantic similarity
model = SentenceTransformer('all-MiniLM-L6-v2')

# Define rubric directly in code (optimized for SCHOOL STUDENTS!)
def load_rubric():
    """Load rubric - either from Excel or use default hardcoded rubric"""
    try:
        # Try to load from Excel if it exists
        import os
        if os.path.exists('data/rubric.xlsx'):
            df = pd.read_excel('data/rubric.xlsx', sheet_name='Rubrics', engine='openpyxl')
            print("✅ Loaded rubric from Excel file")
            return df
        else:
            raise FileNotFoundError("Excel file not found")
    except Exception as e:
        # Use default hardcoded rubric for SCHOOL STUDENTS
        print(f"ℹ️ Using school student rubric (Reason: {e})")
        rubric_data = {
            'Criterion': [
                'Introduction & Name',
                'Personal Background',
                'Family Information',
                'Hobbies & Interests',
                'School & Learning',
                'Personality & Fun Facts',
                'Communication Clarity'
            ],
            'Metric': [
                'Clearly states their name with greeting',
                'Mentions age, class, school or hometown',
                'Talks about family members and family traits',
                'Describes hobbies, activities, or what they enjoy doing',
                'Mentions favorite subjects, learning interests, or academic info',
                'Shares unique traits, fun facts, or personal characteristics',
                'Overall clarity, natural flow, and engagement in communication'
            ],
            'Key Words': [
                'name, myself, hello, hi, greetings, introduction',
                'age, years old, class, grade, school, student, studying, from',
                'family, mother, father, sister, brother, parents, members, live with',
                'hobby, hobbies, enjoy, like, love, play, playing, fun, activity, interested',
                'subject, favorite, science, math, learning, study, books, reading, exploring',
                'special, unique, fun fact, personality, trait, characteristic, thing about me',
                'clear, well, good, natural, friendly, confident'
            ],
            'Start Count': [3, 5, 5, 5, 5, 3, 0],
            'Weight/Factor': [15, 15, 15, 15, 15, 15, 10],
            'Sample size/Max. Count': [30, 50, 60, 60, 60, 50, 300]
        }
        df = pd.DataFrame(rubric_data)
        return df

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/score', methods=['POST'])
def score_transcript():
    """Main endpoint to score a transcript"""
    data = request.get_json()
    transcript = data.get('transcript', '').strip()
    
    if not transcript:
        return jsonify({'error': 'No transcript provided'}), 400
    
    # Load rubric
    rubric_df = load_rubric()
    if rubric_df is None:
        return jsonify({'error': 'Failed to load rubric'}), 500
    
    # Calculate scores
    results = calculate_scores(transcript, rubric_df)
    
    return jsonify(results)

def calculate_scores(transcript, rubric_df):
    """Calculate scores based on rubric criteria"""
    
    transcript_lower = transcript.lower()
    word_count = len(transcript.split())
    
    criterion_scores = []
    total_weighted_score = 0
    total_weight = 0
    
    for idx, row in rubric_df.iterrows():
        criterion = row['Criterion']
        description = str(row['Metric']) if pd.notna(row['Metric']) else ''
        keywords = str(row['Key Words']).split(',') if pd.notna(row['Key Words']) else []
        keywords = [k.strip().lower() for k in keywords if k.strip()]
        weight = float(row['Weight/Factor']) if pd.notna(row['Weight/Factor']) else 1
        min_words = int(row['Start Count']) if pd.notna(row['Start Count']) else None
        max_words = int(row['Sample size/Max. Count']) if pd.notna(row['Sample size/Max. Count']) else None
        
        # 1. Rule-based scoring (keyword matching - more generous)
        keyword_score = 0
        found_keywords = []
        if keywords:
            for keyword in keywords:
                if keyword and keyword in transcript_lower:
                    found_keywords.append(keyword)
            # More generous scoring - reward for any keywords found
            if keywords:
                keyword_score = (len(found_keywords) / len(keywords)) * 100
                # Bonus points if they found at least some keywords
                if len(found_keywords) > 0:
                    keyword_score = min(100, keyword_score + 20)  # Bonus for participation
        
        # 2. NLP-based semantic similarity (adjusted for school context)
        semantic_score = 0
        if description:
            transcript_embedding = model.encode(transcript, convert_to_tensor=True)
            description_embedding = model.encode(description, convert_to_tensor=True)
            similarity = float(np.dot(transcript_embedding, description_embedding) / 
                             (np.linalg.norm(transcript_embedding) * np.linalg.norm(description_embedding)))
            # Boost semantic score for school students (more lenient)
            semantic_score = max(0, min(100, (similarity + 0.2) * 120))  # Added boost
        
        # 3. Word count compliance (more lenient for school students)
        word_count_score = 100
        word_count_feedback = f"Word count: {word_count}"
        if min_words and word_count < min_words:
            # More forgiving for being under minimum
            word_count_score = max(70, (word_count / min_words) * 100)
            word_count_feedback += f" (suggested minimum: {min_words})"
        elif max_words and word_count > max_words:
            # Less penalty for exceeding maximum
            word_count_score = max(80, 100 - ((word_count - max_words) / max_words) * 30)
            word_count_feedback += f" (suggested maximum: {max_words})"
        
        # Combine scores (adjusted for school students - more weight on keywords and less strict)
        if keywords and description:
            # For school students: prioritize keyword matching more
            criterion_score = (keyword_score * 0.5 + semantic_score * 0.3 + word_count_score * 0.2)
        elif keywords:
            criterion_score = (keyword_score * 0.7 + word_count_score * 0.3)
        elif description:
            criterion_score = (semantic_score * 0.7 + word_count_score * 0.3)
        else:
            criterion_score = word_count_score
        
        # Base score boost for school students - reward effort and participation
        if found_keywords:
            criterion_score = min(100, criterion_score + 5)  # Small boost for trying
        
        # Generate feedback
        feedback_parts = []
        if found_keywords:
            feedback_parts.append(f"Found keywords: {', '.join(found_keywords)}")
        else:
            feedback_parts.append("No keywords found")
        
        if description:
            feedback_parts.append(f"Semantic similarity: {semantic_score:.1f}%")
        
        feedback_parts.append(word_count_feedback)
        
        criterion_result = {
            'criterion': criterion,
            'score': round(criterion_score, 2),
            'weight': weight,
            'feedback': ' | '.join(feedback_parts),
            'keywords_found': found_keywords,
            'semantic_similarity': round(semantic_score, 2) if description else None
        }
        
        criterion_scores.append(criterion_result)
        total_weighted_score += criterion_score * weight
        total_weight += weight
    
    # Calculate overall score
    overall_score = round(total_weighted_score / total_weight, 2) if total_weight > 0 else 0
    
    return {
        'overall_score': overall_score,
        'word_count': word_count,
        'criteria': criterion_scores
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)