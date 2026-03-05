// graph.js - FIXED CHART HEIGHT
document.addEventListener('DOMContentLoaded', function() {
    const API_URL = 'http://localhost:8000';
    
    // Set generated time
    document.getElementById('generatedTime').textContent = new Date().toLocaleString();
    
    // Get data from localStorage
    const commentsText = localStorage.getItem('bulkComments');
    
    if (!commentsText) {
        document.getElementById('summaryStats').innerHTML = 
            '<p style="color: #f5576c; padding: 20px; text-align: center;">⚠️ No comments data found.<br>Please go back to the main page and analyze comments first.</p>';
        return;
    }
    
    // Split into individual comments
    const comments = commentsText.split('\n')
        .filter(line => line.trim().length > 0)
        .map(line => line.trim())
        .slice(0, 200);
    
    // Update comments count
    document.getElementById('commentsCount').textContent = comments.length;
    
    // Analyze all comments
    analyzeAllComments(comments);
    
    async function analyzeAllComments(comments) {
        try {
            // Show loading
            document.getElementById('summaryStats').innerHTML = 
                '<div>Analyzing ' + comments.length + ' comments...</div>';
            document.getElementById('typeBreakdown').innerHTML = 
                '<div>Categorizing bullying types...</div>';
            document.getElementById('languageStats').innerHTML = 
                '<div>Detecting languages...</div>';
            
            const results = [];
            let bullyingCount = 0;
            let nonBullyingCount = 0;
            let bullyingTypes = {
                'Insult': 0,
                'Threat': 0,
                'Hate Speech': 0,
                'Harassment': 0,
                'Body Shaming': 0,
                'Other': 0
            };
            
            let languageCount = { 
                'English': 0, 
                'Bangla': 0,
                'Mixed': 0,
                'Unknown': 0
            };
            
            // Analyze each comment
            for (let i = 0; i < comments.length; i++) {
                const comment = comments[i];
                
                // Show progress
                if (i % 10 === 0 || i === comments.length - 1) {
                    const progress = Math.round((i / comments.length) * 100);
                    document.getElementById('summaryStats').innerHTML = 
                        '<div>Analyzing... ' + progress + '% (' + (i + 1) + '/' + comments.length + ')</div>';
                }
                
                try {
                    const response = await fetch(`${API_URL}/predict`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ text: comment })
                    });
                    
                    if (!response.ok) {
                        throw new Error(`HTTP ${response.status}`);
                    }
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        const result = data.result;
                        results.push(result);
                        
                        // Count statistics
                        if (result.is_bullying) {
                            bullyingCount++;
                            
                            // Detect bullying type
                            const detectedType = detectBullyingType(result.text, result.highlighted_words || []);
                            bullyingTypes[detectedType]++;
                        } else {
                            nonBullyingCount++;
                        }
                        
                        // Count language
                        const lang = result.language || 'Unknown';
                        languageCount[lang] = (languageCount[lang] || 0) + 1;
                        
                    } else {
                        console.warn(`Failed to analyze comment ${i + 1}:`, data.error);
                    }
                } catch (error) {
                    console.error(`Error analyzing comment ${i + 1}:`, error);
                }
            }
            
            // Display statistics
            displayStatistics(results, bullyingCount, nonBullyingCount, languageCount);
            
            // Create chart with fixed height
            createChart(bullyingCount, nonBullyingCount, bullyingTypes);
            
            // Display comments list
            displayCommentsList(results);
            
            // Update progress bar
            updateProgressBar(bullyingCount, results.length);
            
        } catch (error) {
            console.error('Error in bulk analysis:', error);
            document.getElementById('summaryStats').innerHTML = 
                '<p style="color: #f5576c; padding: 20px;">❌ Analysis Error: ' + error.message + '</p>';
        }
    }
    
    function displayStatistics(results, bullyingCount, nonBullyingCount, languageCount) {
        const total = results.length;
        const bullyingPercent = total > 0 ? ((bullyingCount / total) * 100).toFixed(1) : 0;
        const safePercent = total > 0 ? ((nonBullyingCount / total) * 100).toFixed(1) : 0;
        
        // Summary stats
        document.getElementById('summaryStats').innerHTML = `
            <p><strong>Total Comments:</strong> ${total}</p>
            <p><strong>Bullying Detected:</strong> ${bullyingCount} (${bullyingPercent}%)</p>
            <p><strong>Non-Bullying:</strong> ${nonBullyingCount} (${safePercent}%)</p>
        `;
        
        // Update progress bar
        document.getElementById('bullyingPercent').textContent = `${bullyingPercent}%`;
        
        // Language stats
        let languageHTML = '';
        for (const [lang, count] of Object.entries(languageCount)) {
            if (count > 0) {
                const percent = ((count / total) * 100).toFixed(1);
                languageHTML += `<p><strong>${lang}:</strong> ${count} (${percent}%)</p>`;
            }
        }
        document.getElementById('languageStats').innerHTML = languageHTML || '<p>No language data available</p>';
    }
    
    function updateProgressBar(bullyingCount, total) {
        const percent = total > 0 ? (bullyingCount / total) * 100 : 0;
        const progressBar = document.getElementById('progressBarFill');
        if (progressBar) {
            progressBar.style.width = `${percent}%`;
        }
        document.getElementById('bullyingPercent').textContent = `${percent.toFixed(1)}%`;
    }
    
    function detectBullyingType(text, highlightedWords) {
        const textLower = text.toLowerCase();
        
        if (textLower.includes('kill') || textLower.includes('die') || textLower.includes('hurt') || 
            textLower.includes('threat') || textLower.includes('beat') || textLower.includes('attack')) {
            return 'Threat';
        } else if (textLower.includes('hate') || textLower.includes('stupid') || textLower.includes('idiot') || 
                   textLower.includes('fool') || textLower.includes('dumb') || textLower.includes('worthless')) {
            return 'Insult';
        } else if (textLower.includes('race') || textLower.includes('religion') || textLower.includes('caste') || 
                   textLower.includes('hate') || textLower.includes('discriminate')) {
            return 'Hate Speech';
        } else if (textLower.includes('fat') || textLower.includes('ugly') || textLower.includes('look') || 
                   textLower.includes('appearance') || textLower.includes('body')) {
            return 'Body Shaming';
        } else if (textLower.includes('harass') || textLower.includes('stalk') || textLower.includes('annoy') || 
                   textLower.includes('bother')) {
            return 'Harassment';
        }
        
        return 'Other';
    }
    
    function createChart(bullyingCount, nonBullyingCount, bullyingTypes) {
        // Chart: Bullying vs Non-Bullying
        const ctx = document.getElementById('bullyingChart');
        if (!ctx) return;
        
        // Clear previous chart
        if (window.bullyingChartInstance) {
            window.bullyingChartInstance.destroy();
        }
        
        // Calculate Y-axis max
        const maxValue = Math.max(bullyingCount, nonBullyingCount);
        let yMax = Math.ceil(maxValue);
        if (yMax < 2) yMax = 2;
        
        // Set fixed height for chart container
        ctx.style.height = '300px';
        ctx.style.width = '100%';
        
        window.bullyingChartInstance = new Chart(ctx.getContext('2d'), {
            type: 'bar',
            data: {
                labels: ['Bullying', 'Non-Bullying'],
                datasets: [{
                    label: 'Number of Comments',
                    data: [bullyingCount, nonBullyingCount],
                    backgroundColor: ['#f5576c', '#4CAF50'],
                    borderColor: ['#d32f2f', '#2e7d32'],
                    borderWidth: 1,
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false, // Important: Let CSS control height
                plugins: {
                    legend: { 
                        display: true,
                        position: 'top'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        min: 0,
                        max: yMax,
                        ticks: {
                            stepSize: 1,
                            callback: function(value) {
                                // Show only integers
                                return Number.isInteger(value) ? value : '';
                            }
                        },
                        title: {
                            display: true,
                            text: 'Number of Comments'
                        }
                    },
                    x: {
                        ticks: {
                            font: {
                                size: 14,
                                weight: 'bold'
                            }
                        }
                    }
                }
            }
        });
        
        // Update type breakdown display
        const typeLabels = [];
        const typeData = [];
        const colors = ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40'];
        
        for (const [type, count] of Object.entries(bullyingTypes)) {
            if (count > 0) {
                typeLabels.push(type);
                typeData.push(count);
            }
        }
        
        if (typeData.length > 0) {
            let typeHTML = '';
            typeLabels.forEach((type, index) => {
                const count = typeData[index];
                const color = colors[index % colors.length];
                const totalTypes = typeData.reduce((a, b) => a + b, 0);
                const percent = totalTypes > 0 ? ((count / totalTypes) * 100).toFixed(1) : 0;
                
                typeHTML += `
                    <div style="display: flex; justify-content: space-between; align-items: center; 
                                padding: 8px; margin: 5px 0; background: #f8f9ff; border-radius: 4px; 
                                border-left: 4px solid ${color};">
                        <span>${type}</span>
                        <span style="background: ${color}; color: white; padding: 2px 8px; 
                                border-radius: 10px; font-size: 0.9rem;">
                            ${count} (${percent}%)
                        </span>
                    </div>
                `;
            });
            document.getElementById('typeBreakdown').innerHTML = typeHTML;
        } else {
            document.getElementById('typeBreakdown').innerHTML = 
                '<p style="color: #666; text-align: center; padding: 10px;">✅ No bullying detected</p>';
        }
    }
    
    function displayCommentsList(results) {
        const container = document.getElementById('commentsList');
        
        if (results.length === 0) {
            container.innerHTML = '<p style="color: #666; text-align: center; padding: 20px;">No comments analyzed.</p>';
            return;
        }
        
        container.innerHTML = '';
        
        results.forEach((result, index) => {
            const commentDiv = document.createElement('div');
            commentDiv.className = result.is_bullying ? 'bullying-comment' : 'safe-comment';
            
            // Truncate long comments
            const displayText = result.text.length > 80 
                ? result.text.substring(0, 80) + '...' 
                : result.text;
            
            commentDiv.innerHTML = `
                <div>
                    <strong>Comment ${index + 1}:</strong> "${displayText}"
                    <br>
                    <small>
                        ${result.is_bullying ? '🚨 BULLYING' : '✅ SAFE'} | 
                        Confidence: ${(result.confidence * 100).toFixed(1)}% | 
                        Language: ${result.language || 'Unknown'}
                    </small>
                </div>
            `;
            
            container.appendChild(commentDiv);
        });
        
        // Update comments count
        document.getElementById('commentsCount').textContent = results.length;
    }
});