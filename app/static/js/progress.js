/**
 * Progress indicator functionality for import/export operations
 */

document.addEventListener('DOMContentLoaded', function() {
    // Progress overlay elements
    const progressOverlay = document.getElementById('progress-overlay');
    const progressBar = document.getElementById('progress-bar');
    const progressText = document.getElementById('progress-text');
    const progressStatus = document.getElementById('progress-status');
    
    // Import form
    const importForm = document.getElementById('import-form');
    if (importForm) {
        importForm.addEventListener('submit', function(e) {
            const fileInput = document.getElementById('csv-file');
            if (fileInput && fileInput.files.length > 0) {
                // Show progress overlay
                showProgressOverlay('Importing data...');
                
                // Track progress with a simulated progress
                // Use a slower progress approach for imports
                simulateProgress([
                    { message: 'Analyzing CSV file...', percent: 10 },
                    { message: 'Importing movies...', percent: 20 },
                    { message: 'Fetching movie details...', percent: 40 },
                    { message: 'Processing actors and studios...', percent: 60 },
                    { message: 'Finalizing import...', percent: 75 }
                ], 90, 120000); // Stop at 90% after 2 minutes
                
                // Don't close the overlay - it will redirect on completion
            }
        });
    }
    
    // Export button
    const exportButton = document.getElementById('export-button');
    if (exportButton) {
        exportButton.addEventListener('click', function(e) {
            // Show progress overlay
            showProgressOverlay('Exporting movies to CSV...');
            
            // Track progress with a simulated progress
            simulateProgress([
                { message: 'Preparing data...', percent: 20 },
                { message: 'Generating CSV file...', percent: 70 },
                { message: 'Finalizing export...', percent: 95 }
            ], 95, 1800); // Only show for 1.8 seconds max
            
            // Auto-hide the overlay after 2 seconds
            setTimeout(function() {
                hideProgressOverlay();
            }, 2000);
        });
    }
    
    // Backup button
    const backupButton = document.getElementById('backup-button');
    if (backupButton) {
        backupButton.addEventListener('click', function(e) {
            // Show progress overlay
            showProgressOverlay('Creating full backup...');
            
            // Track progress with a simulated progress
            simulateProgress([
                { message: 'Preparing data...', percent: 30 },
                { message: 'Creating backup...', percent: 60 },
                { message: 'Finalizing ZIP file...', percent: 90 }
            ], 95, 1800); // Only show for 1.8 seconds max
            
            // Auto-hide the overlay after 2 seconds
            setTimeout(function() {
                hideProgressOverlay();
            }, 2000);
        });
    }
    
    /**
     * Show the progress overlay with initial message
     */
    function showProgressOverlay(message) {
        if (progressOverlay) {
            progressText.textContent = message;
            progressStatus.textContent = 'Starting...';
            progressBar.style.width = '5%';
            progressOverlay.classList.add('active');
        }
    }
    
    /**
     * Hide the progress overlay
     */
    function hideProgressOverlay() {
        if (progressOverlay) {
            progressOverlay.classList.remove('active');
        }
    }
    
    /**
     * Simulate progress for operations where we can't easily track real progress
     * This provides visual feedback even though actual progress is unknown
     * 
     * @param {Array} steps - Array of objects with message and percent complete
     * @param {number} maxPercent - Maximum percent to reach (default: 95)
     * @param {number} maxDuration - Maximum duration in ms (default: 60000)
     */
    function simulateProgress(steps, maxPercent = 95, maxDuration = 60000) {
        let progress = 5;
        let lastStepIndex = -1;
        
        // Calculate timing based on steps
        const stepDurations = [];
        let totalTime = 0;
        
        // Create random durations for each step with weighted distribution
        for (let i = 0; i < steps.length; i++) {
            // Weight later steps to take longer
            const weight = 1 + (i / steps.length);
            const duration = Math.round(1000 + Math.random() * 4000 * weight);
            stepDurations.push(duration);
            totalTime += duration;
        }
        
        // Adjust durations to fit within maxDuration
        if (totalTime > maxDuration * 0.8) {
            const factor = (maxDuration * 0.8) / totalTime;
            for (let i = 0; i < stepDurations.length; i++) {
                stepDurations[i] = Math.round(stepDurations[i] * factor);
            }
        }
        
        // Start progress update interval
        const interval = setInterval(() => {
            // Find which step we should be in based on elapsed time
            const elapsedTime = Date.now() - startTime;
            let timeSum = 0;
            let currentStepIndex = -1;
            
            for (let i = 0; i < stepDurations.length; i++) {
                timeSum += stepDurations[i];
                if (elapsedTime <= timeSum) {
                    currentStepIndex = i;
                    break;
                }
            }
            
            // If we've moved to a new step
            if (currentStepIndex !== -1 && currentStepIndex > lastStepIndex) {
                progressStatus.textContent = steps[currentStepIndex].message;
                progress = steps[currentStepIndex].percent;
                lastStepIndex = currentStepIndex;
            }
            
            // For smooth progress within a step
            if (currentStepIndex !== -1 && currentStepIndex < steps.length - 1) {
                const stepStart = steps[currentStepIndex].percent;
                const stepEnd = steps[currentStepIndex + 1].percent;
                const stepSize = stepEnd - stepStart;
                
                const stepElapsed = elapsedTime - (timeSum - stepDurations[currentStepIndex]);
                const stepProgress = stepElapsed / stepDurations[currentStepIndex];
                
                progress = stepStart + (stepSize * Math.min(1, stepProgress));
            }
            
            // Update progress bar
            if (progressBar) {
                progressBar.style.width = Math.min(progress, maxPercent) + '%';
            }
            
            // Check if we've reached the max duration
            if (elapsedTime > maxDuration) {
                clearInterval(interval);
                progressStatus.textContent = "This is taking longer than expected, please wait...";
                progressBar.style.width = maxPercent + '%';
                
                // Don't hide overlay - let page navigation handle that
            }
        }, 100);
        
        const startTime = Date.now();
        
        // Safety timeout - if something goes wrong and page doesn't redirect
        setTimeout(() => {
            clearInterval(interval);
            progressStatus.textContent = "Operation may still be running in the background";
        }, maxDuration * 1.2);
    }
});
