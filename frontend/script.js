// script.js - COMPLETE WITH SCREENSHOT ANALYSIS
document.addEventListener('DOMContentLoaded', function() {
    const commentInput = document.getElementById('commentInput');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const clearBtn = document.getElementById('clearBtn');
    const resultDiv = document.getElementById('result');
    const resultLabel = document.getElementById('resultLabel');
    const resultText = document.getElementById('resultText');
    const confidenceValue = document.getElementById('confidenceValue');
    const exampleButtons = document.querySelectorAll('.example-btn');
    
    // NEW: Screenshot elements
    const screenshotInput = document.getElementById('screenshotInput');
    const analyzeScreenshotBtn = document.getElementById('analyzeScreenshotBtn');
    const screenshotResults = document.getElementById('screenshotResults');
    
    // API URL
    const API_URL = 'http://localhost:8000';
    
    // Analyze button click
    analyzeBtn.addEventListener('click', analyzeComment);
    
    // Clear button click
    clearBtn.addEventListener('click', function() {
        commentInput.value = '';
        resultDiv.classList.add('hidden');
        hideGraphButton();
        clearMultipleResults();
    });
    
    // Example buttons
    exampleButtons.forEach(button => {
        button.addEventListener('click', function() {
            commentInput.value = this.getAttribute('data-text');
            checkForMultipleComments();
        });
    });
    
    // NEW: Screenshot upload handler
    screenshotInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            const uploadArea = document.getElementById('uploadArea');
            const uploadBox = uploadArea.querySelector('.upload-box');
            
            // Show file info
            uploadBox.innerHTML = `
                <div class="upload-icon">📷</div>
                <p><strong>${file.name}</strong></p>
                <p class="upload-hint">${(file.size / 1024).toFixed(1)} KB</p>
                <button class="change-file-btn" onclick="event.stopPropagation(); document.getElementById('screenshotInput').value = ''; location.reload();">Change File</button>
            `;
            
            // Enable analyze button
            analyzeScreenshotBtn.disabled = false;
        }
    });
    
    // NEW: Analyze screenshot button
    analyzeScreenshotBtn.addEventListener('click', analyzeScreenshot);
    
    // Enter key to analyze
    commentInput.addEventListener('keydown', function(e) {
        if (e.ctrlKey && e.key === 'Enter') {
            analyzeComment();
        }
    });
    
    // Check textarea input for multiple comments
    commentInput.addEventListener('input', checkForMultipleComments);
    
    // Function to clear multiple results
    function clearMultipleResults() {
        const oldResults = document.getElementById('multipleResults');
        if (oldResults) {
            oldResults.remove();
        }
    }
    
    // Function to check if text has multiple comments
    function checkForMultipleComments() {
        const text = commentInput.value.trim();
        const lines = text.split('\n').filter(line => line.trim().length > 0);
        
        if (lines.length > 1) {
            showGraphButton(lines.length);
        } else {
            hideGraphButton();
        }
    }
    
    // Function to show the graph button
    function showGraphButton(lineCount) {
        const graphSection = document.getElementById('graphSection');
        const graphHint = document.getElementById('graphHint');
        
        if (graphSection && graphHint) {
            graphSection.style.display = 'block';
            graphHint.textContent = `Analyze ${lineCount} comments for bullying statistics`;
        }
    }
    
    // Function to hide the graph button
    function hideGraphButton() {
        const graphSection = document.getElementById('graphSection');
        if (graphSection) {
            graphSection.style.display = 'none';
        }
    }
    
    // Graph button click handler
    const viewGraphBtn = document.getElementById('viewGraphBtn');
    if (viewGraphBtn) {
        viewGraphBtn.addEventListener('click', function() {
            console.log('=== GRAPH BUTTON CLICKED ===');
            
            const commentsText = commentInput.value.trim();
            console.log('Comments to save:', commentsText);
            
            if (!commentsText) {
                alert('No comments to analyze!');
                return;
            }
            
            // Clear old data
            localStorage.removeItem('bulkComments');
            
            // Save to localStorage
            localStorage.setItem('bulkComments', commentsText);
            console.log('Saved! Check:', localStorage.getItem('bulkComments') ? 'SUCCESS' : 'FAILED');
            
            // Open graph page
            window.open('graph.html', '_blank');
        });
    }
    
    // NEW: Analyze screenshot function
    async function analyzeScreenshot() {
        const file = screenshotInput.files[0];
        
        if (!file) {
            alert('Please select a screenshot image first');
            return;
        }
        
        // Check file size (max 5MB)
        if (file.size > 5 * 1024 * 1024) {
            alert('Image size too large. Please select an image under 5MB.');
            return;
        }
        
        // Check file type
        const validTypes = ['image/jpeg', 'image/jpg', 'image/png'];
        if (!validTypes.includes(file.type)) {
            alert('Please select a valid image file (JPG, JPEG, or PNG)');
            return;
        }
        
        analyzeScreenshotBtn.innerHTML = '<span class="loading"></span> Processing...';
        analyzeScreenshotBtn.disabled = true;
        screenshotResults.innerHTML = '<div class="loading-message">Extracting and analyzing comments from screenshot...</div>';
        
        try {
            const formData = new FormData();
            formData.append('file', file);
            
            const response = await fetch(`${API_URL}/predict_screenshot`, {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                displayScreenshotResults(data);
            } else {
                throw new Error(data.error || 'Failed to analyze screenshot');
            }
            
        } catch (error) {
            console.error('Error analyzing screenshot:', error);
            screenshotResults.innerHTML = `
                <div class="error-message">
                    <strong>Error:</strong> ${error.message}
                </div>
            `;
        } finally {
            analyzeScreenshotBtn.innerHTML = '🔍 Analyze Screenshot';
            analyzeScreenshotBtn.disabled = false;
        }
    }
    
    // NEW: Display screenshot results
    function displayScreenshotResults(data) {
        let html = `
            <div class="screenshot-analysis-header">
                <h3>📸 Screenshot Analysis Results</h3>
                <div class="screenshot-summary">
                    <p><strong>Extracted Comments:</strong> ${data.extracted_count}</p>
                    <p><strong>Analyzed Comments:</strong> ${data.summary.total_comments}</p>
                </div>
            </div>
            
            <div class="screenshot-stats">
                <div class="stat-box">
                    <div class="stat-number">${data.summary.total_comments}</div>
                    <div class="stat-label">Total</div>
                </div>
                <div class="stat-box ${data.summary.bullying_count > 0 ? 'stat-bullying' : ''}">
                    <div class="stat-number">${data.summary.bullying_count}</div>
                    <div class="stat-label">Bullying</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number">${data.summary.non_bullying_count}</div>
                    <div class="stat-label">Safe</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number">${data.summary.bullying_percentage}%</div>
                    <div class="stat-label">Bullying %</div>
                </div>
            </div>
        `;
        
        if (data.summary.bullying_count > 0) {
            html += `
                <div class="screenshot-warning">
                    ⚠️ <strong>Bullying Detected:</strong> ${data.summary.bullying_count} comments contain bullying language
                </div>
            `;
        } else {
            html += `
                <div class="screenshot-success">
                    ✅ <strong>No bullying detected</strong> in extracted comments
                </div>
            `;
        }
        
        html += '<div class="screenshot-comments-list">';
        
        data.results.forEach((result, index) => {
            html += `
                <div class="screenshot-comment-item ${result.is_bullying ? 'screenshot-bullying' : 'screenshot-safe'}">
                    <div class="comment-header">
                        <span class="comment-number">#${index + 1}</span>
                        <span class="comment-badge ${result.is_bullying ? 'bullying-badge' : 'safe-badge'}">
                            ${result.is_bullying ? '🚨 BULLYING' : '✅ SAFE'}
                        </span>
                        <span class="comment-confidence">${(result.confidence * 100).toFixed(1)}%</span>
                    </div>
                    <div class="comment-text">
                        ${result.text.length > 150 ? result.text.substring(0, 150) + '...' : result.text}
                    </div>
                    ${result.highlighted_words && result.highlighted_words.length > 0 ? `
                        <div class="comment-highlights">
                            <strong>Bullying words:</strong> ${result.highlighted_words.join(', ')}
                        </div>
                    ` : ''}
                </div>
            `;
        });
        
        html += '</div>';
        
        screenshotResults.innerHTML = html;
    }
    
    // Analyze comment function
    async function analyzeComment() {
        const text = commentInput.value.trim();
        
        if (!text) {
            alert('Please enter a comment to analyze');
            return;
        }
        
        // Split by lines
        const lines = text.split('\n').filter(line => line.trim().length > 0);
        
        if (lines.length > 1) {
            analyzeMultipleComments(lines);
        } else {
            analyzeSingleComment(text);
        }
    }
    
    // Function to analyze MULTIPLE comments
    async function analyzeMultipleComments(lines) {
        analyzeBtn.innerHTML = '<span class="loading"></span> Analyzing...';
        analyzeBtn.disabled = true;
        
        try {
            let bullyingCount = 0;
            let totalCount = lines.length;
            
            clearMultipleResults();
            
            const resultsContainer = document.createElement('div');
            resultsContainer.id = 'multipleResults';
            resultsContainer.className = 'multiple-results';
            resultsContainer.innerHTML = `
                <h3>📊 Multiple Comments Analysis</h3>
                <div class="stats-summary">
                    <p>Processing ${totalCount} comments...</p>
                </div>
            `;
            
            resultDiv.after(resultsContainer);
            
            for (let i = 0; i < Math.min(lines.length, 100); i++) {
                const comment = lines[i];
                
                if (comment.length > 1000) continue;
                
                try {
                    const response = await fetch(`${API_URL}/predict`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ text: comment })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        const result = data.result;
                        
                        if (result.is_bullying) {
                            bullyingCount++;
                        }
                        
                        const resultItem = document.createElement('div');
                        resultItem.className = result.is_bullying ? 'bullying-item' : 'safe-item';
                        resultItem.innerHTML = `
                            <strong>Comment ${i + 1}:</strong> ${comment.substring(0, 80)}${comment.length > 80 ? '...' : ''}
                            <span class="result-badge">${result.is_bullying ? '🚨 BULLYING' : '✅ SAFE'}</span>
                        `;
                        resultsContainer.appendChild(resultItem);
                    }
                } catch (error) {
                    console.error(`Error analyzing comment ${i + 1}:`, error);
                }
            }
            
            const bullyingPercent = ((bullyingCount / totalCount) * 100).toFixed(1);
            const safePercent = (((totalCount - bullyingCount) / totalCount) * 100).toFixed(1);
            
            const summaryDiv = resultsContainer.querySelector('.stats-summary');
            summaryDiv.innerHTML = `
                <h4>📊 RESULTS:</h4>
                <p><strong>Total Comments:</strong> ${totalCount}</p>
                <div class="bullying-stats">
                    <p><strong>• Bullying:</strong> ${bullyingCount} (${bullyingPercent}%)</p>
                    <p><strong>• Non-Bullying:</strong> ${totalCount - bullyingCount} (${safePercent}%)</p>
                </div>
                <p class="note">Note: Click "View Bar Graph" button for detailed analysis</p>
            `;
            
            resultDiv.classList.remove('hidden');
            resultLabel.textContent = '📊 Multiple Comments Analyzed';
            resultLabel.className = 'multiple-results-label';
            resultText.innerHTML = `Analysis complete! <strong>${bullyingCount} out of ${totalCount}</strong> comments contain bullying language.`;
            confidenceValue.textContent = `${bullyingPercent}% bullying`;
            
        } catch (error) {
            console.error('Error in multiple comment analysis:', error);
            resultDiv.classList.remove('hidden');
            resultLabel.textContent = '❌ Error';
            resultLabel.className = '';
            resultText.textContent = `Error analyzing multiple comments: ${error.message}`;
        } finally {
            analyzeBtn.innerHTML = '🔍 Analyze Comment';
            analyzeBtn.disabled = false;
        }
    }
    
    // Function to analyze a single comment
    async function analyzeSingleComment(text) {
        if (text.length > 1000) {
            alert('Comment is too long. Please keep it under 1000 characters.');
            return;
        }
        
        analyzeBtn.innerHTML = '<span class="loading"></span> Analyzing...';
        analyzeBtn.disabled = true;
        
        clearMultipleResults();
        
        try {
            const response = await fetch(`${API_URL}/predict`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: text })
            });
            
            const data = await response.json();
            
            if (data.success) {
                const result = data.result;
                displayResult(result);
            } else {
                throw new Error(data.error || 'Analysis failed');
            }
            
        } catch (error) {
            console.error('Error details:', error);
            resultDiv.classList.remove('hidden');
            resultLabel.textContent = '❌ Error';
            resultLabel.className = '';
            resultText.textContent = `Error: ${error.message}. Check console for details.`;
            confidenceValue.textContent = '0%';
        } finally {
            analyzeBtn.innerHTML = '🔍 Analyze Comment';
            analyzeBtn.disabled = false;
        }
    }
    
    // Display result function
    function displayResult(result) {
        resultDiv.classList.remove('hidden');
        
        const confidencePercent = (result.confidence * 100).toFixed(2);
        
        if (result.is_bullying) {
            resultLabel.textContent = '🚨 BULLYING DETECTED';
            resultLabel.className = 'bullying';
            
            if (result.highlighted_words && result.highlighted_words.length > 0) {
                let displayText = result.text;
                
                result.highlighted_words.forEach(word => {
                    const regex = new RegExp(`\\b${word}\\b`, 'gi');
                    displayText = displayText.replace(regex, 
                        `<span class="highlight-word" title="Bullying word: ${word}">${word}</span>`);
                });
                
                resultText.innerHTML = `"${displayText}" contains bullying language.`;
                
                const explanationDiv = document.createElement('div');
                explanationDiv.className = 'explanation-box';
                explanationDiv.innerHTML = '<strong>🔍 Highlighted bullying words:</strong><br>';
                
                result.highlighted_words.forEach((word, index) => {
                    explanationDiv.innerHTML += `
                        • <strong>${word}</strong>: ${result.explanations[index] || 'Harmful language'}<br>`;
                });
                
                const oldExplanation = document.querySelector('.explanation-box');
                if (oldExplanation) oldExplanation.remove();
                
                resultText.after(explanationDiv);
            } else {
                resultText.textContent = `"${result.text}" contains bullying language.`;
            }
        } else {
            resultLabel.textContent = '✅ NOT BULLYING';
            resultLabel.className = 'not-bullying';
            resultText.textContent = `"${result.text}" appears to be normal language.`;
            
            const oldExplanation = document.querySelector('.explanation-box');
            if (oldExplanation) oldExplanation.remove();
        }
        
        confidenceValue.textContent = `${confidencePercent}%`;
        
        if (confidencePercent >= 85) {
            confidenceValue.style.color = '#4CAF50';
        } else if (confidencePercent >= 70) {
            confidenceValue.style.color = '#FF9800';
        } else {
            confidenceValue.style.color = '#f44336';
        }
    }
    
    // ===== YOUTUBE COMMENT FETCHING =====
    const youtubeUrlInput = document.getElementById('youtubeUrl');
    const fetchCommentsBtn = document.getElementById('fetchCommentsBtn');
    const youtubeResults = document.getElementById('youtubeResults');

    // Your RapidAPI key (replace with the one you copied)
    const RAPIDAPI_KEY = '3104e1f9e3mshaa0ceafc463113bp1b7403jsnf2d66f76436f';

    // Extract video ID from URL
    function getVideoId(url) {
        const match = url.match(/[?&]v=([^&]+)/) || url.match(/youtu\.be\/([^?]+)/);
        return match ? match[1] : null;
    }

    // Fetch YouTube comments
    async function fetchYouTubeComments() {
        const url = youtubeUrlInput.value.trim();
        if (!url) {
            alert('Please enter a YouTube URL');
            return;
        }

        const videoId = getVideoId(url);
        if (!videoId) {
            alert('Invalid YouTube URL');
            return;
        }

        fetchCommentsBtn.innerHTML = '<span class="loading"></span> Fetching...';
        fetchCommentsBtn.disabled = true;
        youtubeResults.innerHTML = '<div class="youtube-loading">Fetching comments...</div>';

        try {
            // Fetch comments from RapidAPI
            const response = await fetch(
                `https://youtube-v31.p.rapidapi.com/commentThreads?part=snippet&videoId=${videoId}&maxResults=100`,
                {
                    method: 'GET',
                    headers: {
                        'x-rapidapi-host': 'youtube-v31.p.rapidapi.com',
                        'x-rapidapi-key': RAPIDAPI_KEY
                    }
                }
            );

            const data = await response.json();
            console.log('YouTube API Response:', data);

            if (!data.items || data.items.length === 0) {
                youtubeResults.innerHTML = '<div class="youtube-loading">No comments found for this video.</div>';
                return;
            }

            // Extract comments
            const comments = data.items.map(item => 
                item.snippet.topLevelComment.snippet.textDisplay
            );

            // Analyze each comment
            analyzeYouTubeComments(comments);

        } catch (error) {
            console.error('Error fetching YouTube comments:', error);
            youtubeResults.innerHTML = `<div class="youtube-loading">Error: ${error.message}</div>`;
        } finally {
            fetchCommentsBtn.innerHTML = '🔍 Fetch & Analyze Comments';
            fetchCommentsBtn.disabled = false;
        }
    }

    // Analyze fetched YouTube comments
    async function analyzeYouTubeComments(comments) {
        youtubeResults.innerHTML = '<div class="youtube-loading">Analyzing comments...</div>';
        
        let bullyingCount = 0;
        let resultsHTML = '<h3>YouTube Comments Analysis</h3>';

        console.log(`Total comments fetched: ${comments.length}`);

        for (let i = 0; i < comments.length; i++) {
            const comment = comments[i];
            
            try {
                const response = await fetch(`${API_URL}/predict_youtube`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: comment })
                });

                const data = await response.json();
                
                console.log(`Comment ${i + 1}: "${comment.substring(0, 50)}..." → Result:`, data.result);
                
                if (data.success) {
                    const isBullying = data.result.is_bullying;
                    if (isBullying) bullyingCount++;

                    resultsHTML += `
                        <div class="youtube-comment-item ${isBullying ? 'youtube-bullying' : 'youtube-safe'}">
                            <strong>Comment ${i + 1}:</strong> ${comment.substring(0, 100)}${comment.length > 100 ? '...' : ''}
                            <span class="result-badge">${isBullying ? '🚨 BULLYING' : '✅ SAFE'}</span>
                        </div>
                    `;
                }
            } catch (error) {
                console.error(`Error analyzing comment ${i + 1}:`, error);
            }
        }

        resultsHTML += `
            <div class="stats-summary" style="margin-top: 20px;">
                <h4>📊 YouTube Analysis Summary</h4>
                <p><strong>Total Comments Fetched:</strong> ${comments.length}</p>
                <p><strong>Comments Analyzed:</strong> ${comments.length}</p>
                <p><strong>Bullying Comments:</strong> ${bullyingCount}</p>
                <p><strong>Bullying Percentage:</strong> ${((bullyingCount / comments.length) * 100).toFixed(1)}%</p>
            </div>
        `;

        youtubeResults.innerHTML = resultsHTML;
    }

    // Event listener for YouTube button
    fetchCommentsBtn.addEventListener('click', fetchYouTubeComments);

    // Allow Enter key to fetch
    youtubeUrlInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') {
            fetchYouTubeComments();
        }
    });

    console.log('Bullying Detector Frontend loaded');
    console.log('Make sure backend is running on http://localhost:8000');
    
    checkForMultipleComments();
});