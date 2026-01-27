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
            
            // Use analytical feedback from server
            const message = data.feedback_message;
            const status = data.status;
            
            const resultMsgElement = document.getElementById('resultMessage');
            resultMsgElement.textContent = message;
            
            // Apply status-based styling
            if (status === 'warning') {
                resultMsgElement.style.borderLeft = '4px solid #ffcc00';
                resultMsgElement.style.background = 'rgba(255, 204, 0, 0.1)';
            } else {
                resultMsgElement.style.borderLeft = '4px solid white';
                resultMsgElement.style.background = 'rgba(255, 255, 255, 0.1)';
            }
            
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
