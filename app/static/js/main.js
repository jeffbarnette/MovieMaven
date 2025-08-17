document.addEventListener('DOMContentLoaded', function() {
    // Theme switching
    const themeSwitch = document.getElementById('theme-switch');
    if (themeSwitch) {
        themeSwitch.addEventListener('change', function() {
            const theme = this.checked ? 'dark' : 'light';
            
            // Update document data attribute
            document.documentElement.setAttribute('data-theme', theme);
            
            // Save theme preference via AJAX
            fetch('/settings/theme', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: `theme=${theme}`
            })
            .then(response => response.json())
            .then(data => {
                console.log('Theme updated:', data.theme);
            })
            .catch(error => {
                console.error('Error updating theme:', error);
            });
        });
    }
    
    // Carousel functionality
    const carousels = document.querySelectorAll('.carousel');
    
    carousels.forEach(carousel => {
        const container = carousel.querySelector('.carousel-container');
        const prevBtn = carousel.querySelector('.carousel-prev');
        const nextBtn = carousel.querySelector('.carousel-next');
        
        if (!container || !prevBtn || !nextBtn) return;
        
        const itemWidth = carousel.querySelector('.carousel-item')?.offsetWidth + 15; // item width + gap
        const visibleItems = Math.floor(carousel.offsetWidth / itemWidth);
        const totalItems = carousel.querySelectorAll('.carousel-item').length;
        
        let currentIndex = 0;
        
        // Update carousel position
        function updateCarousel() {
            container.style.transform = `translateX(-${currentIndex * itemWidth}px)`;
            
            // Enable/disable buttons based on position
            prevBtn.disabled = currentIndex === 0;
            nextBtn.disabled = currentIndex + visibleItems >= totalItems;
            
            prevBtn.style.opacity = prevBtn.disabled ? '0.5' : '1';
            nextBtn.style.opacity = nextBtn.disabled ? '0.5' : '1';
        }
        
        // Set initial state
        updateCarousel();
        
        // Event listeners for buttons
        prevBtn.addEventListener('click', () => {
            if (currentIndex > 0) {
                currentIndex--;
                updateCarousel();
            }
        });
        
        nextBtn.addEventListener('click', () => {
            if (currentIndex + visibleItems < totalItems) {
                currentIndex++;
                updateCarousel();
            }
        });
        
        // Handle window resize
        window.addEventListener('resize', () => {
            const newVisibleItems = Math.floor(carousel.offsetWidth / itemWidth);
            if (newVisibleItems !== visibleItems) {
                currentIndex = 0;
                updateCarousel();
            }
        });
    });
    
    // File input customization
    const fileInput = document.getElementById('csv-file');
    const fileLabel = document.querySelector('.file-label');
    
    if (fileInput && fileLabel) {
        fileInput.addEventListener('change', function() {
            if (this.files && this.files.length > 0) {
                fileLabel.textContent = this.files[0].name;
            } else {
                fileLabel.textContent = 'Choose CSV file...';
            }
        });
    }
    
    // Flash message auto-dismiss
    const flashMessages = document.querySelectorAll('.alert');
    
    flashMessages.forEach(message => {
        setTimeout(() => {
            message.style.opacity = '0';
            setTimeout(() => {
                message.remove();
            }, 500);
        }, 5000);
    });
});
