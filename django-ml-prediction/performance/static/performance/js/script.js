document.getElementById('predictionForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
    const formData = {
        hours_studied: parseFloat(document.getElementById('hoursStudied').value),
        previous_scores: parseFloat(document.getElementById('previousScores').value),
        extracurricular: document.getElementById('extracurricular').checked,
        sleep_hours: parseFloat(document.getElementById('sleepHours').value),
        sample_papers: parseFloat(document.getElementById('samplePapers').value),
    };

    // Hide previous results
    document.getElementById('resultSection').style.display = 'none';
    document.getElementById('errorSection').style.display = 'none';

    // Disable button
    const submitBtn = document.querySelector('.btn-predict');
    submitBtn.disabled = true;
    const originalText = submitBtn.textContent;
    submitBtn.textContent = '⏳ Processing...';

    try {
        const response = await fetch('/api/predict/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (response.ok) {
            // Display result
            const performanceIndex = data.predicted_performance_index;
            document.getElementById('resultValue').textContent = performanceIndex;
            
            // Generate performance message
            let message = '';
            if (performanceIndex >= 90) {
                message = '🌟 Excellent! Outstanding performance expected.';
            } else if (performanceIndex >= 80) {
                message = '⭐ Great! Strong performance expected.';
            } else if (performanceIndex >= 70) {
                message = '✓ Good! Solid performance expected.';
            } else if (performanceIndex >= 60) {
                message = '→ Fair! Average performance expected.';
            } else {
                message = '⚠️ Needs Improvement. More effort required.';
            }
            
            document.getElementById('resultMessage').textContent = message;
            document.getElementById('resultSection').style.display = 'block';
        } else {
            // Display error
            const errorMsg = data.error || 'An error occurred during prediction.';
            document.getElementById('errorMessage').textContent = errorMsg;
            document.getElementById('errorSection').style.display = 'block';
        }
    } catch (error) {
        // Display network error
        document.getElementById('errorMessage').textContent = 
            'Network error: ' + error.message + '. Make sure the server is running.';
        document.getElementById('errorSection').style.display = 'block';
    } finally {
        // Re-enable button
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
    }
});
