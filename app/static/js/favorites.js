document.addEventListener('DOMContentLoaded', function() {
    // Find all favorite forms
    const favoriteForms = document.querySelectorAll('.favorite-form');
    
    // Add event listeners to each form
    favoriteForms.forEach(form => {
        form.addEventListener('submit', function(event) {
            // Prevent default form submission
            event.preventDefault();
            
            // Get the form action URL
            const url = form.action;
            
            // Create fetch request
            fetch(url, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => response.json())
            .then(data => {
                // Get the button within the form
                const button = form.querySelector('button');
                const icon = button.querySelector('i');
                
                // Update the button state based on the response
                if (data.is_favorite) {
                    button.classList.add('active');
                    icon.classList.remove('far');
                    icon.classList.add('fas');
                    if (button.classList.contains('detail-favorite-btn')) {
                        button.querySelector('span').textContent = 'Remove from favorites';
                    }
                    button.title = 'Remove from favorites';
                } else {
                    button.classList.remove('active');
                    icon.classList.remove('fas');
                    icon.classList.add('far');
                    if (button.classList.contains('detail-favorite-btn')) {
                        button.querySelector('span').textContent = 'Add to favorites';
                    }
                    button.title = 'Add to favorites';
                }
                
                // Optional: Add animation effect
                button.classList.add('pulse');
                setTimeout(() => {
                    button.classList.remove('pulse');
                }, 500);
            })
            .catch(error => {
                console.error('Error toggling favorite:', error);
            });
        });
    });
    
    // Add pulse animation for favorite button
    document.head.insertAdjacentHTML('beforeend', `
        <style>
            @keyframes pulse {
                0% { transform: scale(1); }
                50% { transform: scale(1.2); }
                100% { transform: scale(1); }
            }
            .pulse {
                animation: pulse 0.5s ease;
            }
        </style>
    `);
});
