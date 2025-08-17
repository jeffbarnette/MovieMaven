/**
 * Movie trailer modal functionality
 * Handles YouTube iframe API and modal controls
 */
let player;

// Initialize YouTube API
function onYouTubeIframeAPIReady() {
    // YouTube API is ready, but we'll initialize the player only when needed
}

document.addEventListener('DOMContentLoaded', function() {
    // Initialize elements
    const trailerModal = document.getElementById('trailer-modal');
    const trailerBtn = document.querySelector('.view-trailer-btn');
    const closeBtn = document.querySelector('.close-modal');
    const iframe = document.getElementById('trailer-video');
    
    // Only proceed if we have the necessary elements
    if (trailerModal && trailerBtn && closeBtn && iframe) {
        
        // Open modal when trailer button is clicked
        trailerBtn.addEventListener('click', function(e) {
            e.preventDefault();
            trailerModal.classList.add('active');
        });
        
        // Function to stop the YouTube iframe
        function stopVideo() {
            // Use postMessage to tell the YouTube player to stop
            iframe.contentWindow.postMessage('{"event":"command","func":"stopVideo","args":""}', '*');
        }
        
        // Close modal and stop video when close button is clicked
        closeBtn.addEventListener('click', function() {
            trailerModal.classList.remove('active');
            stopVideo();
        });
        
        // Also close modal and stop video when clicking outside modal content
        trailerModal.addEventListener('click', function(e) {
            if (e.target === trailerModal) {
                trailerModal.classList.remove('active');
                stopVideo();
            }
        });
        
        // Handle ESC key press to close modal
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && trailerModal.classList.contains('active')) {
                trailerModal.classList.remove('active');
                stopVideo();
            }
        });
    }
});
