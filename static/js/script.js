const transcriptInput = document.getElementById('transcript-input');
const scoreBtn = document.getElementById('score-btn');
const wordCountDisplay = document.getElementById('word-count');
const loadingDiv = document.getElementById('loading');
const resultsDiv = document.getElementById('results');

// File upload elements
const fileInput = document.getElementById('file-input');
const browseBtn = document.getElementById('browse-btn');
const uploadArea = document.getElementById('upload-area');
const uploadPrompt = document.getElementById('upload-prompt');
const fileInfo = document.getElementById('file-info');
const fileName = document.getElementById('file-name');
const fileSize = document.getElementById('file-size');
const clearFileBtn = document.getElementById('clear-file-btn');

let currentTranscript = '';

// Update word count as user types
transcriptInput.addEventListener('input', () => {
    const text = transcriptInput.value.trim();
    currentTranscript = text;
    updateWordCount(text);
});

function updateWordCount(text) {
    const wordCount = text ? text.split(/\s+/).length : 0;
    wordCountDisplay.textContent = `${wordCount} words`;
}

// File upload handlers
browseBtn.addEventListener('click', () => {
    fileInput.click();
});

uploadArea.addEventListener('click', (e) => {
    if (e.target === uploadArea || e.target.closest('#upload-prompt')) {
        fileInput.click();
    }
});

// Drag and drop functionality
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('border-primary', 'bg-light');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('border-primary', 'bg-light');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('border-primary', 'bg-light');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFile(e.target.files[0]);
    }
});

clearFileBtn.addEventListener('click', () => {
    fileInput.value = '';
    currentTranscript = '';
    uploadPrompt.style.display = 'block';
    fileInfo.style.display = 'none';
    updateWordCount('');
});

function handleFile(file) {
    // Validate file type
    if (!file.name.endsWith('.txt')) {
        alert('Please upload a .txt file');
        return;
    }
    
    // Check file size (max 5MB)
    if (file.size > 5 * 1024 * 1024) {
        alert('File size should be less than 5MB');
        return;
    }
    
    // Read file
    const reader = new FileReader();
    reader.onload = (e) => {
        currentTranscript = e.target.result.trim();
        
        // Update UI
        fileName.textContent = file.name;
        fileSize.textContent = formatFileSize(file.size);
        uploadPrompt.style.display = 'none';
        fileInfo.style.display = 'block';
        
        // Update word count
        updateWordCount(currentTranscript);
    };
    
    reader.onerror = () => {
        alert('Error reading file. Please try again.');
    };
    
    reader.readAsText(file);
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Score button click handler
scoreBtn.addEventListener('click', async () => {
    // Get transcript from either text input or uploaded file
    let transcript = currentTranscript;
    
    // If on text tab, use text input
    const textTab = document.getElementById('text-tab');
    if (textTab.classList.contains('active')) {
        transcript = transcriptInput.value.trim();
    }
    
    if (!transcript) {
        alert('Please enter a transcript or upload a file to score.');
        return;
    }
    
    // Show loading, hide results
    loadingDiv.style.display = 'block';
    resultsDiv.style.display = 'none';
    scoreBtn.disabled = true;
    
    try {
        const response = await fetch('/score', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ transcript })
        });
        
        if (!response.ok) {
            throw new Error('Scoring failed');
        }
        
        const data = await response.json();
        displayResults(data);
        
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred while scoring. Please try again.');
    } finally {
        loadingDiv.style.display = 'none';
        scoreBtn.disabled = false;
    }
});

function displayResults(data) {
    // Overall Score
    const overallScore = Math.round(data.overall_score);
    document.getElementById('overall-score').textContent = overallScore;
    document.getElementById('total-words').textContent = data.word_count;
    
    // Update progress bar
    const progressBar = document.getElementById('score-progress');
    progressBar.style.width = `${overallScore}%`;
    progressBar.textContent = `${overallScore}%`;
    
    // Color code the progress bar
    progressBar.className = 'progress-bar';
    if (overallScore >= 80) {
        progressBar.classList.add('bg-success');
    } else if (overallScore >= 60) {
        progressBar.classList.add('bg-info');
    } else if (overallScore >= 40) {
        progressBar.classList.add('bg-warning');
    } else {
        progressBar.classList.add('bg-danger');
    }
    
    // Criteria Breakdown
    const criteriaList = document.getElementById('criteria-list');
    criteriaList.innerHTML = '';
    
    data.criteria.forEach((criterion, index) => {
        const criterionDiv = document.createElement('div');
        criterionDiv.className = 'criterion-item mb-4 p-3 border rounded';
        
        const score = Math.round(criterion.score);
        const progressClass = score >= 80 ? 'bg-success' : 
                             score >= 60 ? 'bg-info' : 
                             score >= 40 ? 'bg-warning' : 'bg-danger';
        
        criterionDiv.innerHTML = `
            <div class="d-flex justify-content-between align-items-center mb-2">
                <h6 class="mb-0">${criterion.criterion}</h6>
                <span class="badge bg-primary">${score}/100</span>
            </div>
            <div class="progress mb-2" style="height: 20px;">
                <div class="progress-bar ${progressClass}" role="progressbar" 
                     style="width: ${score}%" aria-valuenow="${score}" 
                     aria-valuemin="0" aria-valuemax="100">
                    ${score}%
                </div>
            </div>
            <small class="text-muted">Weight: ${criterion.weight}</small>
            <div class="mt-2">
                <small class="text-muted">${criterion.feedback}</small>
            </div>
        `;
        
        criteriaList.appendChild(criterionDiv);
    });
    
    // Show results
    resultsDiv.style.display = 'block';
    
    // Smooth scroll to results
    resultsDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}